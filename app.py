#!/usr/bin/env python3
"""
Web Dashboard for Server Monitoring
Runs as a Flask web application to display server status via browser.
"""

import psutil
import subprocess
import json
import time
import socket
from datetime import datetime
from flask import Flask, render_template, jsonify, request
import threading
from collections import defaultdict

# Server configurations - Update these with your actual server IPs
SERVERS = {
    "unraid-1": "10.0.0.45",
    "unraid-2": "10.0.0.46",
    "zimaos-1": "10.0.0.30",
    "zimaos-2": "10.0.0.31"
}

app = Flask(__name__)

# Store monitoring data
monitoring_data = {}
last_update_time = None

def get_local_system_info():
    """Get local system information including CPU, RAM and GPU stats"""
    try:
        # CPU Info
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_count = psutil.cpu_count()
        cpu_freq = psutil.cpu_freq()

        # Memory Info
        memory = psutil.virtual_memory()
        memory_percent = memory.percent

        # Disk Info
        disk = psutil.disk_usage('/')

        # Load average (Unix-like systems)
        load_avg = None
        try:
            load_avg = list(psutil.getloadavg())
        except AttributeError:
            pass  # Not available on Windows

        return {
            "timestamp": datetime.now().isoformat(),
            "hostname": socket.gethostname(),
            "cpu_percent": cpu_percent,
            "cpu_count": cpu_count,
            "cpu_freq": cpu_freq.current if cpu_freq else None,
            "memory_total_gb": round(memory.total / (1024**3), 2),
            "memory_used_gb": round(memory.used / (1024**3), 2),
            "memory_percent": memory_percent,
            "disk_total_gb": round(disk.total / (1024**3), 2),
            "disk_used_gb": round(disk.used / (1024**3), 2),
            "disk_percent": round((disk.used / disk.total) * 100, 2),
            "load_average": load_avg
        }
    except Exception as e:
        return {"error": f"Failed to get local system info: {str(e)}"}

def get_remote_system_info(server_name, ip_address):
    """Get system information from a remote server using SSH"""
    try:
        # Try to get CPU and memory stats via SSH
        ssh_cmd = [
            "ssh",
            "-o", "StrictHostKeyChecking=no",
            "-o", "ConnectTimeout=5",
            "-o", "BatchMode=yes",
            f"root@{ip_address}",
            "python3 -c 'import psutil; import json; import socket; from datetime import datetime; "
            "cpu = psutil.cpu_percent(interval=1); mem = psutil.virtual_memory(); "
            "print(json.dumps({\"timestamp\": datetime.now().isoformat(), \"hostname\": socket.gethostname(), "
            "\"cpu_percent\": cpu, \"memory_percent\": mem.percent}))'"
        ]

        result = subprocess.run(ssh_cmd, capture_output=True, text=True, timeout=10)

        if result.returncode == 0:
            return json.loads(result.stdout.strip())
        else:
            # Fallback to basic system info
            return {
                "timestamp": datetime.now().isoformat(),
                "hostname": server_name,
                "error": f"SSH command failed: {result.stderr}"
            }
    except Exception as e:
        return {
            "timestamp": datetime.now().isoformat(),
            "hostname": server_name,
            "error": f"Failed to get remote system info for {server_name}: {str(e)}"
        }

def get_gpu_info():
    """Get GPU information from local system"""
    try:
        # Try nvidia-smi if available
        nvidia_smi = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
                                   capture_output=True, text=True)

        if nvidia_smi.returncode == 0:
            lines = nvidia_smi.stdout.strip().split('\n')
            if lines:
                gpu_info = lines[0].split(', ')
                return {
                    "gpu_utilization": int(gpu_info[0]),
                    "gpu_memory_used_mb": int(gpu_info[1]),
                    "gpu_memory_total_mb": int(gpu_info[2])
                }
        else:
            # Try to get GPU info via lspci
            lspci = subprocess.run(["lspci"], capture_output=True, text=True)
            if "VGA" in lspci.stdout or "Display" in lspci.stdout:
                return {"gpu_detected": True, "gpu_type": "detected"}

    except Exception as e:
        return {"gpu_error": str(e)}

    return {"gpu_detected": False}

def update_monitoring_data():
    """Update monitoring data for all servers"""
    global monitoring_data, last_update_time

    # Monitor local server first
    local_info = get_local_system_info()
    monitoring_data["local"] = local_info

    # Monitor remote servers
    for server_name, ip in SERVERS.items():
        remote_info = get_remote_system_info(server_name, ip)
        monitoring_data[server_name] = remote_info

    # Update timestamp
    last_update_time = datetime.now().isoformat()

def monitor_loop():
    """Background thread to continuously update monitoring data"""
    while True:
        try:
            update_monitoring_data()
            time.sleep(30)  # Update every 30 seconds
        except Exception as e:
            print(f"Error in monitoring loop: {e}")
            time.sleep(30)

# Start background monitoring thread
monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
monitor_thread.start()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html', servers=SERVERS)

@app.route('/api/status')
def get_status():
    """API endpoint to get current status"""
    return jsonify({
        "data": monitoring_data,
        "last_update": last_update_time,
        "servers": SERVERS
    })

@app.route('/api/update')
def force_update():
    """Force update of monitoring data"""
    update_monitoring_data()
    return jsonify({"status": "updated", "last_update": last_update_time})

if __name__ == '__main__':
    # Initialize with first data pull
    update_monitoring_data()

    # Run the Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)