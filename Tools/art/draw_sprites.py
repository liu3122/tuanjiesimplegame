# -*- coding: utf-8 -*-
"""程序绘制几何类 UI 素材（面板、按钮、货币胶囊、列表行、卡片、格子、标题牌等）。

全部按 SS 倍尺寸绘制再缩小，边缘抗锯齿。不含任何文字，文字由 Unity 渲染。
九宫格边框登记在 make_meta.py 的 BORDERS 里。

用法（从项目根目录运行）：python -I draw_sprites.py <输出目录>
"""
import math, pathlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SS = 4                                   # 超采样倍数
CREAM = (255, 244, 228, 255)
WHITE = (255, 255, 255, 255)
OUT = pathlib.Path(".")


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def stops(*hs):
    """把一串色值变成均匀分布的渐变节点。"""
    return [(i / (len(hs) - 1), hexc(h)) for i, h in enumerate(hs)]


def vgrad(w, h, st):
    """竖向渐变图，尺寸 w×SS 高 h×SS。"""
    ys = np.linspace(0, 1, h * SS)
    pos = np.array([s[0] for s in st])
    cols = np.array([s[1] for s in st], dtype=float)
    arr = np.stack([np.interp(ys, pos, cols[:, c]) for c in range(3)] + [np.full(h * SS, 255.0)], axis=1)
    return Image.fromarray(arr.astype(np.uint8)[:, None, :].repeat(w * SS, axis=1), "RGBA")


def mask(w, h, rw, rh, r, x0=0, y0=0):
    """画布 w×h 上的圆角矩形遮罩，矩形宽 rw 高 rh，左上角在 (x0, y0)。单位都是最终像素。"""
    m = Image.new("L", (w * SS, h * SS), 0)
    ImageDraw.Draw(m).rounded_rectangle([x0 * SS, y0 * SS, (x0 + rw) * SS - 1, (y0 + rh) * SS - 1],
                                        radius=r * SS, fill=255)
    return m


def fill(w, h, st, m):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    im.paste(vgrad(w, h, st), (0, 0), m)
    return im


