"""Join painted, axis-aligned pedestrian lanes in campus coordinates (cm).

The shop floors and the quay already carry paint in their own meshes. Keep
that paint outside junctions, including arrows and markings. The campus owns
the new approaches and the small overlap areas where two stripes used to
continue through a crossing. Nothing here adds a floor or a collider.
"""
from itertools import combinations


def footprint(lane):
    (x, y), (u, v), width = lane
    if (x == u) == (y == v) or width <= 13:
        raise ValueError(f'Expected a straight pedestrian lane: {lane}')
    dx, dy = (width/2, 0) if x == u else (0, width/2)
    return min(x, u)-dx, min(y, v)-dy, max(x, u)+dx, max(y, v)+dy


def overlap(a, b):
    x, y, u, v = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    if x < u and y < v:
        return x, y, u, v


def uncovered(rect, others):
    """Subtract painted rectangles, leaving non-overlapping quads."""
    pieces = [rect]
    for other in others:
        remaining = []
        for p in pieces:
            cut = overlap(p, other)
            if not cut:
                remaining.append(p)
                continue
            a, b, c, d = p
            x, y, u, v = cut
            if a < x:
                remaining.append((a, b, x, d))
            if u < c:
                remaining.append((u, b, c, d))
            if b < y:
                remaining.append((x, b, u, y))
            if v < d:
                remaining.append((x, v, u, d))
        pieces = remaining
        if not pieces:
            break
    return pieces


def outlines(lanes, bounds, *, ends=False):
    """Keep a 6 cm side stripe only where the outside of a lane is exposed.

    A free lane end stays open. A partial join, however, exposes a shoulder
    between two different widths, or the rest of a turn's outer corner.
    """
    for (start, end, _), rect in zip(lanes, bounds):
        axis = 0 if start[0] == end[0] else 1
        if ends:
            axis = 1-axis
        along = 1-axis
        for side in (-1, 1):
            edge = rect[axis if side < 0 else axis+2]
            if ends and not any(
                    other is not rect and other[axis] <= edge <= other[axis+2]
                    and other[along] < rect[along+2] and rect[along] < other[along+2]
                    for other in bounds):
                continue
            stripe = list(rect)
            stripe[axis] = edge + (.5 if side < 0 else -6.5)
            stripe[axis+2] = stripe[axis] + 6
            cutters = []
            for other in bounds:
                if side < 0 and other[axis] < edge <= other[axis+2] or \
                   side > 0 and other[axis] <= edge < other[axis+2]:
                    # Project across the full stripe even at a shallow join.
                    cut = list(other)
                    cut[axis], cut[axis+2] = stripe[axis], stripe[axis+2]
                    cutters.append(cut)
            # A simple cut leaves the two inset lines meeting only at a
            # point. Extend each trimmed end to form a solid corner.
            for piece in uncovered(tuple(stripe), cutters):
                joined = list(piece)
                if piece[along] > stripe[along]:
                    joined[along] = max(stripe[along], piece[along]-6.5)
                if piece[along+2] < stripe[along+2]:
                    joined[along+2] = min(stripe[along+2], piece[along+2]+6.5)
                yield tuple(joined)


def paint(retained, approaches):
    """Return green and white quads. Leave intact shop floors untouched."""
    lanes = retained + approaches
    bounds = [footprint(lane) for lane in lanes]
    fresh = bounds[len(retained):]
    for a, b in combinations(bounds[:len(retained)], 2):
        patch = overlap(a, b)
        if patch:
            fresh.append(patch)
    green, white = [], []
    for rect in fresh:
        green.extend(uncovered(rect, green))
    for stripe in outlines(lanes, bounds):
        for patch in green:
            visible = overlap(stripe, patch)
            if visible:
                white.extend(uncovered(visible, white))
    # Width transitions can fall entirely on the retained mesh. Unlike its
    # side stripes, these short returns were never painted on that floor.
    for shoulder in outlines(lanes, bounds, ends=True):
        white.extend(uncovered(shoulder, white))
    return green, white
