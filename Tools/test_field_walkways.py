"""Regression checks for campus paint, junctions and the walkable grid."""
import json
import math
import struct
import unittest
from itertools import combinations
from pathlib import Path

from field_walkways import footprint, overlap, paint

DATA = Path(__file__).resolve().parents[1]/'Content/FieldData'


def covers(quads, x, y):
    return any(a <= x <= c and b <= y <= d for a, b, c, d in quads)


class PaintedJunctions(unittest.TestCase):
    def test_inherited_crossing(self):
        lanes = [((-400, 0), (400, 0), 160), ((0, -500), (0, 500), 180)]
        green, white = paint(lanes, [])
        self.assertEqual(green, [(-90, -80, 90, 80)])
        for x, y in [(0, 77), (86, 0), (-86, 0), (0, -77)]:
            self.assertFalse(covers(white, x, y))
        for x in (-87, 87):
            for y in (-77, 77):
                self.assertTrue(covers(white, x, y))

    def test_tee_and_open_end(self):
        cross = ((-500, 0), (500, 0), 180)
        branch = ((0, 400), (0, 0), 160)
        green, white = paint([], [cross, branch])
        self.assertTrue(covers(green, 0, 87))
        self.assertFalse(covers(white, 0, 87))
        self.assertFalse(covers(white, 77, 42))
        self.assertTrue(covers(white, 0, -87))
        self.assertTrue(covers(white, 77, 87))
        self.assertFalse(covers(white, 0, 399))
        for layer in (green, white):
            self.assertFalse(any(overlap(a, b) for a, b in combinations(layer, 2)))

    def test_no_automatic_bridge_and_no_raised_gangway(self):
        left = ((0, 0), (300, 0), 160)
        right = ((305, 0), (600, 0), 160)
        green, _ = paint([], [left, right])
        self.assertFalse(covers(green, 302, 0))
        with self.assertRaises(ValueError):
            footprint(((0, 0), (300, 100), 140))


class CampusWalkways(unittest.TestCase):
    def test_garden_surface_and_walk_grid_agree(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        grid = (DATA/'Campus.walk').read_bytes()
        _, width, height, x0, y0, step = struct.unpack_from('<4s5i', grid)
        levels = memoryview(grid)[24+width*height:]
        beds = [(x, 5080, 4310, 1410) for x in (-9900, -4040, 4500, 9800)]
        beds += [(x, -770, 1310, 4430) for x in (-11640, 11640)]
        for x, y, w, d in beds:
            with self.subTest(bed=(x, y)):
                slabs = [b for b in campus['boxes'] if b[:2] == [x, y] and b[12] & 8]
                self.assertEqual(len(slabs), 1)
                slab = slabs[0]
                self.assertEqual(slab[3:5], [w, d])
                # The turf rises 1.17 cm above the 11 cm concrete base.
                top = slab[2]+slab[5]*.5
                self.assertAlmostEqual(top, 12.17, places=2)
                for dx, dy in [(0, 0), (.45, 0), (-.45, 0), (0, .45), (0, -.45)]:
                    col, row = round((x+w*dx-x0)/step), round((y+d*dy-y0)/step)
                    self.assertAlmostEqual(3*levels[row*width+col], top, delta=1.5)

    def test_connected_static_aisles(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        offset = {z['id']: z['at'] for z in campus['zones']}
        # S03 restores its own markings. P2 is behind the campus fence.
        separate = {(offset[1][0]-11602, offset[1][1]+653),
                    (offset[4][0]+12815, offset[4][1]+9107)}
        pending = [footprint((a,b,w)) for a,b,w in campus['paths']
                   if (a[0] == b[0] or a[1] == b[1]) and tuple(a) not in separate]
        joined = [r for r in pending if covers([r], -740, 6600)]
        self.assertTrue(joined, 'No path from the gate')
        for a in joined:
            for b in pending[:]:
                x = min(a[2], b[2])-max(a[0], b[0])
                y = min(a[3], b[3])-max(a[1], b[1])
                if min(x, y) >= 0 and max(x, y) >= 70:
                    pending.remove(b)
                    joined.append(b)
        self.assertFalse(pending, f'Disconnected paint: {pending}')
        # F2 silo steps, B2 aisle, the port seam, P1, S1 and S2.
        for x, y in [(8931, -4190), (-7180, 534), (996, -12300),
                     (-4799, -14940), (-4131, -22043), (6544, -21992)]:
            self.assertTrue(covers(joined, x, y), (x, y))

    def test_approaches_clear_of_colliders(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        grid = (DATA/'Campus.walk').read_bytes()
        magic, width, height, x0, y0, step = struct.unpack_from('<4s5i', grid)
        self.assertEqual(magic, b'WALK')
        # Authored shop aisles come first. Only new campus approaches are
        # required to be clear all the way to their open ends.
        lanes = campus['paths']
        first = next(i for i, (a,b,w) in enumerate(lanes) if a == [-1690, 2490])
        for a, b, _ in lanes[first:]:
            count = math.ceil(math.dist(a, b)/(step/2))
            for i in range(count+1):
                x, y = (round(u+(v-u)*i/count) for u, v in zip(a, b))
                col, row = round((x-x0)/step), round((y-y0)/step)
                self.assertTrue(0 <= col < width and 0 <= row < height)
                self.assertTrue(grid[24+row*width+col], f'Blocked at {x}, {y}')


if __name__ == '__main__':
    unittest.main()
