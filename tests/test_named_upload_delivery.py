import tempfile
import unittest
from pathlib import Path

from scripts import generate_song, verify_delivery


class NamedUploadDeliveryTest(unittest.TestCase):
    def test_verify_delivery_accepts_named_v1_audio(self):
        with tempfile.TemporaryDirectory() as tmp:
            song_dir = Path(tmp) / "所有夏天都不老"
            upload_dir = song_dir / "upload"
            upload_dir.mkdir(parents=True)
            audio = upload_dir / "所有夏天都不老_v1.wav"
            audio.write_bytes(b"wav")

            self.assertEqual(audio, verify_delivery.find_upload_audio(song_dir))

    def test_submission_uses_named_v1_audio_path(self):
        text = generate_song.build_submission(
            Path("/tmp/所有夏天都不老"),
            "所有夏天都不老",
            120.0,
            "所有夏天都不老_v1.wav",
        )

        self.assertIn("upload/所有夏天都不老_v1.wav", text)
        self.assertNotIn("upload/audio.mp3", text)


if __name__ == "__main__":
    unittest.main()
