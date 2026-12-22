
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from uuid import uuid4

DATA_FILE = Path("notes.json")


class NotesAPI(BaseHTTPRequestHandler):

    def respond(self, status, data):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def load_notes(self):
        if DATA_FILE.exists():
            return json.loads(DATA_FILE.read_text())
        return []

    def save_notes(self, notes):
        DATA_FILE.write_text(json.dumps(notes, indent=2))

    def do_GET(self):
        notes = self.load_notes()

        if self.path == "/notes":
            return self.respond(200, notes)

        note_id = self.path.split("/")[-1]
        note = next((n for n in notes if n["id"] == note_id), None)

        if note:
            return self.respond(200, note)

        return self.respond(404, {"error": "Note not found"})

    def do_POST(self):
        if self.path != "/notes":
            return self.respond(404, {"error": "Not found"})

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))

            if not isinstance(data.get("title"), str) or not data["title"].strip():
                return self.respond(400, {"error": "Title is required"})

            notes = self.load_notes()
            note = {
                "id": str(uuid4()),
                "title": data["title"],
                "content": data.get("content", "")
            }

            notes.append(note)
            self.save_notes(notes)
            return self.respond(201, note)

        except (ValueError, TypeError):
            return self.respond(400, {"error": "Invalid JSON"})

    def do_DELETE(self):
        note_id = self.path.split("/")[-1]
        notes = self.load_notes()
        updated = [n for n in notes if n["id"] != note_id]

        if len(notes) == len(updated):
            return self.respond(404, {"error": "Note not found"})

        self.save_notes(updated)
        return self.respond(200, {"message": "Note deleted"})


if __name__ == "__main__":
    print("Notes API running at http://localhost:8000")
    HTTPServer(("0.0.0.0", 8000), NotesAPI).serve_forever()
