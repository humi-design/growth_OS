#!/usr/bin/env python3
"""
GrowthOS - AI-Powered B2B Lead Generation Platform
Application Entry Point
"""

import os
import sys

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app

# Create the Flask application
app = create_app()

if __name__ == '__main__':
    # Get host and port from environment or use defaults
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', '5000'))
    debug = os.getenv('FLASK_ENV', 'development') == 'development'
    
    print(f"""
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   ███████╗██████╗  █████╗  ██████╗███████╗██████╗ ██╗    ║
║   ██╔════╝██╔══██╗██╔══██╗██╔════╝██╔════╝██╔══██╗██║    ║
║   █████╗  ██████╔╝███████║██║     █████╗  ██║  ██║██║    ║
║   ██╔══╝  ██╔══██╗██╔══██║██║     ██╔══╝  ██║  ██║╚═╝    ║
║   ███████╗██║  ██║██║  ██║╚██████╗███████╗██████╔╝██╗    ║
║   ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝╚══════╝╚═════╝ ╚═╝    ║
║                                                           ║
║   AI-Powered B2B Lead Generation Platform                 ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

Starting GrowthOS on {host}:{port}
Debug mode: {'ON' if debug else 'OFF'}

Default login: admin / admin123

""")
    
    app.run(host=host, port=port, debug=debug)
