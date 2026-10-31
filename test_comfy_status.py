import time
import unittest
from unittest.mock import patch

import app


class ComfyStatusTests(unittest.TestCase):
    def setUp(self):
        self.saved = {
            name: getattr(app, name)
            for name in (
                "comfy_process", "comfy_started_at", "clip_prompt_id",
                "clip_started_at", "clip_finished_at", "clip_state",
                "clip_error", "clip_settings", "last_comfy_stats",
                "last_comfy_stats_at",
            )
        }
        app.comfy_process = None
        app.comfy_started_at = time.time()
        app.clip_prompt_id = "a" * 32
        app.clip_started_at = time.time() - 80
        app.clip_finished_at = None
        app.clip_state = "running"
        app.clip_error = None
        app.clip_settings = {"resolution": "360p", "steps": 6}
        app.last_comfy_stats = None
        app.last_comfy_stats_at = None

    def tearDown(self):
        for name, value in self.saved.items():
            setattr(app, name, value)

    def test_busy_job_reuses_healthy_stats_without_blocking_on_stats_endpoint(self):
        app.last_comfy_stats = {
            "system": {"comfyui_version": "test"},
            "devices": [{"name": "test GPU", "vram_total": 100, "vram_free": 40}],
        }
        app.last_comfy_stats_at = time.time() - 20
        with patch.object(app, "comfy_request", side_effect=AssertionError("busy status must not call ComfyUI")), patch.object(
            app, "clip_status", return_value={"state": "running"}
        ):
            result = app.comfy_status()
        self.assertTrue(result["online"])
        self.assertTrue(result["telemetry_stale"])
        self.assertEqual(result["device"], "test GPU")
        self.assertEqual(result["clip"]["state"], "running")

    def test_stats_timeout_keeps_job_running_when_comfy_process_is_alive(self):
        with patch.object(app, "comfy_request", side_effect=TimeoutError("stats timeout")), patch.object(
            app, "wsl_comfy_started_at", return_value=time.time()
        ), patch.object(app, "clip_status", return_value={"state": "running"}):
            result = app.comfy_status()
        self.assertTrue(result["online"])
        self.assertTrue(result["telemetry_stale"])
        self.assertIn("stats timeout", result["telemetry_error"])
        self.assertEqual(app.clip_state, "running")

    def test_dead_backend_marks_active_job_failed(self):
        with patch.object(app, "comfy_request", side_effect=TimeoutError("connection refused")), patch.object(
            app, "wsl_comfy_started_at", return_value=None
        ):
            result = app.comfy_status()
        self.assertFalse(result["online"])
        self.assertEqual(result["clip"]["state"], "error")
        self.assertIn("process exited", result["clip"]["error"])

    def test_explicit_comfyui_execution_error_remains_a_failure(self):
        response = {
            app.clip_prompt_id: {"status": {"status_str": "error", "completed": False}}
        }
        with patch.object(app, "comfy_request", return_value=response):
            result = app.clip_status()
        self.assertEqual(result["state"], "error")
        self.assertIn("execution error", result["error"])


if __name__ == "__main__":
    unittest.main()
