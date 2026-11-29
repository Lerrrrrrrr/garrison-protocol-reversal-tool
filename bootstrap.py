"""Visible startup diagnostics. Does not send any game input."""
import importlib
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import runpy
import subprocess
import sys
import traceback
from datetime import datetime
from app_paths import data_dir

BASE = data_dir()


def is_administrator():
    shell = ctypes.WinDLL('shell32', use_last_error=True)
    shell.IsUserAnAdmin.restype = wintypes.BOOL
    return bool(shell.IsUserAnAdmin())


def launch_elevated():
    """Use the same Python environment; Windows asks the user through UAC."""
    shell = ctypes.WinDLL('shell32', use_last_error=True)
    shell.ShellExecuteW.argtypes = [wintypes.HWND, wintypes.LPCWSTR, wintypes.LPCWSTR,
                                    wintypes.LPCWSTR, wintypes.LPCWSTR, ctypes.c_int]
    shell.ShellExecuteW.restype = ctypes.c_void_p
    arguments = subprocess.list2cmdline(['--admin-child'] if getattr(sys, 'frozen', False)
                                       else [str(BASE / 'bootstrap.py'), '--admin-child'])
    old_reset = os.environ.get('PYINSTALLER_RESET_ENVIRONMENT')
    if getattr(sys, 'frozen', False):
        os.environ['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    try:
        result = shell.ShellExecuteW(None, 'runas', sys.executable, arguments, str(BASE), 0)
    finally:
        if old_reset is None:
            os.environ.pop('PYINSTALLER_RESET_ENVIRONMENT', None)
        else:
            os.environ['PYINSTALLER_RESET_ENVIRONMENT'] = old_reset
    if not result or result <= 32:
        raise RuntimeError('Windows did not approve administrator startup. '
                           'Run start.cmd again and approve the Windows permission prompt. '
                           f'(ShellExecute result: {result}, error: {ctypes.get_last_error()})')


def main():
    log = open(BASE / 'startup.log', 'a', encoding='utf-8', buffering=1)

    class Tee:
        def __init__(self, stream):
            self.stream = stream

        def write(self, text):
            log.write(text)
            if self.stream:
                self.stream.write(text)
                self.stream.flush()

        def flush(self):
            log.flush()
            if self.stream:
                self.stream.flush()

    sys.stdout = Tee(sys.stdout)
    sys.stderr = Tee(sys.stderr)
    print('\n=== Startup:', datetime.now().isoformat(timespec='seconds'), '===')
    print('Python:', sys.version)
    print('Executable:', sys.executable)
    print('Working folder:', BASE)
    try:
        import tkinter
        print('Tkinter import: OK')
        administrator = is_administrator()
        print('Administrator:', 'YES' if administrator else 'NO')
        required = {'PIL': 'pillow', 'numpy': 'numpy', 'cv2': 'opencv-python',
                    'rapidocr': 'rapidocr==3.9.2', 'onnxruntime': 'onnxruntime'}
        missing = []
        for module, package in required.items():
            try:
                importlib.import_module(module)
                print('Dependency:', module, 'OK')
            except ImportError:
                missing.append(package)
                print('Dependency:', module, 'MISSING')
        if '--check-only' in sys.argv:
            print('Diagnostic only. No packages installed; no GUI opened.')
            return 2 if missing else 0
        if not administrator:
            if '--admin-child' in sys.argv:
                raise RuntimeError('Elevated child is still not administrator; stopping to avoid restart loop.')
            print('Arknights PC requires administrator input privileges.')
            print('Requesting Windows administrator permission. Approve the Windows prompt to continue.')
            launch_elevated()
            print('Administrator helper launched. This non-administrator process will exit.')
            return 0
        if missing:
            print('Installing:', ', '.join(missing))
            print('Download progress follows. Network delays will appear here.')
            command = [sys.executable, '-u', '-m', 'pip', 'install', '--disable-pip-version-check', '--timeout', '20', '--retries', '1', *missing]
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                       text=True, encoding='utf-8', errors='replace',
                                       env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
            for line in process.stdout:
                print(line, end='')
            if process.wait() != 0:
                raise RuntimeError('Dependency installation failed. See pip output above.')
            importlib.invalidate_caches()
        print('Opening helper window. Keep the game idle until you press F8.')
        runpy.run_path(str(BASE / 'wuyou_helper.py'), run_name='__main__')
        print('Helper closed.')
        return 0
    except Exception:
        traceback.print_exc()
        print('Startup failed. Send startup.log or a screenshot of this window.')
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
