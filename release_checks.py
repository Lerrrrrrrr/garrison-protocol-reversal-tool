"""Offline checks for the actual frozen executable. Never sends game input."""
import json
from pathlib import Path
import sys
import traceback

from app_paths import APP_NAME, APP_VERSION, data_dir, resource_path


def run(report_path=None):
    report = {'app': APP_NAME, 'version': APP_VERSION, 'frozen': bool(getattr(sys, 'frozen', False))}
    try:
        import cv2
        import numpy as np
        from PIL import Image, ImageTk
        import tkinter as tk
        from money_reader import MoneyReader
        from helper_ui import HelperUI
        report['opencv'] = cv2.__version__
        report['numpy'] = np.__version__
        root = tk.Tk()
        root.withdraw()
        photo = ImageTk.PhotoImage(Image.new('RGB', (12, 12), 'white'), master=root)
        root.update_idletasks()
        root.destroy()
        report['tkinter'] = 'OK'
        from free_marker import find_free, FREE_THRESHOLD
        free_image = Image.open(resource_path('resources/free_default.png')).convert('RGB')
        region = (0, 0, free_image.width, free_image.height)
        free_score, _ = find_free(free_image, region=region)
        empty_score, _ = find_free(Image.new('RGB', free_image.size, (20, 20, 20)), region=region)
        if free_score < .99 or empty_score >= FREE_THRESHOLD:
            raise RuntimeError(f'FREE self-test mismatch: {free_score}, {empty_score}')
        report['free_marker'] = {'present_score': free_score, 'absent_score': empty_score}
        from purchase_policy import PurchasePolicy
        from types import SimpleNamespace
        policy = PurchasePolicy()
        optional = SimpleNamespace(is_wuyou=False)
        wuyou = SimpleNamespace(is_wuyou=True)
        for amount, allowed in [(19, False), (20, False), (39, False), (40, True), (25, True)]:
            policy.observe(amount, .99)
            if policy.allows(optional) != allowed or not policy.allows(wuyou):
                raise RuntimeError(f'Funds protection self-test failed at {amount}')
        policy.observe(None)
        if policy.allows(optional) or not policy.allows(wuyou):
            raise RuntimeError('Unknown balance must only allow Wuyou')
        report['funds_guard'] = {'restrict_below': 20, 'resume_at': 40, 'verified': True}
        from operator_targets import TargetLibrary
        import tempfile
        with tempfile.TemporaryDirectory(prefix='garrison_exe_check_') as folder:
            target = Path(folder).resolve()
            assert target.is_relative_to(Path(tempfile.gettempdir()).resolve())
            library = TargetLibrary(target, preset_path=resource_path('resources/preset_templates'))
            if library.load_error or len(library.targets) != 10 or [t.name for t in library.enabled()] != ['乌有']:
                raise RuntimeError('Bundled preset initialization failed: '+library.load_error)
        report['preset_templates'] = {'operators': 10, 'default_enabled': ['乌有'], 'initialized': True}
        image = Image.open(resource_path('resources/ocr_sample.png')).convert('RGB')
        import requests
        original_request = requests.sessions.Session.request
        def no_network(*args, **kwargs):
            raise RuntimeError('Offline self-test attempted network access')
        requests.sessions.Session.request = no_network
        try:
            value, confidence = MoneyReader().read(image, (0, 0, image.width, image.height))
        finally:
            requests.sessions.Session.request = original_request
        if value != 74 or confidence < .9:
            raise RuntimeError(f'OCR sample mismatch: {value}, {confidence}')
        report['offline_ocr'] = {'value': value, 'confidence': confidence}
        report['network_disabled_during_ocr'] = True
        report['data_dir'] = str(data_dir())
        report['game_input_sent'] = False
        report['ok'] = True
    except Exception:
        report['ok'] = False
        report['error'] = traceback.format_exc()
    output = Path(report_path) if report_path else data_dir()/'selftest.json'
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    return 0 if report['ok'] else 1
