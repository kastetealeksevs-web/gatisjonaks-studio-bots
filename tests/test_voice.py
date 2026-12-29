import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.voice import synthesize


class VoiceBotTests(unittest.TestCase):
    def test_rejects_empty_text(self):
        with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"):
            self.assertEqual(synthesize("  ", "/no/model.onnx", "/tmp/out.wav"), 2)

    def test_rejects_missing_model(self):
        with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"):
            self.assertEqual(synthesize("Hello", "/no/model.onnx", "/tmp/out.wav"), 2)

    def test_accepts_successful_synthesis_when_output_exists(self):
        with tempfile.TemporaryDirectory() as folder:
            model = Path(folder) / "voice.onnx"
            model.write_bytes(b"model")
            output = Path(folder) / "voice.wav"
            def fake_run(command, check=False):
                output.write_bytes(b"RIFF")
                return Mock(returncode=0)
            with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"), patch("studio_bots.voice.subprocess.run", side_effect=fake_run):
                self.assertEqual(synthesize("Hello there", str(model), str(output)), 0)
                self.assertGreater(output.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
