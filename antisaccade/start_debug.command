#!/usr/bin/env bash
# First-time setup on macOS: run `chmod +x start_debug.command` in Terminal, then double-click to launch.

set -u
cd "$(dirname "$0")" || exit 1

PORT=8000
TARGET_URL="http://localhost:${PORT}/index.html"

echo "============================================================"
echo "  GazeFollower2 + jsPsych Local Debug Server (macOS)"
echo "  Root Dir : $(pwd)"
echo "  URL      : ${TARGET_URL}"
echo "  Stop     : Press Ctrl+C in this window"
echo "============================================================"
echo ""

# Open default browser after a short delay in the background
(sleep 2 && open "${TARGET_URL}") &

# 1. Try python3 (custom handler with proper MIME types and Cache-Control: no-store)
if command -v python3 >/dev/null 2>&1; then
  echo "[INFO] Starting local server with: python3"
  python3 - "$PORT" <<'PYEOF'
import http.server
import sys

port = int(sys.argv[1])

class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        '.js': 'application/javascript',
        '.mjs': 'application/javascript',
        '.wasm': 'application/wasm',
        '.task': 'application/octet-stream',
        '.html': 'text/html; charset=utf-8',
        '.css': 'text/css',
        '.json': 'application/json',
    }

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        super().end_headers()

Server = getattr(http.server, 'ThreadingHTTPServer', http.server.HTTPServer)
with Server(('127.0.0.1', port), NoCacheHandler) as httpd:
    print(f'Serving at http://localhost:{port} (Press Ctrl+C to stop)', flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print('\nServer stopped.')
PYEOF
  exit 0
fi

# 2. Try npx serve
if command -v npx >/dev/null 2>&1; then
  echo "[INFO] Starting local server with: npx serve"
  npx --yes serve -l "${PORT}" --no-etag .
  exit 0
fi

# 3. Try ruby
if command -v ruby >/dev/null 2>&1; then
  echo "[INFO] Starting local server with: ruby"
  ruby -run -e httpd . -p "${PORT}"
  exit 0
fi

# 4. Try php
if command -v php >/dev/null 2>&1; then
  echo "[INFO] Starting local server with: php"
  php -S "localhost:${PORT}"
  exit 0
fi

echo "[ERROR] No supported local HTTP server runtime found (python3 / npx / ruby / php)."
echo "Please install Python 3 or Node.js and try again."
read -r -p "Press Enter to exit..."
exit 1
