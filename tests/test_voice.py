import shutil
import sys
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch, Mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.voice import synthesize, synthesize_espeak, synthesize_multilingual, validate_wav


def write_wav(path: Path):
    with wave.open(str(path), "wb") as audio:
        audio.setnchannels(1)
        audio.setsampwidth(2)
        audio.setframerate(22050)
        audio.writeframes(b"\x00\x00" * 2205)


class VoiceBotTests(unittest.TestCase):
    def make_model(self, folder):
        model = Path(folder) / "voice.onnx"
        model.write_bytes(b"model")
        Path(str(model) + ".json").write_text("{}", encoding="utf-8")
        return model

    def test_rejects_empty_text(self):
        with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"):
            self.assertEqual(synthesize("  ", "/no/model.onnx", "/tmp/out.wav"), 2)

    def test_rejects_missing_model_and_config(self):
        with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"):
            self.assertEqual(synthesize("Hello", "/no/model.onnx", "/tmp/out.wav"), 2)
        with tempfile.TemporaryDirectory() as folder:
            model = Path(folder) / "voice.onnx"
            model.write_bytes(b"model")
            with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"):
                self.assertEqual(synthesize("Hello", str(model), str(Path(folder) / "out.wav")), 2)

    def test_accepts_successful_piper_synthesis_and_verifies_real_wav(self):
        with tempfile.TemporaryDirectory() as folder:
            model = self.make_model(folder)
            output = Path(folder) / "voice.wav"
            def fake_run(command, **kwargs):
                write_wav(output)
                return Mock(returncode=0, stderr="")
            with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"), \
                 patch("studio_bots.voice.subprocess.run", side_effect=fake_run) as mocked:
                self.assertEqual(synthesize("Hello there", str(model), str(output)), 0)
            self.assertEqual(mocked.call_args.args[0][1:5], ["-m", "piper", "-m", str(model)])
            self.assertTrue(validate_wav(output)["passed"])

    def test_rejects_corrupt_wav_even_when_piper_returns_success(self):
        with tempfile.TemporaryDirectory() as folder:
            model = self.make_model(folder)
            output = Path(folder) / "bad.wav"
            def fake_run(command, **kwargs):
                output.write_bytes(b"RIFF")
                return Mock(returncode=0, stderr="")
            with patch("studio_bots.voice.shutil.which", return_value="/usr/bin/python3"), \
                 patch("studio_bots.voice.subprocess.run", side_effect=fake_run):
                self.assertEqual(synthesize("Hello", str(model), str(output)), 1)

    def test_rejects_missing_python_runtime(self):
        with patch("studio_bots.voice.shutil.which", return_value=None):
            self.assertEqual(synthesize("Hello", "/no/model.onnx", "/tmp/out.wav"), 2)

    def test_espeak_fallback_rejects_empty_text_and_unknown_language(self):
        self.assertEqual(synthesize_espeak("", "lv", "/tmp/lv.wav"), 2)
        self.assertEqual(synthesize_espeak("Sveiki", "de", "/tmp/de.wav"), 2)

    @unittest.skipUnless(shutil.which("espeak-ng"), "eSpeak NG unavailable")
    def test_real_espeak_generates_lv_ru_en_wav_files(self):
        with tempfile.TemporaryDirectory() as folder:
            result = synthesize_multilingual({
                "lv": "Sveiki! Šis ir latviešu valodas balss tests.",
                "ru": "Здравствуйте! Это тест русского голоса.",
                "en": "Hello! This is an English voice test.",
            }, folder)
            self.assertTrue(result["passed"], result["languages"])
            for language in ("lv", "ru", "en"):
                path = Path(result["languages"][language]["output"])
                self.assertTrue(validate_wav(path)["passed"])


if __name__ == "__main__":
    unittest.main()
