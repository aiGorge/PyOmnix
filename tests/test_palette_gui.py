"""Run with QT_QPA_PLATFORM=offscreen for headless GUI checks."""

import re
import hashlib
import json
import unittest

from PyQt6.QtCore import QPoint, Qt
from PyQt6.QtTest import QTest
from PyQt6.QtWidgets import QApplication, QPushButton

from pyomnix.data_process.data_manipulator import DataManipulator
from pyomnix.data_process.palette_gui import GradientStrip, PaletteWindow
from pyomnix.data_process.genshin_palette_data import GENSHIN_CHARACTERS
from pyomnix.data_process.genshin_extracted_data import (
    EXTRACTED_GENSHIN_CHARACTERS, GENSHIN_ROSTER, RAW_EXTRACTED_GENSHIN_COLORS,
)
from pyomnix.data_process.palette_presets import GRADIENT_PRESETS, PRESETS


class TestPaletteGui(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.rgb_mat, cls.color_dict = DataManipulator.sel_pan_color(data_extract=True)

    def setUp(self):
        self.window = PaletteWindow(self.rgb_mat, self.color_dict)
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()

    def test_all_preset_counts_have_distinct_valid_colors(self):
        for preset in PRESETS:
            for count in range(2, 6):
                colors = preset.colors_for(count)
                self.assertEqual(len(colors), count)
                self.assertEqual(len(set(colors)), count)
                self.assertTrue(all(re.fullmatch(r"#[0-9A-F]{6}", c) for c in colors))
            with self.assertRaises(ValueError):
                preset.colors_for(6)

    def test_every_original_cell_preserves_color_name_and_conversion(self):
        table = self.window.color_widget
        self.assertEqual(table.columnCount(), 48)
        self.assertEqual(table.rowCount(), len(self.rgb_mat))
        for row, colors in enumerate(self.rgb_mat):
            for col, rgb in enumerate(colors):
                table.handle_cell_click(row, col)
                expected = tuple(int(c * 255) for c in rgb)
                hex_color = "#{:02X}{:02X}{:02X}".format(*expected)
                index = row * 48 + col
                names = self.color_dict['names']
                name = names[index] if index < len(names) else 'Unknown'
                self.assertEqual(self.window.name_label.text(), f"Name: {name}")
                self.assertEqual(self.window.rgb_label.text(), f"RGB: {expected}")
                self.assertEqual(self.window.current_hex, hex_color)
                self.assertEqual(table.item(row, col).background().color().getRgb()[:3], expected)

    def test_original_cell_mouse_click_and_single_copy(self):
        table = self.window.color_widget
        rect = table.visualItemRect(table.item(0, 0))
        QTest.mouseClick(table.viewport(), Qt.MouseButton.LeftButton, pos=rect.center())
        QTest.mouseClick(self.window.copy_color_button, Qt.MouseButton.LeftButton)
        self.assertEqual(self.app.clipboard().text(), self.window.current_hex)

    def test_filters_counts_preview_and_group_copy(self):
        for category, expected in (("期刊风格", 7), ("原神角色", 115), ("Paul Tol", 4), ("经典分类", 9), ("全部风格", 135)):
            self.window.category.setCurrentText(category)
            for count in range(2, 6):
                QTest.mouseClick(self.window.count_group.button(count), Qt.MouseButton.LeftButton)
                self.assertEqual(len(self.window.cards), expected)
                preset, card = self.window.cards[-1]
                buttons = card.findChildren(QPushButton)
                self.assertEqual(len(buttons), count + 1)
                # Click the scheme, then an actual recommended swatch.
                buttons[0].click()
                colors = preset.colors_for(count)
                self.assertEqual(self.window.preview.colors, colors)
                buttons[-1].click()
                self.assertEqual(self.window.current_hex, colors[-1])
                QTest.mouseClick(self.window.copy_palette_button, Qt.MouseButton.LeftButton)
                self.assertEqual(self.app.clipboard().text(), ", ".join(colors))

    def test_count_change_preserves_scheme_and_last_inspected_color(self):
        preset = PRESETS[5]
        self.window.select_color(preset, preset.colors_for(3)[1])
        old_hex = self.window.current_hex
        self.window.set_count(5)
        self.assertEqual(self.window.selected_preset, preset)
        self.assertEqual(self.window.current_hex, old_hex)
        self.assertEqual(self.window.preview.colors, preset.colors_for(5))
        with self.assertRaises(ValueError):
            self.window.set_count(1)

    def test_gradient_samples_and_complete_ramp(self):
        viridis = GRADIENT_PRESETS[0]
        self.assertEqual(viridis.colors_for(3), ("#440154", "#21918C", "#FDE725"))
        for preset in GRADIENT_PRESETS:
            ramp = preset.ramp_colors()
            self.assertEqual(len(ramp), 256)
            self.assertEqual(ramp[0], preset.color_at(0))
            self.assertEqual(ramp[-1], preset.color_at(1))
            for count in range(2, 6):
                colors = preset.colors_for(count)
                self.assertEqual(len(set(colors)), count)
                self.assertTrue(all(re.fullmatch(r"#[0-9A-F]{6}", c) for c in colors))
                if preset.category == "循环渐变":
                    self.assertEqual(colors[-1], preset.color_at((count - 1) / count))
                    self.assertNotEqual(colors[-1], preset.color_at(1))
                else:
                    self.assertEqual(colors[-1], preset.color_at(1))
            with self.assertRaises(ValueError):
                preset.colors_for(1)
            for invalid in (-0.1, 1.1, float('nan')):
                with self.assertRaises(ValueError):
                    preset.color_at(invalid)

    def test_gradient_filters_sampling_preview_and_copy(self):
        self.window.mode.setCurrentText("渐变配色")
        for category, expected in (("全部渐变", 30), ("顺序渐变", 19), ("发散渐变", 9), ("循环渐变", 2)):
            self.window.category.setCurrentText(category)
            for count in range(2, 6):
                self.window.count_group.button(count).click()
                self.assertEqual(len(self.window.cards), expected)
                for preset, card in self.window.cards:
                    buttons = card.findChildren(QPushButton)
                    buttons[0].click()
                    self.assertEqual(self.window.preview.colors, preset.colors_for(count))
                    self.assertEqual(self.window.gradient_preview.preset, preset)
                    buttons[-1].click()
                    self.assertEqual(self.window.current_hex, preset.colors_for(count)[-1])
                    self.window.copy_palette_button.click()
                    self.assertEqual(self.app.clipboard().text(), ", ".join(preset.colors_for(count)))
                    self.window.copy_cmap_button.click()
                    self.assertEqual(self.app.clipboard().text(), preset.cmap_name)

    def test_gradient_strip_mouse_sampling_and_display(self):
        self.window.mode.setCurrentText("渐变配色")
        self.app.processEvents()
        preset, card = self.window.cards[0]
        strip = card.findChild(GradientStrip)
        for x in (0, strip.width() // 2, strip.width() - 1):
            QTest.mouseClick(strip, Qt.MouseButton.LeftButton, pos=QPoint(x, 10))
            self.assertEqual(self.window.current_hex, preset.color_at(x / (strip.width() - 1)))
        rendered = strip.grab().toImage()
        self.assertEqual(rendered.pixelColor(0, 10).name().upper(), preset.color_at(0))
        self.assertEqual(rendered.pixelColor(rendered.width() - 1, 10).name().upper(), preset.color_at(1))
        preview = self.window.gradient_preview
        QTest.mouseClick(preview, Qt.MouseButton.LeftButton, pos=QPoint(preview.width() - 1, 10))
        self.window.copy_color_button.click()
        self.assertEqual(self.app.clipboard().text(), preset.color_at(1))

    def test_return_to_discrete_preserves_existing_controls(self):
        self.window.mode.setCurrentText("渐变配色")
        self.window.category.setCurrentText("循环渐变")
        self.window.set_count(5)
        self.window.mode.setCurrentText("离散配色")
        self.assertEqual(len(self.window.cards), 135)
        self.assertTrue(self.window.copy_cmap_button.isHidden())
        self.assertTrue(self.window.gradient_preview.isHidden())
        self.assertEqual(self.window.count_label.text(), "颜色数量")
        self.assertEqual(self.window.selected_preset, PRESETS[0])
        self.assertEqual(self.window.preview.colors, PRESETS[0].colors_for(5))

    def test_classic_palette_values_match_matplotlib_sources(self):
        from matplotlib import colormaps
        from matplotlib.colors import to_hex

        sources = {
            "Tableau 10": "tab10", "Set1": "Set1", "Set2": "Set2",
            "Set3": "Set3", "Dark2": "Dark2", "Paired": "Paired",
            "Accent": "Accent", "Pastel1": "Pastel1", "Pastel2": "Pastel2",
        }
        for preset in PRESETS:
            if preset.category == "经典分类":
                source = colormaps[sources[preset.name.split(" · ")[0]]]
                expected = tuple(to_hex(c).upper() for c in source.colors)
                self.assertEqual(preset.colors, expected[:len(preset.colors)])

    def test_all_presets_reachable_and_uniquely_named(self):
        for mode, library in (("离散配色", PRESETS), ("渐变配色", GRADIENT_PRESETS)):
            self.assertEqual(len({p.name for p in library}), len(library))
            self.assertTrue(all(p.source.startswith("https://") and p.note for p in library))
            self.window.mode.setCurrentText(mode)
            categories = {self.window.category.itemText(i) for i in range(self.window.category.count())}
            self.assertTrue({p.category for p in library}.issubset(categories))
            self.assertEqual([p for p, card in self.window.cards], list(library))

    def test_expanded_genshin_characters_are_unique_and_use_source_colors(self):
        self.assertEqual(len(GENSHIN_CHARACTERS), 44)
        self.assertEqual(len({row[0] for row in GENSHIN_CHARACTERS}), 44)
        characters = [p for p in PRESETS if p.category == "原神角色"]
        self.assertEqual(len({p.name.split(" · ")[0] for p in characters}), 115)
        self.assertEqual([p.name for p in characters[:6]], [
            "胡桃 · 绯梅", "钟离 · 琥珀岩金", "温迪 · 风薄荷",
            "神里绫华 · 霜蓝", "甘雨 · 冰蓝", "雷电将军 · 雷紫",
        ])
        self.window.category.setCurrentText("原神角色")
        for count in range(2, 6):
            self.window.set_count(count)
            for preset, card in self.window.cards[6:]:
                buttons = card.findChildren(QPushButton)
                buttons[0].click()
                self.assertEqual(self.window.preview.colors, preset.colors_for(count))
                for button, color in zip(buttons[1:], preset.colors_for(count), strict=True):
                    self.assertIn(color, preset.colors)
                    button.click()
                    self.assertEqual(self.window.current_hex, color)
                self.window.copy_palette_button.click()
                self.assertEqual(self.app.clipboard().text(), ", ".join(preset.colors_for(count)))

    def test_roster_coverage_includes_every_non_natlan_entry(self):
        self.assertEqual(len(GENSHIN_ROSTER), 126)
        excluded = {name for _, name, association in GENSHIN_ROSTER if association == "ASSOC_NATLAN"}
        expected = {name for _, name, association in GENSHIN_ROSTER if association != "ASSOC_NATLAN"}
        actual = {p.name.split(" · ")[0] for p in PRESETS if p.category == "原神角色"}
        self.assertEqual(len(excluded), 11)
        self.assertEqual(actual, expected)
        self.assertFalse(actual & excluded)
        self.assertEqual(len(EXTRACTED_GENSHIN_CHARACTERS), 65)
        for slug, name, colors, selections, url, checksum in EXTRACTED_GENSHIN_CHARACTERS:
            self.assertTrue(url.startswith(("https://enka.network/ui/", "https://upload-os-bbs.mihoyo.com/")))
            self.assertRegex(checksum, r"^[0-9a-f]{64}$")
            self.assertEqual(len(set(colors)), 6)
            self.assertEqual(len(selections), 4)

    def test_all_preexisting_presets_remain_unchanged(self):
        baseline = [(p.name, p.category, p.colors, p.selections, p.source, p.note) for p in PRESETS[:70]]
        encoded = json.dumps(baseline, ensure_ascii=False, separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(encoded).hexdigest(),
                         "3d4c24e06f25cdbe3dc5c3ba6587dc9d0c0e81a6f0d1e665bb226f42988eaf91")

    def test_illustration_adjustments_respect_original_channel_values(self):
        # Pin the independently verified source-pixel baseline, so changing both
        # raw and adjusted values cannot accidentally evade the five-percent cap.
        encoded = json.dumps(RAW_EXTRACTED_GENSHIN_COLORS, ensure_ascii=False,
                             separators=(",", ":")).encode()
        self.assertEqual(hashlib.sha256(encoded).hexdigest(),
                         "7f87438afd398291d0efa6a76ceac8ea61d4d67efcb3d22cd633d272cc419d68")
        self.assertEqual(set(RAW_EXTRACTED_GENSHIN_COLORS),
                         {row[0] for row in EXTRACTED_GENSHIN_CHARACTERS})

        def channels(color):
            return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

        def luminance(values):
            srgb = [v / 255 for v in values]
            linear = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
                      for v in srgb]
            return sum(v * weight for v, weight in zip(linear, (.2126, .7152, .0722)))

        for slug, name, colors, selections, url, _ in EXTRACTED_GENSHIN_CHARACTERS:
            with self.subTest(character=name):
                self.assertTrue(url.startswith("https://enka.network/ui/UI_Gacha_AvatarImg_"))
                raw_colors = RAW_EXTRACTED_GENSHIN_COLORS[slug]
                self.assertEqual(len(raw_colors), 6)
                for raw, adjusted in zip(raw_colors, colors, strict=True):
                    self.assertRegex(raw, r"^#[0-9A-F]{6}$")
                    self.assertRegex(adjusted, r"^#[0-9A-F]{6}$")
                    for before, after in zip(channels(raw), channels(adjusted), strict=True):
                        # Exact integer inequality includes the zero-channel case.
                        self.assertLessEqual(20 * abs(after - before), before)
                    self.assertLessEqual(luminance(channels(adjusted)),
                                         luminance(channels(raw)) + 1e-12)
                for count, selection in enumerate(selections, start=2):
                    self.assertIn(0, selection)
                    self.assertEqual(len(set(selection)), count)
                    self.assertTrue(all(0 <= i < 6 for i in selection))
                preset = next(p for p in PRESETS if p.name == f"{name} · 祈愿立绘取色")
                self.assertEqual(preset.colors, colors)
                self.assertEqual(preset.source, url)
                self.assertIn("含特效", preset.note)
                self.assertIn("≤5%", preset.note)


if __name__ == "__main__":
    unittest.main()
