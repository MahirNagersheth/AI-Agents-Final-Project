import os
import subprocess
import sys
import unittest


class AccountSelectionTests(unittest.TestCase):
    def test_independent_owner_selection(self):
        env = dict(os.environ, USER_PREFIX='MAHIR', SAIL_ACCOUNT='MAHIKA',
                   MODAL_ACCOUNT='MAHIR', FIREWORKS_ACCOUNT='MAHIR',
                   MAHIR_SAIL_API_KEY='fake-a', MAHIKA_SAIL_API_KEY='fake-b',
                   MAHIR_MODAL_TOKEN_ID='fake-modal')
        subprocess.run([sys.executable, '-c', '''from core import config as c
assert c.SAIL_API_KEY == 'fake-b'
assert c.MODAL_TOKEN_ID == 'fake-modal'
assert c.FIREWORKS_ACCOUNT == 'MAHIR'
assert c.PRIMARY_CONDITIONS == ['single', 'ensemble', 'coordinated']
'''], env=env, check=True)

    def test_invalid_account_rejected(self):
        result = subprocess.run([sys.executable, '-c', 'from core import config'],
                                env=dict(os.environ, SAIL_ACCOUNT='UNKNOWN'),
                                capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(b'SAIL_ACCOUNT must be', result.stderr)
