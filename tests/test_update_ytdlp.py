import unittest

from scripts.update_ytdlp import update


class UpdateYtdlpTests(unittest.TestCase):
    def test_updates_dependency_and_patch_version(self):
        req, version, changed = update('yt-dlp[default,curl-cffi]==2026.11.23\n', '1.4.0\n', '2026.12.12')
        self.assertEqual(req, 'yt-dlp[default,curl-cffi]==2026.12.12\n')
        self.assertEqual(version, '1.4.1\n')
        self.assertTrue(changed)

    def test_does_not_downgrade(self):
        req = 'yt-dlp[default,curl-cffi]==2026.12.12\n'
        self.assertEqual(update(req, '1.4.1\n', '2026.11.23'), (req, '1.4.1\n', False))

    def test_rejects_unexpected_input(self):
        with self.assertRaises(ValueError):
            update('yt-dlp==2026.11.23\n', '1.4.0', '2026.12.12')
        with self.assertRaises(ValueError):
            update('yt-dlp[default,curl-cffi]==2026.11.23\n', '1.4.0', '2026.12.12.dev1')
