#!/usr/bin/env python3
"""
Check if the CLIDE Web server is running properly
"""

import urllib.request
import urllib.error
import time
import sys

def check_server(url="http://localhost:5050", max_attempts=5, delay=1):
    """Check if the server is running and responding"""
    print(f"Checking if server is available at {url}")
    
    for attempt in range(max_attempts):
        try:
            with urllib.request.urlopen(url) as response:
                if response.status == 200:
                    print(f"Server is UP and responding! (Status: {response.status})")
                    return True
                else:
                    print(f"Server responded with status: {response.status}")
                    return False
        except urllib.error.URLError as e:
            print(f"Attempt {attempt+1}/{max_attempts}: Server not responding - {e.reason}")
            if attempt < max_attempts - 1:
                print(f"Waiting {delay} second(s) before retrying...")
                time.sleep(delay)
    
    print("Server is DOWN or not responding correctly")
    return False

if __name__ == "__main__":
    success = check_server()
    sys.exit(0 if success else 1) 