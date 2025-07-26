#!/usr/bin/env python3
"""
Start the app in testing mode with fast responses
"""
import os
os.environ['TESTING_MODE'] = 'true'

# Now import and run the app
from main import app

if __name__ == '__main__':
    print("🧪 Starting app in TESTING MODE - API calls disabled for fast testing")
    app.run(host='0.0.0.0', port=5000, debug=True)