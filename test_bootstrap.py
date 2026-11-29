"""Administrator startup tests never open a Windows permission prompt."""
import subprocess
import unittest
from unittest.mock import Mock, patch

import bootstrap


class StartupTests(unittest.TestCase):
    def test_permission_check_reads_current_token(self):
        shell = Mock()
        with patch.object(bootstrap.ctypes, 'WinDLL', return_value=shell):
            shell.IsUserAnAdmin.return_value = 0
            self.assertFalse(bootstrap.is_administrator())
            shell.IsUserAnAdmin.return_value = 1
            self.assertTrue(bootstrap.is_administrator())

    def test_admin_launch_keeps_same_python_environment_and_workspace(self):
        shell = Mock()
        shell.ShellExecuteW.return_value = 42
        with patch.object(bootstrap.ctypes, 'WinDLL', return_value=shell):
            bootstrap.launch_elevated()
        shell.ShellExecuteW.assert_called_once_with(
            None, 'runas', bootstrap.sys.executable,
            subprocess.list2cmdline([str(bootstrap.BASE/'bootstrap.py'), '--admin-child']),
            str(bootstrap.BASE), 0)

    def test_rejected_windows_prompt_is_not_reported_as_success(self):
        shell = Mock()
        shell.ShellExecuteW.return_value = 5
        with patch.object(bootstrap.ctypes, 'WinDLL', return_value=shell):
            with self.assertRaisesRegex(RuntimeError, 'did not approve'):
                bootstrap.launch_elevated()


if __name__ == '__main__':
    unittest.main()
