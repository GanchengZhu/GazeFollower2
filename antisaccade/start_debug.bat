@echo off
setlocal EnableExtensions
cd /d "%~dp0"

set "PORT=8000"
set "TARGET_URL=http://localhost:%PORT%/index.html"

echo ============================================================
echo   GazeFollower2 + jsPsych Local Debug Server (Windows)
echo   Root Dir : %CD%
echo   URL      : %TARGET_URL%
echo   Stop     : Press Ctrl+C in this window
echo ============================================================
echo.

REM Launch default browser after 2 seconds in background
start "" /b cmd /c "timeout /t 2 /nobreak >nul && start %TARGET_URL%"

REM 1. Try python
python -c "import http.server" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Starting local server with: python
    python -c "import http.server, socketserver, sys; Handler = type('NoCacheHandler', (http.server.SimpleHTTPRequestHandler,), {'extensions_map': {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'application/javascript', '.mjs': 'application/javascript', '.wasm': 'application/wasm', '.task': 'application/octet-stream', '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.json': 'application/json'}, 'end_headers': lambda self: (self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate'), self.send_header('Pragma', 'no-cache'), http.server.SimpleHTTPRequestHandler.end_headers(self))}); Server = getattr(http.server, 'ThreadingHTTPServer', http.server.HTTPServer); srv = Server(('127.0.0.1', int(sys.argv[1])), Handler); print('Serving at http://localhost:' + sys.argv[1]); srv.serve_forever()" %PORT%
    goto :end
)

REM 2. Try py -3
py -3 -c "import http.server" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Starting local server with: py -3
    py -3 -c "import http.server, socketserver, sys; Handler = type('NoCacheHandler', (http.server.SimpleHTTPRequestHandler,), {'extensions_map': {**http.server.SimpleHTTPRequestHandler.extensions_map, '.js': 'application/javascript', '.mjs': 'application/javascript', '.wasm': 'application/wasm', '.task': 'application/octet-stream', '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.json': 'application/json'}, 'end_headers': lambda self: (self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate'), self.send_header('Pragma', 'no-cache'), http.server.SimpleHTTPRequestHandler.end_headers(self))}); Server = getattr(http.server, 'ThreadingHTTPServer', http.server.HTTPServer); srv = Server(('127.0.0.1', int(sys.argv[1])), Handler); print('Serving at http://localhost:' + sys.argv[1]); srv.serve_forever()" %PORT%
    goto :end
)

REM 3. Try npx serve
where npx >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Starting local server with: npx serve
    npx --yes serve -l %PORT% --no-etag .
    goto :end
)

REM 4. Fallback: Built-in Windows PowerShell System.Net.HttpListener (no Python/Node required)
echo [INFO] Python and Node.js not found. Falling back to built-in PowerShell HTTP server...
powershell -NoProfile -ExecutionPolicy Bypass -Command "$root = (Get-Location).Path; $prefix = 'http://localhost:%PORT%/'; $mime = @{ '.js'='application/javascript'; '.mjs'='application/javascript'; '.wasm'='application/wasm'; '.task'='application/octet-stream'; '.html'='text/html; charset=utf-8'; '.css'='text/css'; '.json'='application/json'; '.png'='image/png'; '.jpg'='image/jpeg'; '.svg'='image/svg+xml'; '.ico'='image/x-icon' }; $listener = New-Object System.Net.HttpListener; $listener.Prefixes.Add($prefix); $listener.Start(); Write-Host ('Serving at ' + $prefix + ' (Press Ctrl+C to stop)'); try { while ($listener.IsListening) { $ctx = $listener.GetContext(); $req = $ctx.Request; $res = $ctx.Response; $res.Headers['Cache-Control'] = 'no-store, no-cache, must-revalidate'; $res.Headers['Pragma'] = 'no-cache'; $relPath = [System.Uri]::UnescapeDataString($req.Url.AbsolutePath.TrimStart('/')); if ([string]::IsNullOrEmpty($relPath)) { $relPath = 'index.html' }; $fullPath = [System.IO.Path]::GetFullPath((Join-Path $root $relPath)); if (-not $fullPath.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) { $res.StatusCode = 403; $res.Close(); continue }; if (Test-Path -LiteralPath $fullPath -PathType Leaf) { $ext = [System.IO.Path]::GetExtension($fullPath).ToLowerInvariant(); $res.ContentType = if ($mime.ContainsKey($ext)) { $mime[$ext] } else { 'application/octet-stream' }; $bytes = [System.IO.File]::ReadAllBytes($fullPath); $res.ContentLength64 = $bytes.Length; $res.StatusCode = 200; $res.OutputStream.Write($bytes, 0, $bytes.Length) } else { $res.StatusCode = 404; $msg = [System.Text.Encoding]::UTF8.GetBytes('404 Not Found'); $res.OutputStream.Write($msg, 0, $msg.Length) }; $res.Close() } } finally { $listener.Stop(); $listener.Close() }"

:end
echo.
echo Server stopped.
pause
endlocal
