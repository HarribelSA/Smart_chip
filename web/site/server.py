# Serves the Yaqiz page with the right file types (Windows often maps .js/.mjs wrongly,
# which stops the AI person detector from loading), then opens the browser.
import http.server, socketserver, webbrowser, threading, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
H = http.server.SimpleHTTPRequestHandler
H.extensions_map.update({".js": "text/javascript", ".mjs": "text/javascript", ".wasm": "application/wasm", ".mp4": "video/mp4", ".html": "text/html; charset=utf-8"})
PORT = 8000
threading.Timer(1.0, lambda: webbrowser.open(f"http://localhost:{PORT}/index.html")).start()
with socketserver.TCPServer(("127.0.0.1", PORT), H) as s:
    print(f"YAQIZ: http://localhost:{PORT}/index.html  (Ctrl+C to stop)")
    s.serve_forever()
