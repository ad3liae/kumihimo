"""Task 112: the textbook's photo at the head of p.38 (桃 and からし) and a drawing of a solve, read by the same code: a round over the width, the stripes' slopes in S and Z.

    .build/task075/venv/bin/python Scripts/task112/shots.py photo
    .build/task075/venv/bin/python Scripts/task112/shots.py solve [NAME]        # the shortest silk solve, or .build/task112/runs/NAME.npz

The scan (600 dpi, .build/task112/photo/t-002.jpg) stays out of git. The cord lies across the page, its tied end at the right.

- **The outline**: where the colour is more than a pale ground's (`COLOURED`), a column at a time, smoothed over a width; only right of the yellow disc (x > `CLEAR`) is the width read, the middle line is
  carried on to the left by the colours' own edge there.
- **The stripe**: からし is +1, 桃 -1: (G - B) / (R + G + B) between the two colours' middles. Read in the inner `INNER` of the width.
- **A round**: the shift along the cord at which the strip is most like itself. S and Z are mirror images, so half a round is none.
- **The turnings** (`turnings`): the columns where 0.8 widths either side are each other's mirror image; a stretch between two of them is one half of a round, S or Z.
- **The slopes** (`lean`): in the middle of a stretch, rows v apart are shifted along the cord until they are most alike; tan of the slope = shift over v, falling to the right positive with the cord
  stood up, 天 above. S is under 90 deg, Z over it. A row at v lies asin(2 v / w) round a round cord, so the reading is some degrees steeper than on the unrolled surface: the app's uniform S,
  47 deg there, reads 52 here. The photo and the drawings are read alike.
- **p.39's two** are tied in a loop: `curved` lays them straight first.
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import one  # noqa: E402

SCAN = os.path.join(one.BUILD, "photo", "t-002.jpg")
ROWS, END = (690, 1000), 2930            # px of the scan: the cord's rows, the tie's beginning
CLEAR = 1010                            # right of the yellow disc
COLOURED = 0.10
INNER = 0.30                            # of the width, either side of the middle
KARASHI, MOMO = 0.073, 0.005           # (G - B) / (R + G + B) of the two, read off the photo (`photo`: the two heaps of its histogram)
OUT = 120                               # px a width in the straightened strips


def index(rgb: np.ndarray) -> np.ndarray:
    v = np.asarray(rgb, dtype=float)
    return (v[..., 1] - v[..., 2]) / np.maximum(v.sum(axis=-1), 1.0)


def photo_strip() -> tuple[np.ndarray, float, dict]:
    """(the cord straightened, OUT px a width, twice as high as it is wide; the width in px of the scan; what was read)."""
    im = np.asarray(Image.open(SCAN).convert("RGB"), dtype=float)[ROWS[0]:ROWS[1], :END]
    soft = gaussian_filter(im, (2.0, 2.0, 0.0))
    top, low = soft.max(axis=2), soft.min(axis=2)
    sat = (top - low) / np.maximum(top, 1.0)
    on = sat > COLOURED
    xs = np.arange(CLEAR, END - 10)
    edge = np.array([[np.flatnonzero(on[:, x])[0], np.flatnonzero(on[:, x])[-1]] for x in xs], dtype=float)
    wide = np.median(edge[:, 1] - edge[:, 0] + 1.0)
    mid = edge.mean(axis=1)
    keep = np.abs(edge[:, 1] - edge[:, 0] + 1.0 - wide) < 0.2 * wide
    # the disc hides the outline at the left: there the middle is the line of the pink and mustard's own darkness; a parabola through both stretches
    c = np.polyfit(xs[keep], mid[keep], 2)
    left = []
    for x in range(30, CLEAR, 10):
        col = soft[:, x - 5:x + 5].mean(axis=1)
        rows = np.arange(len(col))
        pink = np.clip(0.05 - (col[:, 1] - col[:, 2]) / col.sum(axis=1), 0.0, None) * (col[:, 0] - col[:, 1] > 15.0)
        if pink.sum() > 0.2:
            left.append((x, float((pink * rows).sum() / pink.sum())))
    left = np.array(left)
    both = np.polyfit(np.concatenate([xs[keep], left[:, 0]]), np.concatenate([mid[keep], left[:, 1]]), 4, w=np.concatenate([np.full(keep.sum(), 1.0), np.full(len(left), 1.0)]))
    line = np.polyval(both, np.arange(END))
    k = wide / OUT
    at = np.arange(0.0, END - 12.0, k)
    v = (np.arange(2 * OUT) - OUT + 0.5) * k
    cen, way = np.interp(at, np.arange(END), line), np.interp(at, np.arange(END), np.gradient(line))
    n = np.hypot(1.0, way)
    yy, xx = cen + v[:, None] / n, at - v[:, None] * way / n
    out = np.stack([map_coordinates(im[..., j], [yy, xx], order=1, mode="nearest") for j in range(3)], axis=-1)
    spread = np.percentile(edge[keep][:, 1] - edge[keep][:, 0] + 1.0, (10, 90))
    return out, float(wide), dict(spread=spread, columns=int(keep.sum()), bend=c, at=xs[keep] / k, size=(edge[:, 1] - edge[:, 0] + 1.0)[keep] / wide, fit=float(np.abs(np.polyval(both, xs[keep]) - mid[keep]).max()))


# p.39's two, tied in a loop: (corner of the cut in the scan, size, what tells the colours apart and its two middles, points along the cord's middle by eye at twice the scan)
SCAN39 = os.path.join(one.BUILD, "photo", "t-003.jpg")
P39 = {
    "p.39 右（紫と黄・黄緑）": ((2346, 4273), (758, 753), "G-B", [(820, 755), (960, 742), (1100, 690), (1210, 610), (1265, 490), (1260, 360), (1190, 250), (1060, 175), (960, 175), (850, 225), (760, 320), (715, 430),
                                                                  (710, 560), (745, 700), (790, 820), (880, 950), (1000, 1060), (1120, 1140), (1230, 1250), (1330, 1330), (1400, 1385)]),
    "p.39 左（白と赤・桃）の輪": ((369, 4273), (748, 753), "sat", [(430, 560), (390, 650), (380, 750), (430, 850), (520, 940), (640, 1005), (780, 1020), (920, 995)]),
}


def curved(name: str) -> tuple[np.ndarray, np.ndarray, float]:
    """(the stripe, the straightened picture OUT px a width, the width in px of the scan) of a cord that lies in a bow: its middle found from the outline across the line laid by eye, twice."""
    (x0, y0), (w, h), kind, pts = P39[name]
    im = np.asarray(Image.open(SCAN39).convert("RGB"), dtype=float)[y0:y0 + h, x0:x0 + w]
    soft = gaussian_filter(im, (1.5, 1.5, 0.0))
    pts = np.array(pts, dtype=float) / 2.0
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    cs = CubicSpline(u, pts)
    at = np.arange(0.0, u[-1], 0.5)
    mid = cs(at)
    ground = np.median(im.reshape(-1, 3), axis=0)
    across = np.arange(-45.0, 45.5, 0.5)
    for _ in range(3):
        t = gaussian_filter1d(np.gradient(mid, axis=0), 20.0, axis=0, mode="nearest")
        t /= np.linalg.norm(t, axis=1)[:, None]
        n = np.column_stack([-t[:, 1], t[:, 0]])                         # to the right of the way on the page, that is down when the cord runs to the right
        q = mid[:, None] + across[None, :, None] * n[:, None]
        v = np.stack([map_coordinates(soft[..., j], [q[..., 1], q[..., 0]], order=1, mode="nearest") for j in range(3)], axis=-1)
        sat = (v.max(axis=2) - v.min(axis=2)) / np.maximum(v.max(axis=2), 1.0)
        on = (sat > 0.16) | (v.sum(axis=2) < ground.sum() - (150.0 if kind == "G-B" else 60.0))
        c = len(across) // 2
        low, high = np.empty(len(mid)), np.empty(len(mid))
        for k in range(len(mid)):
            off = ~on[k]
            up, down = np.flatnonzero(off[c:]), np.flatnonzero(off[:c])
            high[k] = across[c + up[0]] if len(up) else np.nan
            low[k] = across[down[-1]] if len(down) else np.nan
        size = high - low
        wide = float(np.nanmedian(size))
        good = np.abs(size - wide) < 0.2 * wide
        shift = np.interp(at, at[good], 0.5 * (low + high)[good])
        mid = mid + gaussian_filter1d(shift, 40.0, mode="nearest")[:, None] * n
    t = gaussian_filter1d(np.gradient(mid, axis=0), 20.0, axis=0, mode="nearest")
    u = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))])
    t /= np.linalg.norm(t, axis=1)[:, None]
    n = np.column_stack([-t[:, 1], t[:, 0]])
    k = wide / OUT
    along = np.arange(0.0, u[-1], k)
    m, nn = (np.stack([np.interp(along, u, z[:, j]) for j in range(2)], axis=1) for z in (mid, n))
    v = (np.arange(2 * OUT) - OUT + 0.5) * k
    q = m[None] + v[:, None, None] * nn[None]
    strip = np.stack([map_coordinates(im[..., j], [q[..., 1], q[..., 0]], order=1, mode="nearest") for j in range(3)], axis=-1)
    few = gaussian_filter(strip, (4.0, 4.0, 0.0))[OUT - int(INNER * OUT):OUT + int(INNER * OUT)]
    s = index(few) if kind == "G-B" else (few.max(axis=2) - few.min(axis=2)) / np.maximum(few.max(axis=2), 1.0)
    lo, hi = np.percentile(s, (15, 85))
    return np.clip((s - 0.5 * (lo + hi)) / (0.5 * (hi - lo)), -1.0, 1.0), strip, wide


def turnings(s: np.ndarray, reach: float = 0.8) -> np.ndarray:
    """The columns (px) where the stripe turns back: where `reach` widths either side are most like each other's mirror image. Bands that run through have none over TURNED."""
    r = int(reach * OUT)
    like = np.full(s.shape[1], -1.0)
    for c in range(r, s.shape[1] - r):
        w = s[:, c - r:c + r] - s[:, c - r:c + r].mean()
        like[c] = float((w * w[:, ::-1]).sum() / (w * w).sum())
    like = gaussian_filter1d(like, 3.0)
    out: list[int] = []
    for c in np.argsort(-like):
        if like[c] < TURNED:
            break
        if all(abs(c - d) > 1.2 * OUT for d in out):
            out.append(int(c))
    return np.sort(np.array(out))


