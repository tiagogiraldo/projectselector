#!/usr/bin/env python3
"""
Start the demo interface on an available port.
"""

import socket
import sys
import os

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def find_available_port(start_port=7860, max_attempts=10):
    """Find an available port starting from start_port."""
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('127.0.0.1', port))
                return port
        except OSError:
            continue
    return None

def main():
    """Start the demo interface."""
    print("🚀 Starting AI Investment Evaluator Demo")
    
    # Find available port
    port = find_available_port()
    if port is None:
        print("❌ Could not find an available port")
        sys.exit(1)
    
    print(f"📡 Using port {port}")
    
    try:
        from demo_interface import create_demo_interface
        
        interface = create_demo_interface()
        print(f"🌐 Demo interface starting on http://127.0.0.1:{port}")
        print("📝 Try these example projects:")
        print("   1. Solar Panel Installation Project requires $50,000 initial investment...")
        print("   2. Equipment Upgrade costs $75,000 initially...")
        print("   3. Research Project needs $100,000 upfront investment...")
        
        interface.launch(
            server_name="127.0.0.1",
            server_port=port,
            share=False,
            debug=False,
            show_error=True,
            quiet=False
        )
        
    except Exception as e:
        print(f"❌ Failed to start demo interface: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()