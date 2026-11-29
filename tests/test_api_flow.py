import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import main
from app.downloader import DownloadedFile


class DownloadFlowTests(unittest.TestCase):
    def test_enqueue_process_and_deliver_file(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)

            async def fake_download(url, quality, output_format, codec, audio_quality,
                                    subtitle_mode, download_root, *, job_id, **kwargs):
                directory = download_root / job_id
                directory.mkdir()
                path = directory / 'media.mp4'
                path.write_bytes(f"clip {kwargs['start_seconds']}-{kwargs['end_seconds']}".encode())
                return DownloadedFile(path, 'media.mp4', 'video/mp4', directory)

            with patch.object(main, 'DOWNLOAD_ROOT', root), \
                 patch.object(main, 'validate_media_url', return_value=SimpleNamespace(url='https://x.com/test')), \
                 patch.object(main, 'download_url', side_effect=fake_download):
                with TestClient(main.app) as client:
                    response = client.post('/api/jobs', json={'url': 'https://x.com/test', 'start_seconds': 10, 'end_seconds': 15})
                    self.assertEqual(response.status_code, 202)
                    job_id = response.json()['job']['id']
                    deadline = time.monotonic() + 5
                    while time.monotonic() < deadline:
                        job = client.get(f'/api/jobs/{job_id}').json()['job']
                        if job['status'] == 'ready':
                            break
                        time.sleep(0.01)
                    self.assertEqual(job['status'], 'ready')
                    response = client.get(job['file_url'])
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.content, b'clip 10-15')
                    self.assertFalse((root / job_id).exists())
                    self.assertEqual(client.get(f'/api/jobs/{job_id}').status_code, 404)
