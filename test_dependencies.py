#!/usr/bin/env python3
"""
Test script to verify all dependencies for web dashboard are installed
"""

def test_dependencies():
    """Test that all required dependencies are available"""
    try:
        import flask
        print("✓ Flask imported successfully")
    except ImportError as e:
        print(f"✗ Flask import failed: {e}")
        return False

    try:
        import psutil
        print("✓ Psutil imported successfully")
    except ImportError as e:
        print(f"✗ Psutil import failed: {e}")
        return False

    # Test basic functionality
    try:
        import socket
        from datetime import datetime
        print("✓ Core Python modules imported successfully")
    except Exception as e:
        print(f"✗ Core module import failed: {e}")
        return False

    print("All dependencies are properly installed!")
    return True

if __name__ == "__main__":
    test_dependencies()