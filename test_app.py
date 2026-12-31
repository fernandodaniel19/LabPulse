import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
from fastapi.testclient import TestClient
import app


class TicketTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        db = patch.object(app, "DB", Path(folder.name) / "test.db")
        db.start()
        self.addCleanup(db.stop)
        self.client = TestClient(app.app)
        self.report = dict(asset="PC-08", problem="Sin red", priority="Media")

    def test_history_and_priority(self):
        self.client.post("/api/tickets", json=self.report)
        self.client.post("/api/tickets", json=dict(self.report, priority="Alta"))
        first = self.client.get("/api/tickets").json()[0]
        self.assertEqual((first["priority"], first["reports"]), ("Alta", 2))

    def test_resolution(self):
        self.assertEqual(self.client.post("/api/tickets", json=self.report).status_code, 201)
        for number, expected in [(1, 200), (1, 409), (9, 404)]:
            response = self.client.patch(f"/api/tickets/{number}/resolve",
                                         json={"solution": "Cambio de cable"})
            self.assertEqual(response.status_code, expected)
        self.assertEqual(self.client.get("/api/tickets").json()[0]["solution"], "Cambio de cable")

    def test_blank_problem(self):
        result = self.client.post("/api/tickets", json=dict(self.report, problem="      "))
        self.assertEqual(result.status_code, 422)