TURNED = 0.45


def halves_of(s: np.ndarray, label: str) -> None:
    """Every stretch between two turnings: its length in widths, the stripe's slope in its middle 60%."""
    at = turnings(s)
    rows = []
    for a, b in zip(at[:-1], at[1:]):
        deg, like = lean(s, a + 0.2 * (b - a), b - 0.2 * (b - a))
        rows.append(((b - a) / OUT, deg, like))
    print(f"{label}: 折り返し {len(at)} か所（{'、'.join(f'{v / OUT:.1f}' for v in at)} 幅）。間ごとの 長さ（幅）・帯: " + "、".join(f"{w:.2f}・{d:.0f}°（{k:.2f}）" for w, d, k in rows))


def p39() -> None:
    for k, name in enumerate(P39):
        s, strip, wide = curved(name)
        print(f"{name}: 幅 {wide:.1f} px、長さ {s.shape[1] / OUT:.1f} 幅、自分に一番似るずらし {round_of(s)[0]:.2f} 幅（重なり {round_of(s)[1]:.2f}）")
        halves_of(s, "  " + name)
        Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8)).save(os.path.join(one.BUILD, "peek", f"photo39-{k}.png"))


def stripe(strip: np.ndarray) -> np.ndarray:
    """+1 からし, -1 桃 on the inner rows; (rows, columns)."""
    h = strip.shape[0] // 2
    r = int(round(INNER * OUT))
    v = index(gaussian_filter(strip, (2.0, 2.0, 0.0)))[h - r:h + r]
    return np.clip((v - 0.5 * (KARASHI + MOMO)) / (0.5 * (KARASHI - MOMO)), -1.0, 1.0)


