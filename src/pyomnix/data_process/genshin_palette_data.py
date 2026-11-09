"""Additional character palettes from Schwarzeneggerjune/Genshinpalette.

Source: https://github.com/Schwarzeneggerjune/Genshinpalette
Data: data/colorlist.rda, retrieved 2026-11-09.
SHA256: cfa18a35dcaf20cf27e95d01e3fac8b5c13a58bd65a3f93cc1a1e1b0b96865ce
Original six HEX values are retained verbatim; no interpolation or recolouring.
Chinese names and fixed 2-5 colour subsets are curated by PyOmnix. Each subset
includes a selected theme colour and maximizes its minimum CIE76 distance
among colours and white, then total distance to break ties. This is not a
colour-blind safety guarantee. These are community palettes, not official codes.

The source repository's LICENSE file grants the following MIT license:
MIT License
Copyright (c) 2023 Fudan LuLab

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

# (upstream key, Chinese name, original colours, fixed 2/3/4/5-colour subsets)
GENSHIN_CHARACTERS = (
    ('ALBEDO', '阿贝多',
     ('#221F27', '#3F3A42', '#55556F', '#967E75', '#C3B7AF', '#EDE9E6'),
     ((2, 3), (2, 0, 3), (2, 0, 3, 4), (2, 0, 1, 3, 4))),
    ('ALOY', '埃洛伊',
     ('#38333A', '#6F493E', '#7F8C9A', '#827066', '#BF8A65', '#E7DDD8'),
     ((4, 0), (4, 0, 2), (4, 0, 1, 2), (4, 0, 1, 2, 3))),
    ('AMBER', '安柏',
     ('#3C2425', '#654F4B', '#AD8B73', '#B82F2E', '#C9BAB7', '#EFE7E4'),
     ((3, 0), (3, 0, 2), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('ARATAKIITTO', '荒泷一斗',
     ('#29221D', '#4F3E39', '#774E3E', '#8E7E6B', '#D2B988', '#EADBBF'),
     ((2, 4), (2, 0, 4), (2, 0, 3, 4), (2, 0, 3, 4, 5))),
    ('BARBARA', '芭芭拉',
     ('#373544', '#44587C', '#A99E9B', '#BCBBC2', '#D1C9C1', '#F3EFE9'),
     ((1, 2), (1, 0, 3), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('BEIDOU', '北斗',
     ('#2B2022', '#362C33', '#45393F', '#7E3F46', '#866D73', '#EEE2DB'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 2, 4, 5))),
    ('BENNETT', '班尼特',
     ('#242738', '#523227', '#666477', '#826542', '#C1B29D', '#EDDCCA'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('CHONGYUN', '重云',
     ('#213853', '#605E5B', '#6A8FAE', '#A18A6D', '#B7BEC4', '#EBE8E4'),
     ((2, 3), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 4))),
    ('DILUC', '迪卢克',
     ('#0E1114', '#2A2323', '#2D3534', '#857874', '#9C432F', '#EDCEC4'),
     ((4, 0), (4, 0, 3), (4, 0, 3, 5), (4, 0, 2, 3, 5))),
    ('DIONA', '迪奥娜',
     ('#2E2B38', '#684C4F', '#8F7469', '#CB8D6A', '#CDB6B6', '#F9E8E1'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('EULA', '优菈',
     ('#30323D', '#425E84', '#A1A4A1', '#D8E4EA', '#E4F8FF', '#FAFEFF'),
     ((1, 2), (1, 0, 2), (1, 0, 2, 3), (1, 0, 2, 3, 4))),
    ('FISCHL', '菲谢尔',
     ('#36272A', '#554462', '#886770', '#B99EC6', '#D6B697', '#FBF3E8'),
     ((1, 3), (1, 3, 4), (1, 0, 3, 4), (1, 0, 2, 3, 4))),
    ('GOROU', '五郎',
     ('#363935', '#9C9184', '#9F7744', '#ECD786', '#F6EFD4', '#FEFDF8'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 4))),
    ('JEAN', '琴',
     ('#252727', '#375B6E', '#796B56', '#A6A09B', '#D1CECE', '#F8F3EC'),
     ((1, 3), (1, 0, 2), (1, 0, 2, 3), (1, 0, 2, 3, 4))),
    ('KAEDEHARAKAZUHA', '枫原万叶',
     ('#261C19', '#4A4139', '#73251B', '#798D81', '#C69378', '#E0E2DB'),
     ((2, 3), (2, 0, 3), (2, 0, 3, 4), (2, 0, 1, 3, 4))),
    ('KAEYA', '凯亚',
     ('#18181D', '#2E3442', '#344764', '#847068', '#AEB1C6', '#CFD9EE'),
     ((2, 3), (2, 3, 4), (2, 0, 3, 4), (2, 0, 3, 4, 5))),
    ('KAMISATOAYATO', '神里绫人',
     ('#2B5288', '#55688D', '#62ABDC', '#8199B1', '#B1CDE5', '#EDF1F2'),
     ((0, 2), (0, 2, 4), (0, 2, 3, 4), (0, 1, 2, 3, 4))),
    ('KEQING', '刻晴',
     ('#312536', '#49407B', '#684942', '#776996', '#AFA7BC', '#E1E6F9'),
     ((1, 2), (1, 2, 4), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('KLEE', '可莉',
     ('#381914', '#836662', '#A22C19', '#D38069', '#E9D0B9', '#F9F3E9'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 4))),
    ('KONG', '空',
     ('#2F2626', '#493634', '#86614A', '#908484', '#D6B791', '#EED4AA'),
     ((4, 0), (4, 0, 2), (4, 0, 2, 3), (4, 0, 2, 3, 5))),
    ('KUJOSARA', '九条裟罗',
     ('#312C32', '#725A57', '#7B7684', '#C6B397', '#E7E4E0', '#FFF3E1'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 5))),
    ('LISA', '丽莎',
     ('#2C2737', '#433D73', '#7B6D6F', '#87839F', '#C2B1AC', '#E5E5EC'),
     ((1, 2), (1, 2, 4), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('MONA', '莫娜',
     ('#412834', '#4D3B5F', '#725F87', '#9B414B', '#AC827E', '#E9DBD4'),
     ((2, 3), (2, 3, 4), (2, 0, 3, 4), (2, 0, 1, 3, 4))),
    ('NINGGUANG', '凝光',
     ('#4A3B2C', '#8E745A', '#BA956F', '#BCA99D', '#F4EBE0', '#FFFCF7'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 4))),
    ('NOELLE', '诺艾尔',
     ('#513143', '#8B7674', '#908C9C', '#AC2C57', '#C2B7BE', '#F3EFF0'),
     ((3, 1), (3, 0, 2), (3, 0, 1, 4), (3, 0, 1, 2, 4))),
    ('QIQI', '七七',
     ('#3A2E53', '#644A87', '#7678A5', '#A9788F', '#AFAFCE', '#EBEEEC'),
     ((1, 4), (1, 3, 4), (1, 2, 3, 4), (1, 0, 2, 3, 4))),
    ('RAZOR', '雷泽',
     ('#332D35', '#5F5745', '#756F6D', '#926942', '#B6AD92', '#EDEFEE'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('ROSARIA', '罗莎莉亚',
     ('#301D27', '#583F47', '#6A1C2F', '#7F5058', '#A78E8C', '#EBE0DE'),
     ((2, 4), (2, 0, 4), (2, 0, 3, 4), (2, 0, 1, 3, 4))),
    ('SANGONOMIIYAKOKOMI', '珊瑚宫心海',
     ('#5B527F', '#8C8ECD', '#B3CEFF', '#C4C7E7', '#EEE3E7', '#F2F3FF'),
     ((1, 3), (1, 0, 3), (1, 0, 2, 3), (1, 0, 2, 3, 4))),
    ('SAYU', '早柚',
     ('#362830', '#5E4B41', '#6B6260', '#AB8265', '#CCB490', '#EDE0C9'),
     ((3, 0), (3, 0, 2), (3, 0, 1, 4), (3, 0, 1, 4, 5))),
    ('SHENHE', '申鹤',
     ('#3E4F64', '#769FC4', '#9EA1AD', '#ADBFCD', '#B3D0E6', '#E8F4F9'),
     ((1, 0), (1, 0, 4), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('SUCROSE', '砂糖',
     ('#26354C', '#6C6A6C', '#848D83', '#9CA9B6', '#AE9E8D', '#EBE8DE'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 4))),
    ('TARTAGLIA', '达达利亚',
     ('#1A1516', '#4E505D', '#5B2621', '#876564', '#8EADC0', '#DAD3CE'),
     ((2, 4), (2, 1, 4), (2, 0, 1, 4), (2, 0, 1, 3, 4))),
    ('THOMA', '托马',
     ('#3C2D28', '#A44730', '#D59957', '#EDDEC0', '#FFEBB7', '#FFFEFC'),
     ((1, 0), (1, 0, 2), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('XIANGLING', '香菱',
     ('#372C2D', '#874441', '#AA918A', '#BD854A', '#F9ECDF', '#FFF7EB'),
     ((3, 0), (3, 0, 2), (3, 0, 1, 2), (3, 0, 1, 2, 4))),
    ('XIAO', '魈',
     ('#1B1722', '#29393F', '#493844', '#6C6E69', '#6F7D97', '#E4E5DD'),
     ((1, 4), (1, 3, 4), (1, 0, 3, 4), (1, 0, 2, 3, 4))),
    ('XINGQIU', '行秋',
     ('#1B262F', '#414A50', '#807A6C', '#8B9AA1', '#CCBDB5', '#FBEEE2'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('XINYAN', '辛焱',
     ('#2B1B1D', '#55312E', '#7C625A', '#AF2E1F', '#B78169', '#E8E1DC'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 2, 4))),
    ('YAEMIKO', '八重神子',
     ('#522A2E', '#99486B', '#AC3B3D', '#B38C8E', '#E4A9A4', '#F4E9E3'),
     ((1, 4), (1, 2, 4), (1, 0, 2, 4), (1, 0, 2, 3, 4))),
    ('YANFEI', '烟绯',
     ('#372626', '#84333B', '#8D6556', '#B1979A', '#D4ACA4', '#F5D8CB'),
     ((1, 3), (1, 0, 3), (1, 0, 2, 4), (1, 0, 2, 3, 5))),
    ('YELAN', '夜兰',
     ('#191C32', '#2A2F5A', '#3B406A', '#4A5A9D', '#A29FB0', '#E2EEF6'),
     ((3, 0), (3, 0, 4), (3, 0, 2, 4), (3, 0, 1, 4, 5))),
    ('YING', '荧',
     ('#343A4C', '#7E796F', '#8DB3CA', '#AFC5D7', '#CAB096', '#E4E7E3'),
     ((2, 0), (2, 0, 4), (2, 0, 1, 4), (2, 0, 1, 3, 4))),
    ('YOIMIYA', '宵宫',
     ('#351914', '#41343A', '#9D362B', '#AA8063', '#E19B6C', '#ECD8C5'),
     ((2, 1), (2, 0, 4), (2, 0, 3, 4), (2, 0, 3, 4, 5))),
    ('YUNJIN', '云堇',
     ('#322E44', '#7A535B', '#97839C', '#E5D1A0', '#F2F2F1', '#FFF5D2'),
     ((2, 0), (2, 0, 3), (2, 0, 1, 3), (2, 0, 1, 3, 5))),
)
