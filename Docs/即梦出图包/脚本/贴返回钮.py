# -*- coding: utf-8 -*-
"""给全屏页统一贴返回钮素材。

用法: python -I 贴返回钮.py <图片路径...>
规则（见 00_使用说明 8.5/九）: 通用素材_返回钮.png, 140px,
x=70, 按钮底边距标题栏底板下缘 40px。底板下缘自动检测（x 0.24-0.30W 条带）。
"""
import sys, os
import cv2
import numpy as np

ASSET = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '通用素材_返回钮.png')
D = 140


def imread_cn(p):
    return cv2.imdecode(np.fromfile(p, dtype=np.uint8), cv2.IMREAD_COLOR)


def main():
    a = imread_cn(ASSET).astype(np.float32)  # 素材存的是 alpha 图, 这里直接当钮用
    # 素材文件是 alpha 蒙版图; 钮本体从 A4 标准渲染取
    src = imread_cn(os.path.join(os.path.dirname(ASSET), '批次1_核心循环8张', 'A4_背包.jpg'))
    asset = cv2.resize(src[137 - 81:137 + 81, 152 - 81:152 + 81].astype(np.float32), (D, D), interpolation=cv2.INTER_AREA)
    alpha = np.zeros((D, D), np.float32)
    cv2.circle(alpha, (D // 2, D // 2), D // 2 - 1, 1.0, -1)
    alpha = cv2.GaussianBlur(alpha, (5, 5), 1.2)

    for path in sys.argv[1:]:
        im = imread_cn(path)
        if im is None:
            print('read fail:', path)
            continue
        h, w = im.shape[:2]
        hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
        S, V = hsv[..., 1], hsv[..., 2]
        plate_bot = None
        for y in range(int(h * 0.02), int(h * 0.18)):
            s = S[y, int(w * 0.24):int(w * 0.30)].astype(int)
            v = V[y, int(w * 0.24):int(w * 0.30)].astype(int)
            if ((s < 70) & (v > 185)).mean() < 0.55:
                plate_bot = y
                break
        if plate_bot is None:
            print(os.path.basename(path), 'plate bottom not found, skip')
            continue
        x0, y0 = 70, plate_bot - 40 - D
        roi = im[y0:y0 + D, x0:x0 + D].astype(np.float32)
        a3 = alpha[..., None]
        im[y0:y0 + D, x0:x0 + D] = (roi * (1 - a3) + asset * a3).astype(np.uint8)
        ok, buf = cv2.imencode('.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 95])
        assert ok
        buf.tofile(path)
        print(os.path.basename(path), 'btn pasted, plate_bot=%d' % plate_bot)


if __name__ == '__main__':
    main()
