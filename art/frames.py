"""Cut every pose out of the source art, normalise head size and belt line, add a blush sticker edge.
Run with the shot-trick-art venv: python frames.py  ->  ../plugin/frames/*.webp + bg.webp"""
from pathlib import Path
import cv2, numpy as np
from scipy import ndimage as nd
from PIL import Image

root = Path(__file__).parent.parent
W, H, BELT, TALL = 728, 440, 396, 340  # canvas, belt-cross line, horn-to-belt height (2x pixels)
EDGE = 5

# name: (file, panel x0 y0 x1 y1 or None, horn-top y, belt-cross x, belt-cross y) in source pixels
STAND = {
    "smile":   (5, (53, 36, 712, 397), 40, 386, 328),
    "raise":   (5, (728, 32, 1387, 397), 36, 1050, 317),
    "offer":   (5, (53, 413, 487, 757), 421, 269, 685),
    "toast":   (15, None, 152, 718, 1166),
    "laugh":   (16, None, 97, 707, 1145),
    "drunk":   (17, None, 54, 622, 609),
    "drink":   (18, None, 57, 638, 577),
    "pinch":   (10, None, 28, 626, 625),
    "wink":    (11, None, 28, 650, 640),
    "bang":    (4, (503, 53, 937, 397), 60, 707, 357),
    "fluster": (4, (953, 53, 1387, 397), 60, 1155, 357),
    "stand":   (4, (503, 413, 937, 757), 425, 717, 674),
    "chin":    (4, (53, 413, 487, 757), 432, 250, 690),
    "spill":   (12, None, 72, 640, 590),
    "queasy":  (13, None, 57, 647, 591),
    "hold":    (2, (503, 143, 937, 660), 180, 728, 538),
    "dizzy":   (14, None, 38, 607, 606),
    "swirl":   (3, (53, 406, 484, 722), 454, 266, 673),
    "wince":   (3, (504, 420, 936, 736), 440, 714, 677),
    "shock":   (1, (53, 67, 484, 382), 107, 264, 315),
    "reel":    (1, (504, 81, 936, 397), 136, 721, 336),
}
# poses with no belt: same scale as their sheet, panel floor on the canvas floor
FLOOR = {
    "fall":  (1, (956, 95, 1387, 411), 208),
    "legs1": (1, (53, 406, 455, 722), 208),
    "legs2": (1, (504, 420, 936, 736), 208),
    "nod1":  (3, (53, 67, 484, 382), 250),
    "nod2":  (3, (504, 81, 936, 397), 250),
    "sleep": (3, (956, 95, 1387, 411), 250),
}

# white pockets closed off by an arm or an ear (source pixels)
HOLES = {"drunk": [(370, 416)], "toast": [(357, 643), (378, 738)]}
OVERFLOW = {"smile", "raise"}  # horns poke out of the panel over the sheet's dark frame, panel top is y=53

def load(n):
    return cv2.imread(str(root / f"source/{n}.jpg"))

