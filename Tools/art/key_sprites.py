# -*- coding: utf-8 -*-
"""纯色底素材图 → 透明 PNG（抠图 + 自动切分 + 统一尺寸）。

底色取自图片左上、右上、左下三块角落的中位色，不用手工指定。
右下角的水印区域在处理前抹成底色。
物件按"行投影、列投影"自动切分，不要求等分网格。

用法：python -I key_sprites.py <清单.json>
清单是一个数组，每项：
  {"src": "图.jpg", "out": ["名字1", "名字2"], "size": 256, "dir": "输出目录"}
切出来的物件数必须和 out 的数量一致，否则报错并列出实际数量。
"bg": true 的项不做抠图，只裁掉底部去水印并缩放到指定宽度。
"""
import json, pathlib, sys
import numpy as np
from PIL import Image

T0, T1 = 36.0, 90.0        # 离底色小于 T0 全透明，大于 T1 全不透明
MIN_GAP = 10               # 行/列投影里小于这个像素的空隙不算间隔
MIN_SIZE = 16               # 比这还小的碎块当作噪点丢掉


def runs(flags, min_gap):
    """把布尔序列切成连续为 True 的区段，间隔不超过 min_gap 的区段合并。"""
    idx = np.flatnonzero(flags)
    if len(idx) == 0:
        return []
    cuts = np.flatnonzero(np.diff(idx) > min_gap)
    starts = np.r_[idx[0], idx[cuts + 1]]
    ends = np.r_[idx[cuts], idx[-1]] + 1
    return list(zip(starts.tolist(), ends.tolist()))


def key_out(path):
    im = np.asarray(Image.open(path).convert("RGB")).astype(np.float64)
    h, w, _ = im.shape
    r = 40
    corners = np.concatenate([
        im[:r, :r].reshape(-1, 3), im[:r, -r:].reshape(-1, 3), im[-r:, :r].reshape(-1, 3)])
    k = np.median(corners, axis=0)
    im[int(h * 0.90):, int(w * 0.78):] = k            # 抹掉右下角水印（竖版和横版都覆盖到）
    dist = np.sqrt(((im - k) ** 2).sum(axis=2))
    a = np.clip((dist - T0) / (T1 - T0), 0.0, 1.0)
    fg = im.copy()
    edge = (a > 0) & (a < 1)
    fg[edge] = k + (im[edge] - k) / a[edge][:, None]  # 把混进来的底色扣掉
    rgba = np.dstack([np.clip(fg, 0, 255), a * 255.0]).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA"), k


def split_items(img):
    a = np.asarray(img)[:, :, 3]
    mask = a > 50
    items = []
    for y0, y1 in runs(mask.any(axis=1), MIN_GAP):
        band = mask[y0:y1]
        for x0, x1 in runs(band.any(axis=0), MIN_GAP):
            sub = mask[y0:y1, x0:x1]
            ys, xs = np.nonzero(sub)
            box = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
            if box[2] - box[0] >= MIN_SIZE and box[3] - box[1] >= MIN_SIZE:   # 过滤边缘噪点
                items.append(box)
    return items


def fit(img, size, pad_ratio=0.06):
    w, h = img.size
    inner = int(size * (1 - 2 * pad_ratio))
    s = inner / max(w, h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    im = img.resize((nw, nh), Image.LANCZOS)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    canvas.paste(im, ((size - nw) // 2, (size - nh) // 2), im)
    return canvas


def main():
    manifest = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    default_dir = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path(".")   # 从项目根目录运行
    for job in manifest:
        src = pathlib.Path(job["src"])
        out_dir = pathlib.Path(job.get("dir", ".")) if "dir" in job else default_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        if job.get("bg"):
            im = Image.open(src).convert("RGB")
            w, h = im.size
            im = im.crop((0, 0, w, int(h * 0.94)))           # 裁掉底部水印
            tw = job["size"]
            im = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
            if job.get("colors"):                      # 大图压成索引色 PNG，体积能小一半以上
                im = im.quantize(colors=job["colors"], method=Image.Quantize.FASTOCTREE,
                                 dither=Image.Dither.FLOYDSTEINBERG).convert("RGB")
            dst = out_dir / (job["out"][0] + ".png")
            im.save(dst, optimize=True)
            print(f"{dst.name}: {im.size}  {dst.stat().st_size // 1024} KB")
            continue
        img, k = key_out(src)
        boxes = split_items(img)
        names = job["out"]
        if len(boxes) != len(names):
            print(f"[!] {src.name}: 切出 {len(boxes)} 个物件，清单要求 {len(names)} 个 → {boxes}")
            continue
        for name, (x0, y0, x1, y1) in zip(names, boxes):   # 已按"从上到下、从左到右"排序
            piece = img.crop((x0, y0, x1, y1))
            dst = out_dir / (name + ".png")
            fit(piece, job.get("size", 256)).save(dst, optimize=True)
        print(f"{src.name}: 底色 {tuple(int(v) for v in k)}，切出 {len(boxes)} 个 → {names[0]} 等")


if __name__ == "__main__":
    main()
