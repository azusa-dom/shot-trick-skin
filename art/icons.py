"""App and folder icons -> ../macos/icons/*.png. _app.png (its outline) and _folder.png come from `icon get`."""
import cv2, numpy as np
from scipy import ndimage as nd
from PIL import Image, ImageChops, ImageDraw
import frames

out = frames.root / "macos/icons"
N = 1024

def sticker(n, scale, holes=(), box=None, edge=9):
    im = frames.load(n)
    x0, y0, x1, y1 = box or (0, 0, im.shape[1], im.shape[0])
    im = cv2.copyMakeBorder(im[y0:y1, x0:x1], 20, 0, 20, 20, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    rgb, a = frames.cut(im, scale, [(x - x0 + 20, y - y0 + 20) for x, y in holes])
    rim = np.clip(edge + 0.5 - nd.distance_transform_edt(a < 0.5), 0, 1)
    k = a[..., None]
    c = rgb * k + np.array([255, 240, 244]) * (1 - k)
    return Image.fromarray(np.dstack([c, np.maximum(rim, a) * 255]).round().astype("uint8")), lambda x, y: (round((x - x0 + 20) * scale), round((y - y0 + 20) * scale))

def app(name, n, bg, centre, span, holes=()):
    """Flat tile in the system's own icon outline; `span` source pixels fill the tile's width."""
    mask = Image.open(out / "_app.png").getchannel("A").point(lambda v: 255 if v > 250 else round(v * v / 255))
    l, t, r, b = mask.point(lambda v: 255 * (v > 128)).getbbox()
    im, at = sticker(n, (r - l) / span, holes)
    x, y = at(*centre)
    tile = Image.new("RGBA", (N, N), bg)
    tile.paste(im, (N // 2 - x, N // 2 - y), im)
    tile.putalpha(mask)
    tile.save(out / f"{name}.png")

FRONT = 0.182  # where the folder's front panel starts, as a share of the folder's height

def folder(name, n, top, belt, holes=(), box=None):
    """She climbs out of the pink folder: horns to elbows show above the front panel."""
    f = Image.open(out / "_folder.png").convert("RGBA")
    f = f.crop(f.getchannel("A").point(lambda v: 255 * (v > 128)).getbbox())
    w = 900
    f = f.resize((w, round(f.height * w / f.width)), Image.LANCZOS)
    x0, y0, lip = (N - w) // 2, N - 50 - f.height, round(f.height * FRONT)
    # back panel: the tab's colour all the way down
    back = Image.new("RGBA", f.size, f.getpixel((w // 4, lip // 2)))
    back.paste(f.crop((0, 0, w, lip - 4)), (0, 0))
    back.putalpha(f.getchannel("A"))
    # front panel: shortened in its flat middle, so the corners keep their shape
    drop, r = 190, 70
    front = f.crop((0, lip, w, f.height))
    # the panel's top corners show the tab colour in the system icon; clip them to a clean round corner
    m = Image.new("L", (w * 2, front.height * 2)); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, front.height * 3), 2 * 58, 255)
    front.putalpha(ImageChops.multiply(front.getchannel("A"), m.resize(front.size, Image.LANCZOS)))
    h = front.height - drop
    short = Image.new("RGBA", (w, h))
    short.paste(front.crop((0, 0, w, r)), (0, 0))
    short.paste(front.crop((0, r, w, front.height - r)).resize((w, h - 2 * r), Image.LANCZOS), (0, r))
    short.paste(front.crop((0, front.height - r, w, front.height)), (0, h - r))
    cut = y0 + lip + drop
    show = 0.6 * (belt - top)
    scale = (cut - 24) / show
    for _ in range(2):  # second pass: narrowed so that ears and hands stay inside the folder
        im, at = sticker(n, scale, holes, box, 9)
        ty = at(0, top)[1]
        l, _, r2, _ = im.getchannel("A").crop((0, 0, im.width, round(ty + show * scale))).getbbox()
        scale *= min(1, (w - 16) / (r2 - l))
    girl = Image.new("RGBA", (N, N))
    girl.paste(im, (N // 2 - (l + r2) // 2, round(cut - show * scale) - ty), im)
    girl.paste((0, 0, 0, 0), (0, cut + r, N, N))
    for side in ((0, cut, x0, N), (x0 + w, cut, N, N)):
        girl.paste((0, 0, 0, 0), side)
    o = Image.new("RGBA", (N, N))
    o.paste(back, (x0, y0), back)
    o.alpha_composite(girl)
    o.alpha_composite(short, (x0, cut))
    o.save(out / f"{name}.png")

HOLE = [(370, 416)]
app("claude", 14, "#FF7CA2", (706, 225), 430)
app("antigravity", 17, "#FFE1E9", (530, 312), 590, HOLE)
app("antigravity-ide", 17, "#120B0E", (530, 312), 590, HOLE)
folder("downloads", 14, 38, 606)
folder("desktop", 16, 97, 1145, box=(65, 0, 1375, 1440))
folder("documents", 11, 28, 640)
folder("pictures", 10, 28, 625)
folder("music", 15, 152, 1166, [(357, 643), (378, 738)])
folder("movies", 18, 57, 577)
