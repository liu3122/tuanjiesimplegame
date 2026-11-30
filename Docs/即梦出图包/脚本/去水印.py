# -*- coding: utf-8 -*-
"""去"Z.AI生成"右下角水印（通用版）。

用法: python -I 去水印.py <图片路径...或目录>
- 1584x2816 (9:16): 标准水印框 x1250-1575 y2675-2772
- 其他尺寸: 按 几何(右缘31px/底缘52px/宽0.176W) 换算
工艺: 中值差分检测笔画 -> TELEA inpaint 迭代 -> 背景行重建收尾
"""
import sys, os
import cv2
import numpy as np


def imread_cn(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def imwrite_cn(p, img):
    ok, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    assert ok
    buf.tofile(p)


def clean(path):
    im = imread_cn(path)
    if im is None:
        print('read fail:', path)
        return
    h, w = im.shape[:2]
    if (w, h) == (1584, 2816):
        x0, x1, y0, y1 = 1250, 1575, 2675, 2772
    else:
        sw = int(w * 0.176)
        x0, x1 = w - 31 - sw - 14, w - 31 + 14
        y0, y1 = h - 52 - int(sw / 3.77) - 14, h - 52 + 14
    for it in range(3):
        gray = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        med = cv2.medianBlur(gray[y0:y1, x0:x1], 25)
        diff = gray[y0:y1, x0:x1].astype(np.int16) - med.astype(np.int16)
        cand = np.uint8((np.abs(diff) > 4) * 255)
        n = int(cand.sum() / 255)
        if n < 60:
            break
        m = np.zeros((h, w), np.uint8)
        m[y0:y1, x0:x1] = cand
        m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=4)
        im = cv2.inpaint(im, m, 8, cv2.INPAINT_TELEA)
        roi = im[y0:y1, x0:x1]
        blur = cv2.GaussianBlur(roi, (9, 9), 2.0)
        mm = (m[y0:y1, x0:x1] > 0)
        roi[mm] = blur[mm]
    # 背景行重建收尾（无高饱和内容的行）
    rng = np.random.default_rng(7)
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
    for y in range(y0, min(y1, h)):
        row = im[y, x0:x1]
        s_row = hsv[y, x0:x1, 1]
        edges = np.concatenate([row[:35], row[-35:]])
        content = (s_row > 70).sum() > 30
        if not content and edges.std() < 14:
            fill = edges.mean(axis=0)
            noise = rng.normal(0, 1.8, (x1 - x0, 3))
            im[y, x0:x1] = np.clip(fill[None, :] + noise, 0, 255)
    imwrite_cn(path, im)
    print(os.path.basename(path), (w, h), 'cleaned')


if __name__ == '__main__':
    args = sys.argv[1:]
    files = []
    for a in args:
        if os.path.isdir(a):
            files += [os.path.join(a, f) for f in sorted(os.listdir(a)) if f.lower().endswith('.jpg')]
        else:
            files.append(a)
    for f in files:
        clean(f)
