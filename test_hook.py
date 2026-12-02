import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hook import reminder


class HookTest(unittest.TestCase):
    def test_only_linked_project_models_are_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d).resolve()
            (root / "worker.py").write_text("# haze: models/worker.hz\n# haze: ../outside.hz\n")
            data = {"tool_name": "Edit", "tool_input": {"file_path": "worker.py"}}
            run = subprocess.run([sys.executable, str(Path(__file__).with_name("hook.py").resolve())],
                                 input=json.dumps(data), capture_output=True, text=True, cwd=root, check=True)
            note = json.loads(run.stdout)["hookSpecificOutput"]["additionalContext"]
            self.assertIn("models/worker.hz", note)
            self.assertNotIn("outside", note)
            self.assertEqual(reminder(root, {**data, "tool_name": "Read"}), "")
            self.assertEqual(reminder(root, {"toolName": "edit", "toolArgs": '{"path":"worker.py"}'}), note)
