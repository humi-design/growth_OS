"""
cPanel/Passenger WSGI Entry Point for GrowthOS

This file is used by cPanel's Python Application feature to start the Flask application.
Place this file in your application root directory.
"""

import os
import sys

# Add the application directory to Python path
app_dir = os.path.dirname(os.path.abspath(__file__))
if app_dir not in sys.path:
    sys.path.insert(0, app_dir)

# Set the Flask application
os.environ['FLASK_APP'] = 'app'

# Import and return the Flask application
from app import create_app

# Create application instance
application = create_app()

# Required for Flask with Passenger
if __name__ == '__main__':
    application.run()