def stroke(im, rw, rh, r, x0, y0, color, lw):
    ImageDraw.Draw(im).rounded_rectangle([x0 * SS + lw * SS // 2, y0 * SS + lw * SS // 2,
                                          (x0 + rw) * SS - lw * SS // 2 - 1, (y0 + rh) * SS - lw * SS // 2 - 1],
                                         radius=r * SS, outline=color, width=lw * SS)


def gloss(im, x, y, w, h, r, top=90):
    """叠一层从上到下渐隐的白色高光。"""
    gm = mask(w, h, w, h, r)
    fade = np.tile(np.linspace(top, 0, h * SS)[:, None], (1, w * SS))
    gm = Image.fromarray((np.asarray(gm, dtype=float) * fade / 255).astype(np.uint8))
    gl = Image.new("RGBA", gm.size, WHITE)
    gl.putalpha(gm)
    im.alpha_composite(gl, (x * SS, y * SS))


def finish(im):
    return im.resize((im.width // SS, im.height // SS), Image.LANCZOS)


def button(w, h, st, outline=CREAM, ow=5, gl=90):
    """胶囊（宽大于高）或圆形（宽高相等）按钮，返回未缩小的图。"""
    im = fill(w, h, st, mask(w, h, w, h, min(w, h) // 2))
    stroke(im, w, h, min(w, h) // 2, 0, 0, outline, ow)
    if gl:
        gh = int(h * 0.56)
        gloss(im, int(1.5 * ow), ow + 2, w - 3 * ow, gh, gh // 2, gl)
    return im


def plate(w, h, r, st, line, lw):
    """圆角底板：渐变底 + 内描边。"""
    im = fill(w, h, st, mask(w, h, w, h, r))
    stroke(im, w, h, r, 0, 0, line, lw)
    return finish(im)


def star(r_out, r_in, cx, cy):
    return [((cx + r * math.cos(-math.pi / 2 + i * math.pi / 5)) * SS,
             (cy + r * math.sin(-math.pi / 2 + i * math.pi / 5)) * SS)
            for i in range(10) for r in (r_out if i % 2 == 0 else r_in,)]


def build():
    O = lambda n: OUT / (n + ".png")

    # ---- 主面板：白边 + 浅橙外线 ----
    im = fill(256, 256, [(0, (255, 255, 255))], mask(256, 256, 256, 256, 44))
    stroke(im, 256, 256, 44, 0, 0, hexc("#F2C48C") + (255,), 3)
    im.alpha_composite(fill(256, 256, stops("#FFFFFF", "#FBF8F3", "#F6F0E7"), mask(256, 256, 236, 236, 36, 10, 10)))
    finish(im).save(O("v2_panel_main"))
    sh = fill(256, 256, [(0, (40, 30, 20))], mask(256, 256, 236, 236, 40, 10, 14))
    sh.putalpha(sh.getchannel("A").point(lambda v: v * 90 // 255))
    finish(sh.filter(ImageFilter.GaussianBlur(5 * SS))).save(O("v2_panel_shadow"))

    # ---- 按钮 ----
    finish(button(256, 128, stops("#FFD54F", "#FF8A1E", "#EE5A1A"))).save(O("v2_btn_primary"))
    finish(button(256, 128, stops("#A8EC6E", "#5CCB36", "#43A82A"), WHITE)).save(O("v2_btn_green"))
    finish(button(256, 128, stops("#F6F5F3", "#DBD8D4", "#C8C4BF"), WHITE)).save(O("v2_btn_gray"))
    finish(button(256, 128, stops("#A6E6FF", "#45B8F2", "#2496D8"), WHITE)).save(O("v2_btn_blue"))
    finish(button(128, 128, stops("#8FDCFF", "#2F9FE6", "#1F7FC4"), WHITE, ow=6)).save(O("v2_btn_round_blue"))
    finish(button(128, 128, stops("#B5F07A", "#5FCC36", "#43A82A"), WHITE, ow=6)).save(O("v2_btn_round_green"))
    finish(button(128, 128, stops("#F6F5F3", "#D7D4D0", "#C2BEB9"), WHITE, ow=6)).save(O("v2_btn_round_gray"))

    # ---- 返回按钮 / 头像框：橙金圆环 ----
    ring = lambda: button(128, 128, stops("#FFC24A", "#F58A1A", "#E0700E"), CREAM, ow=5, gl=40)
    inner = mask(128, 128, 96, 96, 48, 16, 16)
    back = ring()
    back.alpha_composite(fill(128, 128, stops("#FFFFFF", "#FFE9C8"), inner))
    d = ImageDraw.Draw(back)
    arrow = [(50, 40), (30, 64), (50, 88), (56, 82), (42, 67), (98, 67), (98, 61), (42, 61), (56, 46)]
    d.polygon([(x * SS, y * SS) for x, y in arrow], fill=hexc("#F58A1A") + (255,))
    d.polygon([(x * SS - SS, y * SS - SS) for x, y in arrow], fill=WHITE)
    finish(back).save(O("v2_btn_back"))
    avatar = ring()
    avatar.alpha_composite(fill(128, 128, stops("#F2EEE6", "#DCD6CA"), inner))
    finish(avatar).save(O("v2_ring_avatar"))

    # ---- 标题缎带：两端深色飘带尾，中间是可拉伸的带身 ----
    w, h = 512, 128
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for tail in ([(0, 20), (92, 20), (92, 108), (0, 108), (34, 64)],
                 [(w, 20), (w - 92, 20), (w - 92, 108), (w, 108), (w - 34, 64)]):
        d.polygon([(x * SS, y * SS) for x, y in tail], fill=(222, 118, 14, 255), outline=(170, 84, 8, 255), width=2 * SS)
    im.alpha_composite(fill(w, h, stops("#FFCB4A", "#F9A21C", "#EF7F10"), mask(w, h, w - 112, h, 26, 56, 0)))
    stroke(im, w - 112, h, 26, 56, 0, CREAM, 5)
    stroke(im, w - 134, h - 22, 18, 67, 11, (255, 232, 190, 255), 3)
    finish(im).save(O("v2_ribbon_title"))

    # ---- 关闭按钮 ----
    im = button(96, 96, stops("#FF7A4A", "#F2502A", "#DC3A1A"), WHITE, ow=5, gl=60)
    d = ImageDraw.Draw(im)
    for s in (1, -1):                                    # 白色叉，右下留一圈橙色衬边
        d.line([((48 - s * 22) * SS, 27 * SS), ((48 + s * 22) * SS, 70 * SS)], fill=(200, 50, 20, 255), width=13 * SS)
        d.line([((48 - s * 22) * SS, 25 * SS), ((48 + s * 22) * SS, 68 * SS)], fill=WHITE, width=10 * SS)
    finish(im).save(O("v2_close"))

    # ---- 货币胶囊：左端图标、右端加号，中间留空给数字 ----
    plus = button(56, 56, stops("#B5F07A", "#5FCC36", "#43A82A"), WHITE, ow=5, gl=70)
    for name, icon in (("v2_pill_coin", "v2_icon_coin"), ("v2_pill_gem", "v2_icon_gem")):
        im = fill(256, 96, stops("#FFF8F4", "#FBE2D9"), mask(256, 96, 256, 84, 42, 0, 6))
        stroke(im, 256, 84, 42, 0, 6, WHITE, 4)
        ic = Image.open(O(icon)).convert("RGBA").resize((80 * SS, 80 * SS), Image.LANCZOS)
        im.alpha_composite(ic, (2 * SS, 8 * SS))
        im.alpha_composite(plus, (196 * SS, 20 * SS))
        finish(im).save(O(name))

    # ---- 列表行 / 卡片 / 格子 / 进度条 ----
    line = hexc("#EFE4D6") + (255,)
    plate(128, 64, 18, stops("#FFFFFF", "#FCFAF7"), line, 2).save(O("v2_row"))
    plate(128, 64, 18, stops("#FFFFFF", "#FFF6EA"), hexc("#FFB03A") + (255,), 3).save(O("v2_row_selected"))
    plate(128, 128, 28, stops("#FFFFFF", "#FCFAF7"), line, 2).save(O("v2_card"))
    plate(192, 140, 24, stops("#FFFFFF", "#FFFDF8"), hexc("#F5A23A") + (255,), 4).save(O("v2_cell_closed"))
    plate(192, 140, 24, stops("#FFE27A", "#F7A81E"), hexc("#D9820C") + (255,), 4).save(O("v2_cell_open"))
    plate(128, 32, 16, stops("#F1EDE6", "#E3DED5"), WHITE, 2).save(O("v2_bar_track"))

    # ---- 角标：幸运星星、陷阱警示 ----
    im = Image.new("RGBA", (64 * SS, 64 * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).polygon(star(29, 13, 32, 35), fill=hexc("#FFC531") + (255,), outline=WHITE, width=4 * SS)
    finish(im).save(O("v2_badge_star"))
    im = Image.new("RGBA", (64 * SS, 64 * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(32 * SS, 8 * SS), (58 * SS, 54 * SS), (6 * SS, 54 * SS)], fill=hexc("#FF5A4A") + (255,),
              outline=WHITE, width=4 * SS)
    d.rounded_rectangle([27 * SS, 20 * SS, 37 * SS, 38 * SS], radius=4 * SS, fill=WHITE)
    d.rounded_rectangle([27 * SS, 42 * SS, 37 * SS, 50 * SS], radius=4 * SS, fill=WHITE)
    finish(im).save(O("v2_badge_trap"))


if __name__ == "__main__":
    OUT = pathlib.Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    build()
    print("done", OUT)