def cut(im, scale, holes=(), strip=0):
    """RGB + alpha of the figure: white reachable from the border is background, and so are `holes`.
    The top `strip` source rows sit on the sheet's dark frame: flat there means background."""
    im = cv2.resize(im, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LANCZOS4)
    f = im.astype(int)
    bg = (f.min(2) > 240) & (np.ptp(f, 2) < 11)
    k = round(strip * scale)
    if k:
        frame = np.median(f[: max(2, k // 2)].reshape(-1, 3), 0)
        bg[:k] = np.abs(f[:k] - frame).max(2) < 9
        bg[k - 2 : k + 3] |= ~nd.binary_erosion(~(bg[k + 4] | bg[k - 3]), iterations=1)  # the panel's edge line
    lab, _ = nd.label(bg)
    rim = np.r_[lab[0], lab[:, 0], lab[:, -1]]
    for x, y in holes:
        v = lab[int(y * scale), int(x * scale)]
        assert v, f"hole {x},{y} is not on white"
        rim = np.append(rim, v)
    out = nd.binary_dilation(np.isin(lab, np.unique(rim[rim > 0])), iterations=max(1, round(scale)))
    fg, n = nd.label(~out)
    size = nd.sum(~out, fg, range(n + 1))
    a = np.isin(fg, np.where(size > 0.004 * out.size)[0]) & (fg > 0)
    return im[:, :, ::-1], cv2.GaussianBlur(a.astype(np.float32), (0, 0), 0.8)

def place(rgb, a, dx, dy):
    """Paste on the canvas with (dx, dy) as the crop's top-left, then draw the sticker edge."""
    m = np.float32([[1, 0, dx], [0, 1, dy]])
    A = cv2.warpAffine(a, m, (W, H))
    C = cv2.warpAffine(rgb, m, (W, H), borderMode=cv2.BORDER_REPLICATE).astype(float)
    dist = nd.distance_transform_edt(A < 0.5)
    rim = np.clip(EDGE + 0.5 - dist, 0, 1)
    k = A[..., None]
    C = C * k + np.array([255, 221, 228]) * (1 - k)
    return Image.fromarray(np.dstack([C, np.maximum(rim, A) * 255]).round().astype("uint8"))

def main():
    dst = root / "plugin/frames"
    dst.mkdir(exist_ok=True)
    done = {}
    for name, (n, box, top, cx, cy) in STAND.items():
        im = load(n)
        if n == 16: box = (65, 0, 1375, 1440)  # black side bars
        x0, y0, x1, y1 = box or (0, 0, im.shape[1], im.shape[0])
        if box and n != 16: x0, x1, y1 = x0 + 3, x1 - 3, y1 - 3
        s = TALL / (cy - top)
        holes = [(x - x0, y - y0) for x, y in HOLES.get(name, [])]
        done[name] = place(*cut(im[y0:y1, x0:x1], s, holes, 53 - y0 if name in OVERFLOW else 0), W / 2 - (cx - x0) * s, BELT - (cy - y0) * s)
    for name, (n, (x0, y0, x1, y1), tall) in FLOOR.items():
        s = TALL / tall
        rgb, a = cut(load(n)[y0 + 3:y1 - 3, x0 + 3:x1 - 3], s)
        done[name] = place(rgb, a, W / 2 - rgb.shape[1] / 2, H - rgb.shape[0])
    for name, im in done.items():
        im.save(dst / f"{name}.webp", quality=88)
    bg = Image.open(root / "source/21.webp").convert("RGB")
    bg = bg.crop((36, 36, bg.width - 36, bg.height - 36))
    bg.save(root / "plugin/bg.webp", quality=90)
    # what lies behind text: still sharp, but nothing brighter than text can stand on
    a = np.asarray(bg).astype(float)
    lum = a @ [0.2126, 0.7152, 0.0722]
    dim = a * (40 * (1 - np.exp(-lum / 95)) / np.maximum(lum, 1))[..., None] + (22, 16, 19)
    Image.fromarray(dim.clip(0, 255).round().astype("uint8")).save(root / "plugin/bg-dim.webp", quality=90)
    # light mode, empty tab: finger guns on flat blush
    rgb, a = cut(load(11), 1.55)
    day = Image.new("RGB", (1984, 1116), (247, 217, 226))
    fig = Image.fromarray(np.dstack([rgb, a * 255]).round().astype("uint8"))
    day.paste(fig, ((day.width - fig.width) // 2, day.height - fig.height), fig)
    day.save(root / "plugin/bg-day.webp", quality=90)
    print(len(done), "frames", sum(f.stat().st_size for f in dst.iterdir()) // 1024, "KB; bg", (root / "plugin/bg.webp").stat().st_size // 1024, "KB")
    return done

if __name__ == "__main__":
    main()
