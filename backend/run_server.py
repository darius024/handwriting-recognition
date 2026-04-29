#!/usr/bin/env python3
"""
Quick launcher for the Handwriting Recognition API server.

Usage:
    python run_server.py
    python run_server.py --port 5000
    python run_server.py --debug
"""

from src.api import run_server

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run Handwriting Recognition API server')
    # Default to loopback so the dev server is not accidentally exposed on
    # every network interface; pass --host 0.0.0.0 explicitly to override.
    parser.add_argument('--host', default='127.0.0.1', help='Host to bind to')
    parser.add_argument('--port', '-p', type=int, default=5000, help='Port to listen on')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    run_server(host=args.host, port=args.port, debug=args.debug)
