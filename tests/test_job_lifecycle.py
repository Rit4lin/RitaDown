import os
import tempfile
import time
import unittest
from pathlib import Path

from app.cleanup import remove_stale_directories
from app import main


class CleanupTests(unittest.TestCase):
    def test_preserves_active_directory_and_removes_abandoned_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            active, abandoned = root / 'active', root / 'abandoned'
            active.mkdir()
            abandoned.mkdir()
            old = time.time() - 7200
            os.utime(active, (old, old))
            os.utime(abandoned, (old, old))
            remove_stale_directories(root, 3600, protected={active})
            self.assertTrue(active.exists())
            self.assertFalse(abandoned.exists())


class JobLifecycleTests(unittest.IsolatedAsyncioTestCase):
    async def test_recently_finished_job_is_not_expired_due_to_time_in_queue(self):
        now = time.time()
        job = main.DownloadJob(job_id='old', request=main.DownloadRequest(url='https://x.com/a'), created_at=now - 7200, status='ready')
        # A job that has just finished gets a full retention window.
        job.completed_at = now
        main.jobs['old'] = job
        self.addCleanup(main.jobs.clear)
        await main._prune_jobs_once()
        self.assertIn('old', main.jobs)

    async def test_expired_finished_job_is_removed(self):
        now = time.time()
        job = main.DownloadJob(job_id='expired', request=main.DownloadRequest(url='https://x.com/a'), created_at=now - 7200, status='error')
        job.completed_at = now - main.JOB_MAX_AGE_SECONDS - 1
        main.jobs['expired'] = job
        self.addCleanup(main.jobs.clear)
        await main._prune_jobs_once()
        self.assertNotIn('expired', main.jobs)
