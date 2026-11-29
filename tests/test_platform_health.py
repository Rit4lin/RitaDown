import subprocess
import unittest
from unittest.mock import patch

from scripts.platform_health import check_platform


class PlatformHealthTests(unittest.TestCase):
    @patch('scripts.platform_health.subprocess.run')
    def test_distinguishes_restricted_reference_from_extractor_error(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, '', 'ERROR: Account authentication is required')
        self.assertEqual(check_platform('Reddit', 'https://example.test')[1], 'restricted')
        run.return_value = subprocess.CompletedProcess([], 1, '', 'ERROR: extraction failed')
        self.assertEqual(check_platform('Reddit', 'https://example.test')[1], 'error')

    @patch('scripts.platform_health.subprocess.run')
    def test_distinguishes_blocked_ip_and_unavailable_reference(self, run):
        run.return_value = subprocess.CompletedProcess([], 1, '', 'ERROR: Your IP address is blocked')
        self.assertEqual(check_platform('TikTok', 'https://example.test')[1], 'blocked')
        run.return_value = subprocess.CompletedProcess([], 1, '', 'ERROR: This video is unavailable')
        self.assertEqual(check_platform('YouTube', 'https://example.test')[1], 'unavailable')

    @patch('scripts.platform_health.subprocess.run')
    def test_success_only_means_metadata_was_extracted(self, run):
        run.return_value = subprocess.CompletedProcess([], 0, '{"id": "123"}', '')
        self.assertEqual(check_platform('YouTube', 'https://example.test')[1], 'ok')
