import os
import sys
import urllib.request

try:
    urllib.request.urlopen(f"http://localhost:{os.environ.get('PORT', '8000')}/health", timeout=3)
except OSError:
    sys.exit(1)
