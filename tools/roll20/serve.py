"""Serve tools/roll20/ on http://127.0.0.1:8765 so the Roll20 editor page can fetch
import_npc.js, the npcs/*.json statblocks and the drawn/ map scripts (README, Characters).
    python tools/roll20/serve.py
"""
import http.server
from functools import partial
from pathlib import Path


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        # Chrome blocks a public https page from reading localhost without these two.
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Private-Network", "true")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Methods", "GET")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.end_headers()


if __name__ == "__main__":
    here = str(Path(__file__).resolve().parent)
    http.server.ThreadingHTTPServer(("127.0.0.1", 8765), partial(Handler, directory=here)).serve_forever()
