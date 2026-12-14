#!/usr/bin/env python
"""Development entry point"""
from app import create_app
import os

config_name = os.environ.get("FLASK_ENV", "development")
app = create_app(config_name)

if __name__ == "__main__":
    app.run(debug=True)
