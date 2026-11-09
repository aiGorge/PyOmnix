"""Qt colour browser and offline palette recommendations.

Imported lazily by DataManipulator.gui_pan_color so Qt remains optional.
"""

import math

from PyQt6.QtCore import QPointF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QAbstractItemView, QApplication, QButtonGroup, QComboBox, QFrame,
    QHBoxLayout, QHeaderView, QLabel, QPushButton, QScrollArea, QSplitter,
    QSizePolicy, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
)

from .palette_presets import GRADIENT_PRESETS, PRESETS, GradientPreset


class ColorPaletteWidget(QTableWidget):
    colorSelected = pyqtSignal(str, tuple, str)

    def __init__(self, rgb_mat, color_dict):
        super().__init__(len(rgb_mat), 48)
        self.rgb_mat = rgb_mat
        self.color_dict = color_dict
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setShowGrid(False)
        for header in (self.horizontalHeader(), self.verticalHeader()):
            header.hide()
            header.setMinimumSectionSize(14)
            header.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for row, colors in enumerate(rgb_mat):
            for col, rgb in enumerate(colors):
                rgb_int = tuple(int(c * 255) for c in rgb)
                item = QTableWidgetItem()
                item.setBackground(QColor(*rgb_int))
                index = row * 48 + col
                name = color_dict["names"][index] if index < len(color_dict["names"]) else "Unknown"
                item.setToolTip(f"{name}\n#{rgb_int[0]:02X}{rgb_int[1]:02X}{rgb_int[2]:02X}")
                self.setItem(row, col, item)
        self.cellClicked.connect(self.handle_cell_click)

    def handle_cell_click(self, row, col):
        index = row * 48 + col
        names = self.color_dict["names"]
        name = names[index] if index < len(names) else "Unknown"
        rgb = tuple(int(c * 255) for c in self.rgb_mat[row][col])
        self.colorSelected.emit(name, rgb, "#{:02X}{:02X}{:02X}".format(*rgb))


class GradientStrip(QWidget):
    """Display the full map; clicking samples its original normalized position."""

    positionSelected = pyqtSignal(float)

    def __init__(self, preset, parent=None):
        super().__init__(parent)
        self.setFixedHeight(22)
        self.setMinimumWidth(1)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.set_preset(preset)

    def set_preset(self, preset):
        self.preset = preset
        self.ramp = QImage(256, 1, QImage.Format.Format_RGB32)
        for index, color in enumerate(preset.ramp_colors()):
            self.ramp.setPixelColor(index, 0, QColor(color))
        self.setAccessibleName(f"{preset.name} 连续渐变，左端 0，右端 1")
        self.setToolTip("完整渐变 0 → 1 · 点击任意位置取色")
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawImage(self.rect(), self.ramp)
        painter.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            position = min(1.0, max(0.0, event.position().x() / max(1, self.width() - 1)))
            self.positionSelected.emit(position)
        super().mousePressEvent(event)


class LinePreview(QWidget):
    """Small white-background preview without changing Matplotlib state."""

    def __init__(self):
        super().__init__()
        self.colors = ()
        self.setMinimumHeight(132)
        self.setMaximumHeight(165)
        self.setAccessibleName("白底多曲线配色预览，示意数据")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#FFFFFF"))
        left, top, width, height = 32, 12, self.width() - 48, self.height() - 35
        painter.setPen(QPen(QColor("#E8EDF3"), 1))
        for i in range(5):
            y = top + height * i / 4
            painter.drawLine(QPointF(left, y), QPointF(left + width, y))
        painter.setPen(QPen(QColor("#A5B0BF"), 1))
        painter.drawLine(QPointF(left, top), QPointF(left, top + height))
        painter.drawLine(QPointF(left, top + height), QPointF(left + width, top + height))
        for i, color in enumerate(self.colors):
            path = QPainterPath()
            for step in range(121):
                x = step / 120
                y = 0.5 + 0.27 * math.sin(x * 5.7 + i * 0.65) + (i - 2) * 0.055
                point = QPointF(left + width * x, top + height * (1 - y))
                if step == 0:
                    path.moveTo(point)
                else:
                    path.lineTo(point)
            painter.setPen(QPen(QColor(color), 2.5))
            painter.drawPath(path)
        painter.end()


