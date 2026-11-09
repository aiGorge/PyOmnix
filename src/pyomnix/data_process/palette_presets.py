"""Offline colour recommendations; selections are curated by PyOmnix.

Journal colour values: https://github.com/nanxstats/ggsci/blob/master/R/palettes.R
These are journal-inspired palettes, not official journal requirements.
Paul Tol values: https://sronpersonalpages.nl/~pault/ (retrieved 2026-11-09).
Tableau/ColorBrewer values: Matplotlib's installed qualitative colormaps,
documented at https://matplotlib.org/stable/gallery/color/colormap_reference.html.
Genshin values: https://github.com/zomosky/anime-palettes
dist/anime_palettes.json, retrieved 2026-11-09. Subsets below are our selections,
not the upstream author's rankings or a claim of colour-vision accessibility.

The Genshin palette data is used under the following license:
MIT License
Copyright (c) 2026 zomosky

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

from dataclasses import dataclass

from .genshin_palette_data import GENSHIN_CHARACTERS
from .genshin_extracted_data import EXTRACTED_GENSHIN_CHARACTERS


@dataclass(frozen=True)
class PalettePreset:
    name: str
    category: str
    colors: tuple[str, ...]
    selections: tuple[tuple[int, ...], ...]  # Explicit 2, 3, 4, 5 colour subsets.
    source: str
    note: str

    def colors_for(self, count: int) -> tuple[str, ...]:
        if count not in (2, 3, 4, 5):
            raise ValueError("Colour count must be between 2 and 5")
        return tuple(self.colors[i] for i in self.selections[count - 2])


_NPG = ("#E64B35", "#4DBBD5", "#00A087", "#3C5488", "#F39B7F",
        "#8491B4", "#91D1C2", "#DC0000", "#7E6148", "#B09C85")
_AAAS = ("#3B4992", "#EE0000", "#008B45", "#631879", "#008280",
         "#BB0021", "#5F559B", "#A20056", "#808180", "#1B1919")
_FIRST = ((0, 1), (0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 3, 4))
_SCI_SOURCE = "https://nanx.me/ggsci/"
_GENSHIN_SOURCE = "https://github.com/zomosky/anime-palettes"
_GENSHIN_NOTE = "角色主题色 · PyOmnix 精选子集"
_TOL_SOURCE = "https://sronpersonalpages.nl/~pault/"
_MPL_SOURCE = "https://matplotlib.org/stable/gallery/color/colormap_reference.html"

PRESETS = (
    PalettePreset("Nature · 经典", "期刊风格", _NPG, _FIRST, _SCI_SOURCE,
                  "ggsci NPG · 原色板前 N 色"),
    PalettePreset("Nature · 冷暖精选", "期刊风格", _NPG,
                  ((0, 3), (0, 3, 2), (0, 3, 2, 5), (0, 3, 2, 5, 8)),
                  _SCI_SOURCE, "ggsci NPG · PyOmnix 精选子集"),
    PalettePreset("Science · 经典", "期刊风格", _AAAS, _FIRST, _SCI_SOURCE,
                  "ggsci AAAS · 原色板前 N 色"),
    PalettePreset("Science · 沉稳精选", "期刊风格", _AAAS,
                  ((0, 1), (0, 1, 4), (0, 1, 4, 3), (0, 1, 4, 3, 8)),
                  _SCI_SOURCE, "ggsci AAAS · PyOmnix 精选子集"),
    PalettePreset("胡桃 · 绯梅", "原神角色",
                  ("#C74E4D", "#792C3D", "#49435F", "#DE9476", "#BCB6AF", "#D5B326"),
                  ((0, 2), (0, 2, 5), (0, 2, 5, 3), (0, 2, 5, 3, 1)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("钟离 · 琥珀岩金", "原神角色",
                  ("#B37C00", "#D3B46A", "#BBB6AC", "#6E7F72", "#4A4644", "#895829"),
                  ((0, 4), (0, 4, 3), (0, 4, 3, 1), (0, 4, 3, 1, 5)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("温迪 · 风薄荷", "原神角色",
                  ("#089275", "#216156", "#3B5A6E", "#949795", "#8FC2B0", "#C8B384"),
                  ((0, 2), (0, 2, 5), (0, 2, 5, 4), (0, 2, 5, 4, 1)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("神里绫华 · 霜蓝", "原神角色",
                  ("#73BDFD", "#B5B7B9", "#C8657D", "#A497C6", "#6C889E", "#2B5C8C"),
                  ((5, 2), (5, 2, 0), (5, 2, 0, 3), (5, 2, 0, 3, 4)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("甘雨 · 冰蓝", "原神角色",
                  ("#5586CB", "#9BBADF", "#8A8F96", "#C34759", "#766987", "#33466E"),
                  ((0, 3), (0, 3, 5), (0, 3, 5, 1), (0, 3, 5, 1, 4)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("雷电将军 · 雷紫", "原神角色",
                  ("#886CD4", "#BDA5F0", "#B6B2BD", "#A16D8D", "#5C3F8E", "#484552"),
                  ((0, 5), (0, 5, 3), (0, 5, 3, 1), (0, 5, 3, 1, 4)),
                  _GENSHIN_SOURCE, _GENSHIN_NOTE),
    PalettePreset("NEJM · 经典", "期刊风格",
                  ("#BC3C29", "#0072B5", "#E18727", "#20854E", "#7876B1"),
                  _FIRST, "https://nanx.me/ggsci/reference/pal_nejm.html",
                  "ggsci NEJM · 原色板前 N 色"),
    PalettePreset("Lancet · 经典", "期刊风格",
                  ("#00468B", "#ED0000", "#42B540", "#0099B4", "#925E9F"),
                  _FIRST, "https://nanx.me/ggsci/reference/pal_lancet.html",
                  "ggsci Lancet · 原色板前 N 色"),
    PalettePreset("JAMA · 经典", "期刊风格",
                  ("#374E55", "#DF8F44", "#00A1D5", "#B24745", "#79AF97"),
                  _FIRST, "https://nanx.me/ggsci/reference/pal_jama.html",
                  "ggsci JAMA · 原色板前 N 色"),
    PalettePreset("Tol Bright · 明快", "Paul Tol",
                  ("#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE"),
                  _FIRST, _TOL_SOURCE, "Paul Tol Bright · 作者默认顺序前 N 色"),
    PalettePreset("Tol Vibrant · 鲜明", "Paul Tol",
                  ("#EE7733", "#0077BB", "#33BBEE", "#EE3377", "#CC3311"),
                  _FIRST, _TOL_SOURCE, "Paul Tol Vibrant · 作者默认顺序前 N 色"),
    PalettePreset("Tol Muted · 柔和", "Paul Tol",
                  ("#CC6677", "#332288", "#DDCC77", "#117733", "#88CCEE"),
                  _FIRST, _TOL_SOURCE, "Paul Tol Muted · 作者默认顺序前 N 色"),
    PalettePreset("Tol Dark · 深色精选", "Paul Tol",
                  ("#4477BB", "#CC4466", "#228833", "#2255AA", "#993366",
                   "#006644", "#117788", "#882288", "#BB4488", "#775500", "#444444"),
                  ((0, 1), (0, 1, 2), (0, 1, 2, 9), (0, 1, 2, 9, 4)),
                  _TOL_SOURCE, "Paul Tol Dark · PyOmnix 精选子集，偏重白底可见度"),
    PalettePreset("Tableau 10 · 经典", "经典分类",
                  ("#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD"),
                  _FIRST, _MPL_SOURCE, "Matplotlib tab10 · 原色板前 N 色"),
    PalettePreset("Set1 · 明亮", "经典分类",
                  ("#E41A1C", "#377EB8", "#4DAF4A", "#984EA3", "#FF7F00"),
                  _FIRST, _MPL_SOURCE, "ColorBrewer Set1 · 原色板前 N 色"),
    PalettePreset("Set2 · 柔和彩色", "经典分类",
                  ("#66C2A5", "#FC8D62", "#8DA0CB", "#E78AC3", "#A6D854"),
                  _FIRST, _MPL_SOURCE, "ColorBrewer Set2 · 原色板前 N 色"),
    PalettePreset("Set3 · 浅色精选", "经典分类",
                  ("#8DD3C7", "#FFFFB3", "#BEBADA", "#FB8072", "#80B1D3",
                   "#FDB462", "#B3DE69", "#FCCDE5", "#D9D9D9", "#BC80BD",
                   "#CCEBC5", "#FFED6F"),
                  ((0, 3), (0, 3, 2), (0, 3, 2, 5), (0, 3, 2, 5, 4)),
                  _MPL_SOURCE, "ColorBrewer Set3 · 精选子集，适合填充，白底细线较浅"),
    PalettePreset("Dark2 · 深色对比", "经典分类",
                  ("#1B9E77", "#D95F02", "#7570B3", "#E7298A", "#66A61E"),
                  _FIRST, _MPL_SOURCE, "ColorBrewer Dark2 · 原色板前 N 色"),
    PalettePreset("Paired · 成对分组", "经典分类",
                  ("#A6CEE3", "#1F78B4", "#B2DF8A", "#33A02C", "#FB9A99", "#E31A1C"),
                  ((0, 1), (0, 1, 3), (0, 1, 2, 3), (0, 1, 2, 3, 5)),
                  _MPL_SOURCE, "ColorBrewer Paired · 精选子集，保留深浅配对"),
    PalettePreset("Accent · 强调精选", "经典分类",
                  ("#7FC97F", "#BEAED4", "#FDC086", "#FFFF99", "#386CB0",
                   "#F0027F", "#BF5B17", "#666666"),
                  ((4, 5), (4, 5, 0), (4, 5, 0, 2), (4, 5, 0, 2, 1)),
                  _MPL_SOURCE, "ColorBrewer Accent · PyOmnix 精选子集"),
    PalettePreset("Pastel1 · 粉彩", "经典分类",
                  ("#FBB4AE", "#B3CDE3", "#CCEBC5", "#DECBE4", "#FED9A6"),
                  _FIRST, _MPL_SOURCE, "ColorBrewer Pastel1 · 原序前 N 色，适合填充，白底细线较浅"),
    PalettePreset("Pastel2 · 淡彩", "经典分类",
                  ("#B3E2CD", "#FDCDAC", "#CBD5E8", "#F4CAE4", "#E6F5C9"),
                  _FIRST, _MPL_SOURCE, "ColorBrewer Pastel2 · 原序前 N 色，适合填充，白底细线较浅"),
)


PRESETS += tuple(
    PalettePreset(
        f"{name} · 角色主题", "原神角色", colors, selections,
        "https://github.com/Schwarzeneggerjune/Genshinpalette",
        "Genshinpalette · 原始色号 / PyOmnix 子集；浅色适合填充",
    )
    for _key, name, colors, selections in GENSHIN_CHARACTERS
)

PRESETS += tuple(
    PalettePreset(
        f"{name} · 祈愿立绘取色", "原神角色", colors, selections, image_url,
        "祈愿立绘（含特效）· RGB 各通道相对原始色值微调≤5%，非官方配色方案",
    )
    for _slug, name, colors, selections, image_url, _sha256 in EXTRACTED_GENSHIN_CHARACTERS
)


@dataclass(frozen=True)
class GradientPreset:
    """Sample installed Matplotlib maps, preserving their original colour paths."""

    name: str
    category: str
    cmap_name: str
    note: str
    source: str = "https://matplotlib.org/stable/users/explain/colors/colormaps.html"

    def color_at(self, position: float) -> str:
        from matplotlib import colormaps
        from matplotlib.colors import to_hex

        if not 0 <= position <= 1:
            raise ValueError("Gradient position must be between 0 and 1")
        # Float input is normalized; integer input would index the lookup table.
        return to_hex(colormaps[self.cmap_name](float(position))).upper()

    def colors_for(self, count: int) -> tuple[str, ...]:
        if count not in (2, 3, 4, 5):
            raise ValueError("Colour count must be between 2 and 5")
        # Cyclic maps wrap around: do not sample the closing endpoint twice.
        denominator = count if self.category == "循环渐变" else count - 1
        return tuple(self.color_at(i / denominator) for i in range(count))

    def ramp_colors(self) -> tuple[str, ...]:
        return tuple(self.color_at(i / 255) for i in range(256))


GRADIENT_PRESETS = (
    GradientPreset("Viridis · 蓝绿黄", "顺序渐变", "viridis", "顺序型 · 适合强度、浓度等有序数据"),
    GradientPreset("Plasma · 紫红黄", "顺序渐变", "plasma", "顺序型 · 适合强度与热图"),
    GradientPreset("Inferno · 暗紫橙黄", "顺序渐变", "inferno", "顺序型 · 从暗到亮展示数值大小"),
    GradientPreset("Magma · 黑紫暖白", "顺序渐变", "magma", "顺序型 · 从暗到亮展示数值大小"),
    GradientPreset("Cividis · 蓝灰黄", "顺序渐变", "cividis", "顺序型 · 适合有序数值"),
    GradientPreset("Blues · 浅蓝深蓝", "顺序渐变", "Blues", "顺序型 · 单色系，低值浅、高值深"),
    GradientPreset("YlGnBu · 黄绿蓝", "顺序渐变", "YlGnBu", "顺序型 · 低值浅、高值深"),
    GradientPreset("Coolwarm · 冷暖", "发散渐变", "coolwarm", "发散型 · 适合围绕中心值的正负变化"),
    GradientPreset("RdBu · 红白蓝", "发散渐变", "RdBu", "发散型 · 低值红、高值蓝；需将中心值映射到中点"),
    GradientPreset("BrBG · 棕白青", "发散渐变", "BrBG", "发散型 · 两端变化，中间为浅色"),
    GradientPreset("PiYG · 粉白绿", "发散渐变", "PiYG", "发散型 · 两端变化，中间为浅色"),
    GradientPreset("Twilight · 暮光", "循环渐变", "twilight", "循环型 · 适合相位、角度；采样不重复末端"),
    GradientPreset("Twilight shifted · 移相暮光", "循环渐变", "twilight_shifted", "循环型 · 暮光的移相版本；采样不重复末端"),
    GradientPreset("Greys · 灰阶", "顺序渐变", "Greys", "顺序型 · 低值白、高值黑，适合灰度输出"),
    GradientPreset("Purples · 紫阶", "顺序渐变", "Purples", "顺序型 · 浅紫到深紫"),
    GradientPreset("Greens · 绿阶", "顺序渐变", "Greens", "顺序型 · 浅绿到深绿"),
    GradientPreset("Oranges · 橙阶", "顺序渐变", "Oranges", "顺序型 · 浅橙到深橙"),
    GradientPreset("Reds · 红阶", "顺序渐变", "Reds", "顺序型 · 浅红到深红"),
    GradientPreset("YlOrBr · 黄橙棕", "顺序渐变", "YlOrBr", "顺序型 · 从浅黄过渡到深棕"),
    GradientPreset("YlOrRd · 黄橙红", "顺序渐变", "YlOrRd", "顺序型 · 从浅黄过渡到深红"),
    GradientPreset("OrRd · 橙红", "顺序渐变", "OrRd", "顺序型 · 从浅橙过渡到深红"),
    GradientPreset("PuRd · 紫红", "顺序渐变", "PuRd", "顺序型 · 从浅紫过渡到深红"),
    GradientPreset("BuPu · 蓝紫", "顺序渐变", "BuPu", "顺序型 · 从浅蓝过渡到深紫"),
    GradientPreset("GnBu · 绿蓝", "顺序渐变", "GnBu", "顺序型 · 从浅绿过渡到深蓝"),
    GradientPreset("PuBuGn · 紫蓝绿", "顺序渐变", "PuBuGn", "顺序型 · 从浅紫过渡到深蓝绿"),
    GradientPreset("PRGn · 紫白绿", "发散渐变", "PRGn", "发散型 · 两端变化，中间为浅色"),
    GradientPreset("PuOr · 橙白紫", "发散渐变", "PuOr", "发散型 · 低值橙、高值紫；中心值需映射到中点"),
    GradientPreset("RdYlBu · 红黄蓝", "发散渐变", "RdYlBu", "发散型 · 中间为浅黄，适合围绕中心值的变化"),
    GradientPreset("RdYlGn · 红黄绿", "发散渐变", "RdYlGn", "发散型 · 红绿对比，区分时建议配合标记或线型"),
    GradientPreset("Spectral · 多色发散", "发散渐变", "Spectral", "发散型 · 红橙经浅黄过渡到蓝紫"),
)