def alike(s: np.ndarray, shift: np.ndarray) -> np.ndarray:
    s = s - s.mean()
    out = []
    for d in shift:
        a, b = s[:, :s.shape[1] - d], s[:, d:]
        out.append(float((a * b).sum() / math.sqrt((a * a).sum() * (b * b).sum())))
    return np.array(out)


def top_of(y: np.ndarray, i: int) -> float:
    if 0 < i < len(y) - 1:
        a, b, c = y[i - 1:i + 2]
        return i + 0.5 * (a - c) / (a - 2.0 * b + c)
    return float(i)


def round_of(s: np.ndarray) -> tuple[float, float, np.ndarray]:
    """(a round in widths, the likeness there, the likeness at every shift of 1 px)."""
    shift = np.arange(0, min(int(9 * OUT), s.shape[1] - 2 * OUT))
    y = gaussian_filter1d(alike(s, shift), 2.0)
    lo = int(2.6 * OUT)
    peaks = [i for i in range(lo, min(len(y) - 1, int(6.5 * OUT))) if y[i] > y[i - 1] and y[i] >= y[i + 1]]
    best = max(peaks, key=lambda i: y[i])
    return top_of(y, best) / OUT, float(y[best]), y


def folded(s: np.ndarray, period: float) -> tuple[np.ndarray, float]:
    """The strip laid on itself round after round: (rows, a round), with the rounds' own share in it."""
    n = int(round(period * OUT))
    at = np.arange(s.shape[1])
    ph = (at / (period * OUT)) % 1.0
    k = np.minimum((ph * n).astype(int), n - 1)
    out = np.stack([np.bincount(k, weights=row, minlength=n) / np.maximum(np.bincount(k, minlength=n), 1) for row in s])
    return out, float(out.var() / s.var())


