from http.server import BaseHTTPRequestHandler, HTTPServer 
import json 
 
STATUS_FILE = "/app/data/status.json" 
 
 
class Handler(BaseHTTPRequestHandler): 
 
    def do_GET(self): 
 
        if self.path == "/health": 
 
            self.send_response(200) 
            self.send_header("Content-Type", "application/json") 
            self.end_headers() 
 
            self.wfile.write( 
                b'{"status":"OK"}' 
            ) 
 
        elif self.path == "/status": 
 
            try: 
                with open(STATUS_FILE, "r") as f: 
                    data = f.read() 
 
                self.send_response(200) 
                self.send_header( 
                    "Content-Type", 
                    "application/json" 
                ) 
                self.end_headers() 
 
                self.wfile.write( 
                    data.encode() 
                ) 
 
            except FileNotFoundError: 
 
                self.send_response(503) 
                self.end_headers() 
 
                self.wfile.write( 
                    b'{"status":"starting"}' 
                ) 
 
        else: 
 
            self.send_response(404) 
            self.end_headers() 
 
 
server = HTTPServer( 
    ("0.0.0.0", 8000), 
    Handler 
) 
 
print("API escuchando en el puerto 8000") 
 
server.serve_forever() 
