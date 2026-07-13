"""5 文件交付铁律 v2 — 单元测试

验证：
1. `find_upload_audio()` 接受 song-根目录的 v1.wav（v2 铁律布局）
2. `find_upload_audio()` 在 root 没有 v1.wav 时 fallback 到 upload/v1.wav
3. `build_submission()` 文本含正确路径（旧路径绝不出现）
4. `find_upload_audio()` 在 v1.mp3 上也能找到（mp3 模式兼容）
"""
import tempfile
import unittest
from pathlib import Path

from scripts import generate_song, verify_delivery


class NamedUploadDeliveryTest(unittest.TestCase):
    """v2 布局：<歌名>_v1.wav 在歌曲根目录；upload/ 只有 lyrics.txt + submission.md + 图片.png。

    测试目的：验收「AGENTS.md §9 五文件铁律」在被代码路径上的可发现性。
    """

    def test_verify_delivery_accepts_named_v1_audio_in_root(self):
        """5 文件铁律 v2 主路径：v1.wav 在歌根目录。"""
        with tempfile.TemporaryDirectory() as tmp:
            song_dir = Path(tmp) / "所有夏天都不老"
            (song_dir / "upload").mkdir(parents=True)
            audio = song_dir / "所有夏天都不老_v1.wav"
            audio.write_bytes(b"wav")

            self.assertEqual(audio, verify_delivery.find_upload_audio(song_dir))

    def test_verify_delivery_falls_back_to_upload_dir(self):
        """v1 老版本兼容：先在歌根找不到，回退到 upload/。"""
        with tempfile.TemporaryDirectory() as tmp:
            song_dir = Path(tmp) / "破阵印"
            upload_dir = song_dir / "upload"
            upload_dir.mkdir(parents=True)
            audio = upload_dir / "破阵印_v1.wav"
            audio.write_bytes(b"wav")
            # 歌根没有 v1.wav
            self.assertEqual(audio, verify_delivery.find_upload_audio(song_dir))

    def test_verify_delivery_finds_v1_mp3(self):
        """mp3 模式兼容：先找 wav，找不到再找 mp3。"""
        with tempfile.TemporaryDirectory() as tmp:
            song_dir = Path(tmp) / "算法忘不掉你"
            (song_dir).mkdir(parents=True)
            audio = song_dir / "算法忘不掉你_v1.mp3"
            audio.write_bytes(b"id3")

            self.assertEqual(audio, verify_delivery.find_upload_audio(song_dir))

    def test_submission_uses_named_v1_audio_path(self):
        """build_submission 文本应：
        - 包含「<歌名>_v1.wav」（不带 upload/ 前缀，因为 v2 布局 v1 在歌根）
        - 不含旧交付名（upload/audio.wav、upload/audio.mp3、cover_1440.png）
        """
        text = generate_song.build_submission(
            Path("/tmp/所有夏天都不老"),
            "所有夏天都不老",
            120.0,
            "所有夏天都不老_v1.wav",
        )

        self.assertIn("所有夏天都不老_v1.wav", text)
        # 旧布局文件名不该再出现
        self.assertNotIn("upload/audio.mp3", text)
        self.assertNotIn("upload/audio.wav", text)
        self.assertNotIn("cover_1440", text)
        # 5 文件铁律提到的核心文件名应在
        self.assertIn("图片.png", text)


if __name__ == "__main__":
    unittest.main()
