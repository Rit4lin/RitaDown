import unittest

from scripts.check_release_version import version_increased


class ReleaseVersionTests(unittest.TestCase):
    def test_only_accepts_an_increased_semantic_version(self):
        self.assertTrue(version_increased('1.3.0', '1.3.1'))
        self.assertTrue(version_increased('1.3.9', '1.4.0'))
        self.assertFalse(version_increased('1.3.0', '1.3.0'))
        self.assertFalse(version_increased('1.3.0', '1.2.99'))
        self.assertFalse(version_increased('1.3.0', '1.3.1-extra'))
