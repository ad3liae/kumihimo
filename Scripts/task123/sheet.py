"""Task 123 追補1: 録画から取り出したコマ（`film_frames.swift`）を、時刻を添えて1枚に並べる。

    $P Scripts/task123/sheet.py <コマの場所> <はじめの秒> <刻みの秒> <書き出す.png>
        [--turn 度] [--crop 左 上 右 下] [--width 画素] [--across 枚]

--turn: コマを回す（反時計回りが正。iPad の横の録画は -90 で立つ）。
--crop: 回したあとの画面の幅・高さに対する割合で切る（既定は全部）。
"""
import argparse
import glob
import os

from PIL import Image, ImageDraw


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("frames")
    parser.add_argument("first", type=float)
    parser.add_argument("step", type=float)
    parser.add_argument("out")
    parser.add_argument("--turn", type=float, default=0)
    parser.add_argument("--crop", type=float, nargs=4, default=[0, 0, 1, 1])
    parser.add_argument("--width", type=int, default=440)
    parser.add_argument("--across", type=int, default=4)
    a = parser.parse_args()
    tiles = []
    for k, path in enumerate(sorted(glob.glob(os.path.join(a.frames, "v*.png")))):
        im = Image.open(path).convert("RGB")
        if a.turn:
            im = im.rotate(a.turn, expand=True)
        w, h = im.size
        left, top, right, bottom = a.crop
        im = im.crop((int(left * w), int(top * h), int(right * w), int(bottom * h)))
        im = im.resize((a.width, round(a.width * im.size[1] / im.size[0])))
        ImageDraw.Draw(im).text((5, 5), f"{a.first + a.step * k:.3f}s", fill=(255, 0, 0))
        tiles.append(im)
    if not tiles:
        raise SystemExit(f"{a.frames} にコマが無い")
    th = tiles[0].size[1]
    rows = (len(tiles) + a.across - 1) // a.across
    sheet = Image.new("RGB", (a.width * a.across, th * rows), "white")
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % a.across) * a.width, (i // a.across) * th))
    sheet.save(a.out)
    print(a.out, sheet.size, len(tiles), "コマ")


if __name__ == "__main__":
    main()