def lean(s: np.ndarray, x0: float, x1: float) -> tuple[float, float]:
    """(the slope in deg, the likeness) of the stripe between x0 and x1 (px): rows compared with the ones v below at every shift, over all pairs of rows."""
    rows = s.shape[0]
    a, b = int(round(x0)), int(round(x1))
    top = (-2.0, 0.0)
    reach = int(0.9 * OUT)
    for deg in np.arange(20.0, 160.5, 1.0):
        if abs(deg - 90.0) < 0.5:
            continue
        t = math.tan(math.radians(deg))
        num = da = db = 0.0
        for dv in (12, 18, 24, 30):
            dx = int(round(-dv * t))
            if abs(dx) > reach:
                continue
            p, q = max(a, a - dx, 0), min(b, b - dx, s.shape[1] - max(dx, 0))
            if q - p < 12:
                continue
            u, w = s[:rows - dv, p:q], s[dv:, p + dx:q + dx]
            num += float((u * w).sum())
            da += float((u * u).sum())
            db += float((w * w).sum())
        if da > 0.0 and db > 0.0 and num / math.sqrt(da * db) > top[0]:
            top = (num / math.sqrt(da * db), float(deg))
    return top[1], top[0]


def read(strip: np.ndarray, label: str, rounds: float | None = None, s: np.ndarray | None = None) -> dict:
    s = stripe(strip) if s is None else s
    period, like, curve = round_of(s)
    period = rounds or period
    fold, share = folded(s, period)
    n = fold.shape[1]
    three = np.concatenate([fold] * 3, axis=1)
    # where the stripe turns back: the fold is most like its own mirror image about those two columns
    size = []
    for c in range(n):
        r = int(0.22 * n)
        w = three[:, n + c - r:n + c + r]
        size.append(float((w * w[:, ::-1]).sum() / (w * w).sum()))
    size = gaussian_filter1d(np.array(size), 2.0, mode="wrap")
    c0 = int(size.argmax())
    far = (np.arange(n) - c0 + n // 2) % n - n // 2
    rest = np.where(np.abs(far) > 0.3 * n, size, -2.0)
    c1 = int(rest.argmax())
    lo, hi = sorted((c0, c1))
    parts = []
    for a, b in ((lo, hi), (hi, lo + n)):
        cut = 0.22 * (b - a)
        parts.append((lean(three, n + a + cut, n + b - cut), b - a))
    print(f"{label}: 1 工程 ÷ 幅 {period:.2f}（重なり {like:.2f}）、{s.shape[1] / OUT / period:.1f} 工程ぶん、折り重ねた縞が残す割合 {share:.2f}、折り返しの列 {lo / n:.2f}・{hi / n:.2f} 工程（鏡映しの似かた "
          f"{size[lo]:.2f}・{size[hi]:.2f}）、間の帯 " + "、".join(f"{p[0]:.0f}°（似かた {p[1]:.2f}、長さ {w / n:.2f} 工程）" for p, w in parts))
    return dict(period=period, like=like, curve=curve, fold=fold, turns=(lo / n, hi / n), slopes=[p[0] for p, _ in parts], share=share, stripe=s)


def colours(strip: np.ndarray) -> None:
    h = strip.shape[0] // 2
    v = index(gaussian_filter(strip, (3.0, 3.0, 0.0)))[h - 30:h + 30].ravel()
    count, edge = np.histogram(v, bins=40, range=(-0.06, 0.2))
    print("色の指標 (G−B)÷(R+G+B) の分布: " + " ".join(f"{0.5 * (a + b):.3f}:{c}" for a, b, c in zip(edge[:-1], edge[1:], count)))


def swelling(at: np.ndarray, size: np.ndarray, s: np.ndarray, label: str) -> None:
    """The outline's width (over its median) by how far the column is from a turning of the stripe, in shares of the stretch between two turnings."""
    t = turnings(s).astype(float)
    inside = (at > t[0]) & (at < t[-1])
    at, size = at[inside], size[inside]
    i = np.searchsorted(t, at) - 1
    u = (at - t[i]) / (t[i + 1] - t[i])
    d = np.minimum(u, 1.0 - u)
    each = [[float(np.median(size[(i == k) & (d >= a) & (d < b)])) for a, b in ((0.0, 0.17), (0.33, 0.5))] for k in np.unique(i) if ((i == k) & (d < 0.17)).sum() > 5 and ((i == k) & (d >= 0.33)).sum() > 5]
    e = np.array(each)
    diff = e[:, 0] - e[:, 1]
    print(f"{label}: 輪郭の幅 ÷ 全体の中央値: 折り返しのそば（間の 1/6 以内） {e[:, 0].mean():.3f}、間の真ん中 {e[:, 1].mean():.3f}、差 {diff.mean():+.3f} ± {diff.std(ddof=1) / math.sqrt(len(diff)):.3f}（{len(diff)} 間）")


def photo() -> dict:
    strip, wide, got = photo_strip()
    print(f"p.38 見出し: 幅 {wide:.1f} px（{got['columns']} 列の中央、10〜90% {got['spread'][0]:.0f}〜{got['spread'][1]:.0f}）、芯の線の当てはめの最大のずれ {got['fit']:.1f} px")
    colours(strip)
    r = read(strip, "写真 p.38")
    halves_of(r["stripe"], "  写真 p.38")
    swelling(got["at"], got["size"], r["stripe"], "  写真 p.38")
    cols = strip.shape[1]
    for a, b in ((0.0, 0.5), (0.5, 1.0), (CLEAR / END, 1.0)):
        read(strip[:, int(a * cols):int(b * cols)], f"  そのうち {a:.2f}〜{b:.2f}")
    Image.fromarray(np.clip(strip, 0, 255).astype(np.uint8)).save(os.path.join(one.BUILD, "peek", "photo-strip.png"))
    return r


if __name__ == "__main__":
    np.seterr(all="ignore")
    os.makedirs(os.path.join(one.BUILD, "peek"), exist_ok=True)
    if sys.argv[1] == "photo":
        photo()
        p39()
    else:
        import sheet
        sheet.read_solve(sys.argv[2] if len(sys.argv) > 2 else "")