class PaletteWindow(QWidget):
    def __init__(self, rgb_mat, color_dict):
        super().__init__()
        self.setWindowTitle("Color Palette Selector · PyOmnix")
        self.resize(1320, 940)
        self.setMinimumSize(980, 720)
        self.count = 3
        self.selected_preset = PRESETS[0]
        self.current_hex = None
        self.cards = []
        self.setObjectName("paletteWindow")
        self.setStyleSheet("""
            QWidget { color: #253247; font-family: 'Microsoft YaHei UI'; font-size: 12px; }
            QWidget#paletteWindow { background: #F3F6FA; }
            QLabel#title { font-size: 25px; font-weight: 700; color: #17263D; }
            QLabel#subtitle, QLabel#muted { color: #6C7B90; }
            QLabel#section { font-size: 16px; font-weight: 700; }
            QFrame#panel, QFrame#footer { background: white; border-radius: 12px; }
            QFrame#card { background: #FAFBFD; border: 1px solid #E0E6EF; border-radius: 8px; }
            QFrame#card[selected="true"] { background: #EFF5FF; border: 1px solid #5685CD; }
            QPushButton { background: #FFFFFF; border: 1px solid #D7DFEA;
                          border-radius: 6px; padding: 6px 12px; }
            QPushButton:hover { background: #EAF1FC; border-color: #7698CA; }
            QPushButton:checked { background: #264F83; color: white; border-color: #264F83; }
            QPushButton:disabled { color: #9BA6B5; }
            QPushButton#primary { background: #264F83; color: white; border: none; }
            QComboBox { background: white; border: 1px solid #D7DFEA;
                        border-radius: 6px; padding: 6px 10px; min-width: 100px; }
            QTableWidget { background: white; border: none; selection-background-color: transparent; }
            QTableWidget::item:selected { border: 2px solid #15253B; }
            QScrollArea { border: none; background: transparent; }
            QSplitter::handle { background: #E3E9F2; }
            QScrollBar:vertical { width: 9px; background: #F0F3F8; }
            QScrollBar::handle:vertical { background: #C3CEDD; min-height: 30px; border-radius: 4px; }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(16)
        title = QLabel("PyOmnix  /  配色工作台")
        title.setObjectName("title")
        root.addWidget(title)
        subtitle = QLabel("浏览全色板，或为下一张图挑选一组颜色。")
        subtitle.setObjectName("subtitle")
        root.addWidget(subtitle)
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setChildrenCollapsible(False)
        root.addWidget(splitter, 1)

        left = QFrame()
        left.setObjectName("panel")
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(16, 16, 16, 16)
        heading = QLabel("全部颜色")
        heading.setObjectName("section")
        left_layout.addWidget(heading)
        hint = QLabel(f"{len(color_dict['names']):,} 色  ·  点击查看名称与色号  ·  保留原色板顺序")
        hint.setObjectName("muted")
        left_layout.addWidget(hint)
        self.color_widget = ColorPaletteWidget(rgb_mat, color_dict)
        self.color_widget.colorSelected.connect(self.update_info)
        left_layout.addWidget(self.color_widget, 1)
        splitter.addWidget(left)

        right = QFrame()
        right.setObjectName("panel")
        right.setMinimumWidth(380)
        layout = QVBoxLayout(right)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)
        heading = QLabel("配色推荐")
        heading.setObjectName("section")
        layout.addWidget(heading)
        self.mode = QComboBox()
        self.mode.addItems(["离散配色", "渐变配色"])
        self.mode.currentTextChanged.connect(self.set_mode)
        layout.addWidget(self.mode)
        controls = QHBoxLayout()
        self.count_label = QLabel("颜色数量")
        controls.addWidget(self.count_label)
        self.count_group = QButtonGroup(self)
        for count in range(2, 6):
            button = QPushButton(str(count))
            button.setCheckable(True)
            button.setChecked(count == self.count)
            self.count_group.addButton(button, count)
            controls.addWidget(button)
        self.count_group.idClicked.connect(self.set_count)
        layout.addLayout(controls)
        filters = QHBoxLayout()
        self.category = QComboBox()
        self.category.addItems(["全部风格", "期刊风格", "原神角色", "Paul Tol", "经典分类"])
        self.category.currentTextChanged.connect(self.refresh_cards)
        filters.addWidget(self.category)
        self.results_label = QLabel()
        self.results_label.setObjectName("muted")
        filters.addWidget(self.results_label)
        filters.addStretch()
        layout.addLayout(filters)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        layout.addWidget(self.scroll, 1)
        self.preview_title = QLabel()
        self.preview_title.setWordWrap(True)
        layout.addWidget(self.preview_title)
        self.gradient_preview = GradientStrip(GRADIENT_PRESETS[0])
        self.gradient_preview.positionSelected.connect(self.select_gradient_position)
        self.gradient_preview.hide()
        layout.addWidget(self.gradient_preview)
        self.preview = LinePreview()
        layout.addWidget(self.preview)
        copy_row = QHBoxLayout()
        self.copy_palette_button = QPushButton("复制整组 HEX")
        self.copy_palette_button.setObjectName("primary")
        self.copy_palette_button.clicked.connect(self.copy_palette)
        copy_row.addWidget(self.copy_palette_button)
        self.copy_cmap_button = QPushButton("复制色图名")
        self.copy_cmap_button.clicked.connect(self.copy_cmap)
        self.copy_cmap_button.hide()
        copy_row.addWidget(self.copy_cmap_button)
        self.source_label = QLabel()
        self.source_label.setOpenExternalLinks(True)
        copy_row.addWidget(self.source_label)
        copy_row.addStretch()
        layout.addLayout(copy_row)
        self.note = QLabel("期刊风格非官方规范；角色方案为精选子集。\n预览为示意曲线，未声明色盲安全。")
        self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        layout.addWidget(self.note)
        splitter.addWidget(right)
        splitter.setSizes([770, 470])

        footer = QFrame()
        footer.setObjectName("footer")
        footer_layout = QHBoxLayout(footer)
        footer_layout.setContentsMargins(16, 12, 16, 12)
        self.swatch = QLabel()
        self.swatch.setFixedSize(44, 44)
        self.swatch.setStyleSheet("background: #EEF1F6; border-radius: 8px;")
        footer_layout.addWidget(self.swatch)
        self.name_label = QLabel("Name: N/A")
        self.name_label.setWordWrap(True)
        self.rgb_label = QLabel("RGB: N/A")
        self.hex_label = QLabel("Hex: N/A")
        for label in (self.name_label, self.rgb_label, self.hex_label):
            label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
            footer_layout.addWidget(label, 1)
        self.copy_color_button = QPushButton("复制 HEX")
        self.copy_color_button.setEnabled(False)
        self.copy_color_button.clicked.connect(self.copy_color)
        footer_layout.addWidget(self.copy_color_button)
        root.addWidget(footer)
        self.status = QLabel("点击方案名称预览；点击任意色块查看颜色。")
        self.status.setObjectName("muted")
        root.addWidget(self.status)
        self.refresh_cards()

    def set_mode(self):
        gradient = self.mode.currentText() == "渐变配色"
        self.category.blockSignals(True)
        self.category.clear()
        self.category.addItems(
            ["全部渐变", "顺序渐变", "发散渐变", "循环渐变"] if gradient
            else ["全部风格", "期刊风格", "原神角色", "Paul Tol", "经典分类"]
        )
        self.category.blockSignals(False)
        self.count_label.setText("采样数量" if gradient else "颜色数量")
        self.copy_palette_button.setText("复制采样 HEX" if gradient else "复制整组 HEX")
        self.copy_cmap_button.setVisible(gradient)
        self.gradient_preview.setVisible(gradient)
        self.preview.setMinimumHeight(90 if gradient else 132)
        self.preview.setMaximumHeight(130 if gradient else 165)
        self.note.setText(
            "色带为完整渐变；色块为等距采样。\n浅色在白底曲线上可能不清晰，可点击色带取色。" if gradient
            else "期刊风格非官方规范；角色方案为精选子集。\n预览为示意曲线，未声明色盲安全。"
        )
        self.refresh_cards()

    def set_count(self, count):
        if count not in (2, 3, 4, 5):
            raise ValueError("Colour count must be between 2 and 5")
        self.count = count
        self.count_group.button(count).setChecked(True)
        self.refresh_cards()

    def refresh_cards(self):
        category = self.category.currentText()
        library = GRADIENT_PRESETS if self.mode.currentText() == "渐变配色" else PRESETS
        presets = [p for p in library if category in ("全部风格", "全部渐变") or p.category == category]
        if self.selected_preset not in presets:
            self.selected_preset = presets[0]
        contents = QWidget()
        cards_layout = QVBoxLayout(contents)
        cards_layout.setContentsMargins(0, 0, 6, 0)
        cards_layout.setSpacing(8)
        self.cards = []
        for preset in presets:
            card = QFrame()
            card.setObjectName("card")
            inner = QVBoxLayout(card)
            inner.setContentsMargins(10, 8, 10, 10)
            select = QPushButton(preset.name)
            select.setStyleSheet("text-align: left; border: none; background: transparent; font-weight: 600; padding: 2px;")
            select.clicked.connect(lambda checked=False, p=preset: self.select_preset(p))
            inner.addWidget(select)
            if isinstance(preset, GradientPreset):
                strip = GradientStrip(preset)
                strip.positionSelected.connect(
                    lambda position, p=preset: self.select_color(p, p.color_at(position))
                )
                inner.addWidget(strip)
            colors = QHBoxLayout()
            colors.setSpacing(5)
            for hex_color in preset.colors_for(self.count):
                button = QPushButton()
                button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
                button.setMinimumWidth(0)
                button.setMinimumHeight(29)
                button.setToolTip(hex_color + " · 点击查看")
                button.setAccessibleName(f"{preset.name} {hex_color}")
                button.setStyleSheet(f"background: {hex_color}; border: 1px solid rgba(0,0,0,25); border-radius: 5px; padding: 0;")
                button.clicked.connect(lambda checked=False, p=preset, h=hex_color: self.select_color(p, h))
                colors.addWidget(button)
            inner.addLayout(colors)
            card.setToolTip(preset.note)
            cards_layout.addWidget(card)
            self.cards.append((preset, card))
        cards_layout.addStretch()
        self.scroll.setWidget(contents)
        self.results_label.setText(f"{len(presets)} 套 / {self.count} 色")
        self.select_preset(self.selected_preset)

    def select_preset(self, preset):
        self.selected_preset = preset
        self.preview.colors = preset.colors_for(self.count)
        self.preview.update()
        gradient = isinstance(preset, GradientPreset)
        self.preview_title.setText(
            f"{preset.name}  ·  {self.count} 色采样预览" if gradient
            else f"{preset.name}  ·  {self.count} 条曲线预览"
        )
        if gradient:
            self.gradient_preview.set_preset(preset)
        self.source_label.setText(f'<a href="{preset.source}" style="color:#426A9D">配色来源 ↗</a>')
        self.source_label.setToolTip(preset.note)
        for item, card in self.cards:
            card.setProperty("selected", item == preset)
            card.style().unpolish(card)
            card.style().polish(card)
            card.update()
        self.status.setText(preset.note)

    def select_gradient_position(self, position):
        preset = self.selected_preset
        if isinstance(preset, GradientPreset):
            self.select_color(preset, preset.color_at(position))

    def copy_cmap(self):
        preset = self.selected_preset
        if isinstance(preset, GradientPreset):
            QApplication.clipboard().setText(preset.cmap_name)
            self.status.setText(f'已复制 {preset.cmap_name}，可用于 Matplotlib 的 cmap 参数')

    def select_color(self, preset, hex_color):
        self.select_preset(preset)
        color = QColor(hex_color)
        self.update_info(preset.name, (color.red(), color.green(), color.blue()), hex_color)

    def update_info(self, name, rgb_int, hex_str):
        self.current_hex = hex_str
        self.name_label.setText(f"Name: {name}")
        self.rgb_label.setText(f"RGB: {rgb_int}")
        self.hex_label.setText(f"Hex: {hex_str}")
        self.swatch.setStyleSheet(f"background: {hex_str}; border-radius: 8px;")
        self.copy_color_button.setEnabled(True)

    def copy_color(self):
        if self.current_hex is not None:
            QApplication.clipboard().setText(self.current_hex)
            self.status.setText(f"已复制 {self.current_hex}")

    def copy_palette(self):
        colors = self.selected_preset.colors_for(self.count)
        QApplication.clipboard().setText(", ".join(colors))
        self.status.setText(f"已复制 {self.selected_preset.name} 的 {self.count} 个 HEX 色号")
