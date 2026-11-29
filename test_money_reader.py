import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from PIL import Image

from money_reader import MoneyReader
import wuyou_helper as app


class MoneyReaderTests(unittest.TestCase):
    def setUp(self):
        self.image = Image.open(Path(__file__).parent/'resources/ocr_sample.png').convert('RGB')
        self.region = (0, 0, self.image.width, self.image.height)
        self.reader = MoneyReader()

    def test_complete_confident_digits_only(self):
        self.reader.engine = Mock(return_value=SimpleNamespace(txts=('1,234',), scores=(.99,)))
        self.assertEqual(self.reader.read(self.image, self.region), (1234, .99))
        self.reader.engine.return_value = SimpleNamespace(txts=('74x',), scores=(.99,))
        self.assertIsNone(self.reader.read(self.image, self.region)[0])

    def test_low_confidence_and_empty_crop_rejected(self):
        self.reader.engine = Mock(return_value=SimpleNamespace(txts=('74',), scores=(.5,)))
        self.assertIsNone(self.reader.read(self.image, self.region)[0])
        self.assertIsNone(self.reader.read(Image.new('RGB', (80, 40), 'black'), (0, 0, 80, 40))[0])

    def test_failed_read_keeps_last_confirmed_balance_and_baseline(self):
        h = app.Helper.__new__(app.Helper)
        h.say = Mock()
        h.balance_reader = Mock(read=Mock(side_effect=[(74, .99), (80, .99), (None, .3)]))
        h.money_region = self.region
        h.balance_start = None
        h.last_balance_read = 0
        h.balance_error = ''
        self.assertEqual(h.read_balance(self.image, force=True), 74)
        self.assertEqual(h.read_balance(self.image, force=True), 80)
        self.assertIsNone(h.read_balance(self.image, force=True))
        self.assertEqual(h.balance, 80)
        self.assertEqual(h.balance_start, 74)
        self.assertTrue(h.balance_error)

    @unittest.skipUnless(importlib.util.find_spec('rapidocr'), 'OCR dependency not installed in this interpreter')
    def test_real_game_money_crops(self):
        reader = MoneyReader()
        for path in sorted((Path(__file__).parent/'tests/fixtures/money').glob('*.png')):
            image = Image.open(path).convert('RGB')
            with self.subTest(amount=path.stem):
                value, confidence = reader.read(image, (0, 0, image.width, image.height))
                self.assertEqual(value, int(path.stem))
                self.assertGreater(confidence, .9)


if __name__ == '__main__':
    unittest.main()
