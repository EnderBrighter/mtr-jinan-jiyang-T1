"""Original SFY08 artwork redrawn from photographs, in train coordinates."""

import numpy as np
from PIL import Image, ImageDraw

TRAIN_LENGTH = 36.0
SILVER = (214, 219, 222)
BLACK_BELT = (34, 38, 45)
BLUE = (23, 57, 153)
CYAN = (8, 163, 190)
GOLD = (208, 154, 64)


def curve(x, xs, ys):
    """Smooth interpolation with flat tangents at local extrema."""
    xs, ys = np.asarray(xs), np.asarray(ys)
    slopes = np.diff(ys) / np.diff(xs)
    tangents = np.zeros(len(xs))
    tangents[0], tangents[-1] = slopes[0], slopes[-1]
    for i, (left, right) in enumerate(zip(slopes, slopes[1:]), start=1):
        if left * right > 0:
            tangents[i] = 2 * left * right / (left + right)
    x = np.clip(x, xs[0], xs[-1])
    i = np.maximum(0, np.searchsorted(xs, x, side='right').clip(max=len(xs) - 1) - 1)
    dx = xs[i + 1] - xs[i]
    t = (x - xs[i]) / dx
    return ((2*t**3 - 3*t**2 + 1)*ys[i] + (t**3 - 2*t**2 + t)*dx*tangents[i]
            + (-2*t**3 + 3*t**2)*ys[i + 1] + (t**3 - t**2)*dx*tangents[i + 1])


def paint_at_height(s, y):
    """Sample one continuous, symmetric livery including the wheel-side apron."""
    u = np.minimum(s, TRAIN_LENGTH - s)
    shape = np.broadcast_shapes(np.shape(u), np.shape(y))
    rgb = np.empty((*shape, 3), dtype=np.uint8)
    rgb[:] = SILVER
    rgb[(y >= 1.155) & (y <= 2.73)] = BLACK_BELT
    outer = curve(u, [0, 2.5, 5.2, 8.2, 10.3, 12, 13.5],
                   [1.50, 1.68, 2.40, 2.77, 2.73, 2.54, 2.40])
    # The cab starts with a cyan wedge. The cobalt field above the arch
    # progressively takes over from that wedge until the first joint.
    diagonal = curve(u, [0, 2.6, 4.4, 6.7, 9], [3.70, 2.18, 2.49, 3.18, 3.48])
    outer_zone = u <= 12.0
    rgb[outer_zone & (y >= outer)] = BLUE
    rgb[outer_zone & (y >= np.maximum(diagonal, outer))] = CYAN
    rgb[outer_zone & (y >= outer - .13) & (y < outer)] = CYAN
    gold_in = np.clip((u - 9.25) / .7, 0, 1)
    rgb[outer_zone & (y >= outer - .13 - .022*gold_in) & (y < outer - .13)] = GOLD
    # In the centre module the stripe runs below the windows. Silver roof
    # fairings are left visible above the trough between the articulation ends.
    trough = curve(u, [12, 13.4, 15.1, 18.0], [2.80, 1.75, 1.17, 1.07])
    middle = u > 12.0
    rgb[middle & (y >= trough + .047) & (y < 2.74)] = BLACK_BELT
    rgb[middle & (y <= trough + .020) & (y > trough - .13)] = CYAN
    rgb[middle & (y <= trough - .13) & (y > trough - .32)] = BLUE
    rgb[middle & (y <= trough - .32) & (y > trough - .47)] = CYAN
    rgb[middle & (y <= trough + .047) & (y > trough + .020)] = GOLD
    tip = np.maximum(0, 1-(u-12.0)/2.45)
    rgb[middle & (y <= trough + tip*.74) & (y > trough+.047)] = CYAN
    rgb[y < .207] = (37, 42, 48)
    return rgb


def draw_train_side(atlas):
    # Supersample the stripe edges, without any shading baked from photos.
    sx = np.linspace(0, TRAIN_LENGTH, 8192)[None, :]
    sy = np.linspace(3.35, 0, 1536)[:, None]
    pix = paint_at_height(sx, np.broadcast_to(sy, (1536, 8192)))
    side = Image.fromarray(pix, 'RGB').resize((4096, 768), Image.Resampling.BOX)
    atlas.paste(side, (0, 256))


def draw_cheek_base(atlas, point):
    """Use the same longitudinal coordinates under the cab window paint."""
    t, y = np.meshgrid(np.linspace(0, 1, 841), np.linspace(3.25, .16, 482))
    global_s, physical_y = point(t, y)
    side = paint_at_height(global_s, physical_y)
    atlas.paste(Image.fromarray(side, 'RGB'), (1200, 1555))


def smooth_outline(points, segments=6):
    """Sample a closed rounded outline from ordered styling control points."""
    points = np.asarray(points, dtype=float)
    segments_out = []
    for i in range(len(points)):
        a, b, c, d = (points[k % len(points)] for k in [i-1, i, i+1, i+2])
        for t in np.arange(segments) / segments:
            segments_out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)))
    return segments_out
