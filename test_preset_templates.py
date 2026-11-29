"""Shared templates initialize empty profiles without touching existing user data."""
import hashlib
from pathlib import Path
import tempfile
import unittest

import cv2
import numpy as np
from PIL import Image

from operator_targets import TargetLibrary
from free_marker import find_free
import wuyou_helper as app

PRESETS = Path(__file__).parent/'resources/preset_templates'


class PresetTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix='garrison_presets_')
        self.base = Path(self.temporary.name).resolve()
        assert self.base.is_relative_to(Path(tempfile.gettempdir()).resolve())
        self.addCleanup(self.temporary.cleanup)
        self.pattern = np.random.default_rng(9).integers(0, 255, (24, 52), dtype=np.uint8)

    def test_bundled_names_and_default_selection(self):
        library = TargetLibrary(PRESETS)
        self.assertFalse(library.load_error)
        self.assertEqual([t.name for t in library.targets],
            ['乌有', '仇白', '拜松', '黍', '摆渡人', '锡人', '宴', '雪猎', '灰喉', '拉普兰德'])
        self.assertTrue(all(t.template is not None for t in library.targets))
        self.assertEqual([t.name for t in library.enabled()], ['乌有'])

    def test_empty_profile_gets_working_templates_and_saved_manifest(self):
        library = TargetLibrary(self.base, preset_path=PRESETS)
        self.assertEqual(len(library.targets), 10)
        self.assertTrue((self.base/'operator_targets.json').exists())
        self.assertTrue(all((self.base/t.filename).exists() for t in library.targets))
        reloaded = TargetLibrary(self.base)
        self.assertEqual([t.name for t in reloaded.enabled()], ['乌有'])
        self.assertTrue(reloaded.enabled()[0].is_wuyou)

    def test_existing_manifest_flags_and_images_are_unchanged(self):
        library = TargetLibrary(self.base)
        target = library.add('用户自己的目标', self.pattern)
        target.enabled = False
        library.save()
        manifest = (self.base/'operator_targets.json').read_bytes()
        digest = hashlib.sha256((self.base/target.filename).read_bytes()).hexdigest()
        loaded = TargetLibrary(self.base, preset_path=PRESETS)
        self.assertEqual([t.name for t in loaded.targets], ['用户自己的目标'])
        self.assertFalse(loaded.targets[0].enabled)
        self.assertEqual((self.base/'operator_targets.json').read_bytes(), manifest)
        self.assertEqual(hashlib.sha256((self.base/target.filename).read_bytes()).hexdigest(), digest)

    def test_legacy_wuyou_takes_precedence_over_presets(self):
        image = self.base/'wuyou.png'
        cv2.imencode('.png', self.pattern)[1].tofile(image)
        prior = image.read_bytes()
        loaded = TargetLibrary(self.base, preset_path=PRESETS)
        self.assertEqual([t.key for t in loaded.targets], ['legacy_wuyou'])
        self.assertEqual(image.read_bytes(), prior)

    def test_no_implicit_import_when_presets_are_not_requested(self):
        loaded = TargetLibrary(self.base)
        self.assertFalse(loaded.targets)
        self.assertFalse((self.base/'operator_targets.json').exists())

    def test_incomplete_preset_does_not_create_a_profile(self):
        source = self.base/'incomplete'
        source.mkdir()
        (source/'operator_targets.json').write_text('{broken', encoding='utf-8')
        loaded = TargetLibrary(self.base, preset_path=source)
        self.assertTrue(loaded.load_error)
        self.assertFalse(loaded.targets)
        self.assertFalse((self.base/'operator_targets.json').exists())

    def test_shared_free_and_coin_markers_detect_saved_game_crops(self):
        base = Path(__file__).parent
        free = cv2.imdecode(np.fromfile(PRESETS/'free.png', dtype=np.uint8), 0)
        image = Image.open(base/'tests/fixtures/free_with_button.png').convert('RGB')
        self.assertGreater(find_free(image, free, (0, 0, 200, 55))[0], .99)
        coin = cv2.imdecode(np.fromfile(PRESETS/'coin.png', dtype=np.uint8), 0)
        row = Image.open(base/'tests/fixtures/coins_flicker.png').convert('RGB')
        for x1, x2 in [(37, 110), (143, 217), (246, 324), (355, 436)]:
            tile = row.crop((x1, 34, x2, 111))
            self.assertGreaterEqual(app.find_coin(tile, coin, (0, 0, tile.width, tile.height))[0], app.COIN_THRESHOLD)


if __name__ == '__main__':
    unittest.main()
