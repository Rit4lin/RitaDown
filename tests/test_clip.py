import asyncio
import tempfile
import unittest
import sys
import time
from pathlib import Path
from unittest.mock import patch

from pydantic import ValidationError
from app.downloader import DownloaderError, MediaInfo, _download_audio, _run_process, download_url
from app.main import DownloadRequest


class ClipValidationTests(unittest.TestCase):
    def test_requires_both_times_in_increasing_order(self):
        for start, end in ((None, 10), (10, None), (10, 10), (11, 10), (-1, 10)):
            with self.subTest(start=start, end=end), self.assertRaises(ValidationError):
                DownloadRequest(url='https://x.com/a', start_seconds=start, end_seconds=end)
        request = DownloadRequest(url='https://x.com/a', start_seconds=0, end_seconds=10)
        self.assertEqual((request.start_seconds, request.end_seconds), (0, 10))

    def test_rejects_clipped_subtitles(self):
        for options in ({'output_format': 'srt'}, {'subtitle_mode': 'es'}):
            with self.subTest(options=options), self.assertRaises(ValidationError):
                DownloadRequest(url='https://x.com/a', start_seconds=0, end_seconds=10, **options)


class ClipDurationTests(unittest.IsolatedAsyncioTestCase):
    async def test_reads_large_single_line_without_deadlocking(self):
        script = "import sys; sys.stdout.write('x' * 700000); sys.stdout.flush()"
        output = await _run_process([sys.executable, '-c', script], timeout_seconds=10, stage='test', failure_message='failed')
        self.assertEqual(output, b'x' * 700000)

    async def test_large_line_and_progress_callback(self):
        lines = []
        script = "import sys; sys.stdout.buffer.write(b'x' * 700000 + b'\\ncomplete\\n'); sys.stdout.flush()"
        output = await _run_process([sys.executable, '-c', script], timeout_seconds=10, stage='test', failure_message='failed', line_callback=lines.append)
        self.assertEqual(output, b'x' * 700000 + b'\ncomplete\n')
        self.assertEqual(lines, ['x' * 700000, 'complete'])

    async def test_timeout_does_not_wait_for_an_orphaned_child(self):
        parent = "import subprocess,sys; subprocess.Popen([sys.executable,'-c','import time; time.sleep(3)'])"
        started = time.monotonic()
        with self.assertRaises(DownloaderError):
            await _run_process([sys.executable, '-c', parent], timeout_seconds=0.3, stage='test', failure_message='failed')
        self.assertLess(time.monotonic() - started, 2.5)

    async def test_stops_a_process_that_exceeds_the_output_limit(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'file.part'
            script = "import pathlib,sys,time; pathlib.Path(sys.argv[1]).write_bytes(b'x'*2048); time.sleep(10)"
            started = time.monotonic()
            with patch('app.downloader.MAX_FILE_SIZE_BYTES', 1024):
                with self.assertRaisesRegex(DownloaderError, '500 MB'):
                    await _run_process([sys.executable, '-c', script, str(path)], timeout_seconds=15, stage='test', failure_message='failed', output_directory=Path(root))
            self.assertLess(time.monotonic() - started, 5)

    async def test_limit_stops_child_process_writing_the_file(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / 'file.part'
            writer = "import sys,time; f=open(sys.argv[1],'ab',buffering=0); [(f.write(b'x'*4096),time.sleep(.05)) for _ in range(200)]"
            parent = "import subprocess,sys,time; subprocess.Popen([sys.executable,'-c',sys.argv[1],sys.argv[2]]); time.sleep(15)"
            started = time.monotonic()
            with patch('app.downloader.MAX_FILE_SIZE_BYTES', 1024):
                with self.assertRaisesRegex(DownloaderError, '500 MB'):
                    await _run_process([sys.executable, '-c', parent, writer, str(path)], timeout_seconds=20, stage='test', failure_message='failed', output_directory=Path(root))
            self.assertLess(time.monotonic() - started, 5)
            size = path.stat().st_size
            await asyncio.sleep(0.5)
            self.assertEqual(path.stat().st_size, size)

    async def test_rejects_end_after_the_media_duration(self):
        media = MediaInfo('test', 'test', 20, None, None, (), None, (), ())
        with tempfile.TemporaryDirectory() as root, patch('app.downloader.analyze_url', return_value=media):
            with self.assertRaises(DownloaderError):
                await download_url('https://x.com/a', 'original', 'mp4', 'original', '192', 'none', Path(root), start_seconds=10, end_seconds=25)

    async def test_original_audio_extracts_audio_when_source_contains_video(self):
        calls = []
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)

            async def fake_run(arguments, **kwargs):
                calls.extend(arguments)
                (directory / 'result.m4a').write_bytes(b'audio')

            with patch('app.downloader._run_yt_dlp', side_effect=fake_run):
                await _download_audio('https://x.com/a', 'audio_original', '192', str(directory / 'result.%(ext)s'), directory, 60, None, [])
            self.assertIn('--extract-audio', calls)
            self.assertEqual(calls[calls.index('--audio-format') + 1], 'best')
