from functools import partial
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory=str(BASE_DIR))
    print("Frontend su http://localhost:3000/simulatore.html")
    print("Versione completa: http://localhost:3000/simulatore_completo.html")
    HTTPServer(("127.0.0.1", 3000), handler).serve_forever()
