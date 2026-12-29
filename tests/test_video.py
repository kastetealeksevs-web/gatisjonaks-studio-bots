import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from studio_bots.video import render_vertical_video, validate_probe


class VideoBotTests(unittest.TestCase):
    def valid_probe(self):
        return {
            "streams": [
                {"codec_type": "video", "width": 1080, "height": 1920, "avg_frame_rate": "30/1", "codec_name": "h264"},
                {"codec_type": "audio", "codec_name": "aac"},
            ],
            "format": {"duration": "205.5"},
        }

    def test_accepts_vertical_video_with_audio_and_valid_frame_rate(self):
        result = validate_probe(self.valid_probe())
        self.assertTrue(result["passed"])
        self.assertEqual(result["fps"], 30.0)
        self.assertEqual(result["duration_seconds"], 205.5)

    def test_rejects_landscape_silent_and_low_frame_rate(self):
        result = validate_probe({
            "streams": [
                {"codec_type": "video", "width": 1920, "height": 1080, "avg_frame_rate": "18/1"},
            ],
            "format": {"duration": "9"},
        })
        self.assertFalse(result["passed"])
        self.assertGreaterEqual(len(result["errors"]), 3)

    def test_rejects_non_finite_duration_and_malformed_dimensions(self):
        result = validate_probe({
            "streams": [{"codec_type": "video", "width": "bad", "height": "0", "avg_frame_rate": "0/0"}],
            "format": {"duration": "Infinity"},
        })
        self.assertFalse(result["passed"])
        self.assertTrue(any("dimensions" in error for error in result["errors"]))
        self.assertTrue(any("finite" in error for error in result["errors"]))

    def test_renders_vertical_mp4_and_runs_post_render_qa(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp4"
            target = Path(folder) / "vertical.mp4"
            source.write_bytes(b"source")
            def fake_run(command, **kwargs):
                target.write_bytes(b"rendered")
                return Mock(returncode=0, stderr="")
            with patch("studio_bots.video.shutil.which", return_value="/usr/bin/ffmpeg"), \
                 patch("studio_bots.video.subprocess.run", side_effect=fake_run) as mocked, \
                 patch("studio_bots.video.validate_file", return_value={"passed": True, "errors": []}) as qa:
                result = render_vertical_video(source, target)
            self.assertTrue(result["passed"])
            self.assertTrue(result["rendered"])
            self.assertIn("1080x1920", result["render_command"])
            self.assertTrue(any(arg.startswith("scale=1080:1920") for arg in mocked.call_args.args[0]))
            qa.assert_called_once_with(target)

    def test_blocks_missing_ffmpeg_and_missing_source(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "missing.mp4"
            target = Path(folder) / "out.mp4"
            with patch("studio_bots.video.shutil.which", return_value=None):
                self.assertFalse(render_vertical_video(source, target)["passed"])
            with patch("studio_bots.video.shutil.which", return_value="/usr/bin/ffmpeg"):
                self.assertIn("missing", render_vertical_video(source, target)["errors"][0])


    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "FFmpeg/ffprobe unavailable")
    def test_real_ffmpeg_render_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp4"
            target = Path(folder) / "vertical.mp4"
            ffmpeg = shutil.which("ffmpeg")
            command = [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-f", "lavfi", "-i", "testsrc=size=640x360:rate=30:duration=1",
                "-f", "lavfi", "-i", "sine=frequency=1000:sample_rate=44100:duration=1",
                "-shortest", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", str(source),
            ]
            subprocess.run(command, check=True, capture_output=True, timeout=90)
            result = render_vertical_video(source, target)
            self.assertTrue(result["passed"], result.get("errors"))
            self.assertTrue(target.is_file())
            self.assertEqual(result["width"], 1080)
            self.assertEqual(result["height"], 1920)
            self.assertEqual(result["fps"], 30.0)

    def test_rejects_same_input_output_path(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "same.mp4"
            source.write_bytes(b"video")
            with patch("studio_bots.video.shutil.which", return_value="/usr/bin/ffmpeg"):
                result = render_vertical_video(source, source)
        self.assertFalse(result["passed"])
        self.assertIn("different", result["errors"][0])


    def test_rejects_malformed_probe_shapes_without_crashing(self):
        self.assertFalse(validate_probe(None)["passed"])
        self.assertFalse(validate_probe({"streams": None})["passed"])
        self.assertFalse(validate_probe({"streams": ["not-a-stream"]})["passed"])

    def test_requires_h264_aac_and_uses_fallback_frame_rate(self):
        probe = self.valid_probe()
        probe["streams"][0]["avg_frame_rate"] = "0/0"
        probe["streams"][0]["r_frame_rate"] = "30/1"
        probe["streams"][0]["codec_name"] = "hevc"
        probe["streams"][1]["codec_name"] = "opus"
        result = validate_probe(probe)
        self.assertFalse(result["passed"])
        self.assertEqual(result["fps"], 30.0)
        self.assertIn("Video codec must be H.264.", result["errors"])
        self.assertIn("Audio codec must be AAC.", result["errors"])

    def test_removes_partial_output_when_ffmpeg_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp4"
            target = Path(folder) / "failed.mp4"
            source.write_bytes(b"source")
            def fake_run(command, **kwargs):
                target.write_bytes(b"partial")
                return Mock(returncode=1, stderr="render failed")
            with patch("studio_bots.video.shutil.which", return_value="/usr/bin/ffmpeg"), \
                 patch("studio_bots.video.subprocess.run", side_effect=fake_run):
                result = render_vertical_video(source, target)
            self.assertFalse(result["passed"])
            self.assertFalse(target.exists())

    def test_rejects_non_mp4_output_before_running_ffmpeg(self):
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp4"
            target = Path(folder) / "vertical.mov"
            source.write_bytes(b"source")
            with patch("studio_bots.video.shutil.which", return_value="/usr/bin/ffmpeg"), \
                 patch("studio_bots.video.subprocess.run") as mocked:
                result = render_vertical_video(source, target)
            self.assertFalse(result["passed"])
            self.assertIn(".mp4", result["errors"][0])
            mocked.assert_not_called()


if __name__ == "__main__":
    unittest.main()
