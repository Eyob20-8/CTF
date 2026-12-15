from http.server import HTTPServer, SimpleHTTPRequestHandler
import base64
import sys

class AuthHandler(SimpleHTTPRequestHandler):
    def do_AUTHHEAD(self):
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="CTF"')
        self.send_header('Content-type', 'text/html')
        self.end_headers()

    def do_GET(self):
        if not self.headers.get('Authorization'):
            self.do_AUTHHEAD()
            self.wfile.write(b'Unauthorized')
            return
        auth = self.headers['Authorization']
        try:
            auth_str = auth.split(' ')[1]
            username, password = base64.b64decode(auth_str).decode().split(':')
        except Exception:
            self.do_AUTHHEAD()
            self.wfile.write(b'Invalid Auth Format')
            return
            
        if username == 'Daniel' and password == 'pqv80dbnlmkiedbc23@l.':
            SimpleHTTPRequestHandler.do_GET(self)
        else:
            self.do_AUTHHEAD()
            self.wfile.write(b'Unauthorized')

httpd = HTTPServer(('10.240.68.200', 8080), AuthHandler)
print("Serving on port 8080 with Basic Auth... (Press Ctrl+C to stop)")
try:
    httpd.serve_forever()
except KeyboardInterrupt:
    print("\n[!] Server stopped by user. Goodbye!")
    sys.exit(0)
