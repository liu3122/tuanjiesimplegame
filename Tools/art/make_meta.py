# -*- coding: utf-8 -*-
"""给 Assets/AssetRaw/UI 下的 v2_*.png 生成 .meta。

以现有 panel_gold.png.meta 为模板，只改 GUID、最大尺寸、九宫格边框、图集标签。
重复运行安全：已有 .meta 的 GUID 不会变。
同时把全部名字输出到 Tools/art/v2_names.txt，用来登记进 UITheme._atlasOf。

用法（从项目根目录运行）：python -I make_meta.py
"""
import pathlib, re, uuid

UI = pathlib.Path("Assets/AssetRaw/UI")
TEMPLATE = UI / "panel_gold.png.meta"

# 九宫格边框（左、下、右、上），单位像素。没列出的素材不拉伸，边框为 0。
BORDERS = {
    "v2_panel_main": (56, 56, 56, 56), "v2_panel_shadow": (56, 56, 56, 56),
    "v2_btn_primary": (64, 30, 64, 30), "v2_btn_green": (64, 30, 64, 30),
    "v2_btn_gray": (64, 30, 64, 30), "v2_btn_blue": (64, 30, 64, 30),
    "v2_ribbon_title": (150, 0, 150, 0),
    "v2_pill_coin": (88, 0, 68, 0), "v2_pill_gem": (88, 0, 68, 0),
    "v2_row": (28, 16, 28, 16), "v2_row_selected": (28, 16, 28, 16),
    "v2_card": (40, 40, 40, 40),
    "v2_cell_closed": (36, 32, 36, 32), "v2_cell_open": (36, 32, 36, 32),
    "v2_bar_track": (16, 0, 16, 0),
}
MAX_SIZE = {"v2_bg_scene": 2048, "v2_banker": 1024}

template = TEMPLATE.read_text(encoding="utf-8")
names = []
for png in sorted(UI.glob("v2_*.png")):
    name = png.stem
    names.append(name)
    meta = png.with_name(png.name + ".meta")
    if meta.exists():                                    # 已有的不覆盖，GUID 保持稳定
        continue
    l, b, r, t = BORDERS.get(name, (0, 0, 0, 0))
    text = template
    text = re.sub(r"^guid: .*$", "guid: " + uuid.uuid4().hex, text, count=1, flags=re.M)
    text = re.sub(r"^  maxTextureSize: .*$", f"  maxTextureSize: {MAX_SIZE.get(name, 512)}", text, count=1, flags=re.M)
    text = re.sub(r"^  spriteBorder: .*$", f"  spriteBorder: {{x: {l}, y: {b}, z: {r}, w: {t}}}", text, count=1, flags=re.M)
    text = re.sub(r"^  spritePackingTag: .*$", "  spritePackingTag: v2", text, count=1, flags=re.M)
    meta.write_text(text, encoding="utf-8", newline="\n")

missing = [n for n in BORDERS if n not in names]
print(f"v2 素材 {len(names)} 个，.meta 共 {len(list(UI.glob('v2_*.png.meta')))} 个")
if missing:
    print("[!] BORDERS 里有名字对不上文件：", missing)

lines, row = [], []
for n in names:
    row.append(f'"{n}"')
    if len(row) == 5:
        lines.append("            " + ", ".join(row) + ",")
        row = []
if row:
    lines.append("            " + ", ".join(row))
pathlib.Path("Tools/art/v2_names.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
