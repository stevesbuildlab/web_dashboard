# Server Monitoring Web Dashboard

A web-based dashboard that displays real-time server monitoring data for your Unraid and ZimaOS servers.

## Features

- Real-time monitoring of CPU, RAM, disk usage across all servers
- Web-based interface with responsive design
- Automatic refresh every 30 seconds
- Visual indicators for system health
- Error handling for unreachable servers
- Running as a Docker container for easy deployment

## Prerequisites

1. Docker and Docker Compose installed on your system
2. SSH access to all monitored servers (root user)
3. Python 3.6+ with required packages

## Setup Instructions

### 1. Configure Server IPs

Edit the `SERVERS` dictionary in `/workspace/web_dashboard/app.py` to match your actual server IPs:

```python
SERVERS = {
    "unraid-1": "10.0.0.45",
    "unraid-2": "10.0.0.46",
    "zimaos-1": "10.0.0.30",
    "zimaos-2": "10.0.0.31"
}
```

### 2. Set Up SSH Access

Ensure you have SSH key-based authentication to all servers:

```bash
# Generate SSH keys if needed
ssh-keygen -t rsa -b 4096 -f ~/.ssh/monitoring_key

# Copy keys to each server
ssh-copy-id -i ~/.ssh/monitoring_key root@10.0.0.45
ssh-copy-id -i ~/.ssh/monitoring_key root@10.0.0.46  
ssh-copy-id -i ~/.ssh/monitoring_key root@10.0.0.30
ssh-copy-id -i ~/.ssh/monitoring_key root@10.0.0.31
```

### 3. Build and Run

#### Option A: Using Docker Compose (Recommended)
```bash
cd /workspace/web_dashboard
docker-compose up -d
```

#### Option B: Manual Docker Run
```bash
cd /workspace/web_dashboard
docker build -t server-monitor-dashboard .
docker run -d -p 5000:5000 --name server-monitor-dashboard server-monitor-dashboard
```

## Access the Dashboard

Once running, access the dashboard at:
```
http://YOUR_SERVER_IP:5000
```

Replace `YOUR_SERVER_IP` with the IP address where you're running the container.

## Features

- **Real-time Monitoring**: Data updates automatically every 30 seconds
- **Visual Indicators**:
  - Color-coded CPU/memory usage bars (green/yellow/red)
  - Status indicators for server uptime
- **Comprehensive Metrics**:
  - CPU usage percentage
  - Memory usage percentage and amounts
  - Disk usage percentage and amounts  
  - Load averages
  - System information (CPU cores, timestamps)

## Management

### Check Status
```bash
docker ps | grep server-monitor-dashboard
```

### View Logs
```bash
docker logs server-monitor-dashboard
```

### Stop Container
```bash
docker stop server-monitor-dashboard
```

### Start Container
```bash
docker start server-monitor-dashboard
```

### Update Container
```bash
docker-compose pull
docker-compose up -d
```

## Customization

### Changing Update Interval

Edit the monitoring loop in `app.py`:
```python
# Change this value (in seconds) to adjust update frequency
time.sleep(30)  # Currently set to 30 seconds
```

### Environment Variables

You can customize behavior using environment variables in your docker-compose.yml:

```yaml
environment:
  - FLASK_ENV=production
  - FLASK_DEBUG=0
```

## Troubleshooting

### SSH Connection Issues

If servers aren't responding, verify SSH connectivity:
```bash
ssh root@10.0.0.45
ssh root@10.0.0.46
ssh root@10.0.0.30
ssh root@10.0.0.31
```

### Port Conflicts

If port 5000 is already in use, change the port mapping:
```yaml
ports:
  - "8080:5000"  # Map host port 8080 to container port 5000
```

## License

MIT License