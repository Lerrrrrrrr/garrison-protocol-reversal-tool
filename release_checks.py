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
