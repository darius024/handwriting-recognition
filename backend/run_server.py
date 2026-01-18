#!/usr/bin/env python3
"""
Quick launcher for the Handwriting Recognition API server.

Usage:
    python run_server.py
    python run_server.py --port 5000
    python run_server.py --debug
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.api import run_server

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run Handwriting Recognition API server')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    parser.add_argument('--port', '-p', type=int, default=5000, help='Port to listen on')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    run_server(host=args.host, port=args.port, debug=args.debug)
