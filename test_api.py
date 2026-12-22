import unittest
import threading
import tempfile
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

import json
import app


class APITest(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        app.DATA_FILE = Path(self.temp.name) / "notes.json"
        self.server = app.HTTPServer(("127.0.0.1", 0), app.NotesAPI)
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.server.server_port}/notes"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.temp.cleanup()

    def test_create_and_get_note(self):
        data = json.dumps({"title": "Test", "content": "Hello"}).encode()
        request = Request(
            self.url, data=data, headers={"Content-Type": "application/json"}
        )

        note = json.loads(urlopen(request).read())
        result = json.loads(urlopen(self.url + "/" + note["id"]).read())
        self.assertEqual(result["title"], "Test")

    def test_delete_note(self):
        data = json.dumps({"title": "Delete me"}).encode()
        request = Request(
            self.url, data=data, headers={"Content-Type": "application/json"}
        )

        note = json.loads(urlopen(request).read())
        request = Request(self.url + "/" + note["id"], method="DELETE")
        self.assertEqual(urlopen(request).status, 200)


if __name__ == "__main__":
    unittest.main()
