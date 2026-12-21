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

    def test_width_change_has_returns_but_no_crossbar(self):
        old = ((0, -500), (0, 0), 200)
        new = ((10, 0), (10, 400), 120)
        for retained, added in (([old], [new]), ([], [old, new])):
            _, white = paint(retained, added)
            for x in (-96, -75, -49, 69, 85, 96):
                self.assertTrue(covers(white, x, -3), x)
            for x in (-38, 0, 58):
                self.assertFalse(covers(white, x, -3), x)
            self.assertFalse(covers(white, 0, 399))
            self.assertFalse(any(overlap(a, b) for a, b in combinations(white, 2)))

    def test_outer_corner_past_the_end_of_a_strip(self):
        _, white = paint([], [((-500, 0), (0, 0), 160),
                              ((0, 80), (0, -500), 160)])
        for x in (-60, 0, 40, 77):
            self.assertTrue(covers(white, x, 77), x)
        self.assertFalse(covers(white, 0, 0))

    def test_no_automatic_bridge_and_no_raised_gangway(self):
        left = ((0, 0), (300, 0), 160)
        right = ((305, 0), (600, 0), 160)
        green, _ = paint([], [left, right])
        self.assertFalse(covers(green, 302, 0))
        with self.assertRaises(ValueError):
            footprint(((0, 0), (300, 100), 140))


class CampusWalkways(unittest.TestCase):
    def test_roller_lines_and_guard_move_as_one(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        park = json.loads((DATA.parents[1]/'SourceArt/Press/Campus/site.json').read_bytes())
        clips = next(r for r in park['motions'].values() if r['label'] == 'RollerCell')
        cells = campus['rollerCells']
        self.assertEqual(len(cells), len(clips['instances']))
        guard = next(row for row in campus['instances'] if row[0] == 'B1Safety')
        offset = [x-y for x,y in zip(guard[1:4], park['objects']['B1Safety']['at'])]
        self.assertEqual({c['bed'][0] for c in cells}, {'B1Machinery','B1MachineryWest'})
        for i, (cell, source) in enumerate(zip(cells, clips['instances'])):
            self.assertEqual(cell['motion'], f'Campus_RollerCell{i:02d}')
            self.assertIn(cell['motion'], campus['disable'])
            bed = cell['bed']
            self.assertEqual(bed[1:4], [p+d for p,d in zip(source['at'], offset)])
            self.assertEqual(bed[4:8], [source['yaw'],1,1,1])
            self.assertEqual(bed[8], 0, 'The bed must not disappear before the moving parts')
            self.assertIn('Campus_'+bed[0], campus['disable'])
        # The walking grid must exclude the guarded cell, even with the
        # original invisible B1 actor collisions turned off.
        grid = (DATA/'Campus.walk').read_bytes()
        _, width, _, x0, y0, step = struct.unpack_from('<4s5i', grid)
        for cell in cells:
            x,y = cell['bed'][1:3]
            col, row = round((x-x0)/step), round((y-y0)/step)
            self.assertEqual(grid[24+row*width+col], 0)

    def test_ground_destinations_are_on_the_connected_route(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        grid = (DATA/'Campus.walk').read_bytes()
        _, width, height, x0, y0, step = struct.unpack_from('<4s5i', grid)
        def marked(p):
            col, row = round((p[0]-x0)/step), round((p[1]-y0)/step)
            self.assertTrue(0 <= col < width and 0 <= row < height)
            return bool(grid[24+row*width+col] & 128)
        self.assertTrue(marked(campus['gate']))
        elevated = set()
        for station in campus['stations']:
            point = station['arrival']['at']
            if point[2] > 0:
                elevated.add(station['number'])
            else:
                self.assertTrue(marked(point), station['number'])
        self.assertEqual(elevated, {5, 16, 24})

    def test_removed_port_props_and_open_sign_gaps(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        port = json.loads((DATA/'Port.json').read_bytes())
        dx, dy, _ = campus['zones'][4]['at']
        removed = [(1375,-5360), (576,11242)]
        removed += [(x,y) for key,x,y,*_ in port['instances']
                    if y+dy <= -12300 and key.startswith(('Car','Truck','Supply'))]
        for x, y in removed:
            self.assertFalse(any(math.dist(b[:2],(x+dx,y+dy)) < 12
                                 for b in campus['boxes']), (x,y))
        for x, y in [(-1265,4055), (-3970,2210), (4870,2210)]:
            self.assertFalse(any(b[:2] == [x,y] and b[2]-b[5]/2 < 176
                                 for b in campus['boxes']), (x,y))

    def test_garden_surface_and_walk_grid_agree(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        grid = (DATA/'Campus.walk').read_bytes()
        _, width, height, x0, y0, step = struct.unpack_from('<4s5i', grid)
        levels = memoryview(grid)[24+width*height:]
        beds = [(x, 5080, 4310, 1410) for x in (-9900, -4040, 4500, 9800)]
        beds.append((11640, -770, 1310, 4430))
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
        # S03 restores its own markings. No static path is exempt.
        repair = (offset[1][0]-11602, offset[1][1]+653)
        pending = [footprint((a,b,w)) for a,b,w in campus['paths']
                   if (a[0] == b[0] or a[1] == b[1]) and tuple(a) != repair]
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
        for x, y in [(8931, -4190), (offset[1][0]-13010, 534), (996, -12300),
                     (-4799, -14940), (-4131, -22043), (6544, -21992),
                     (-9254, -1458), (965, -6775), (6136, -210), (7088, -210),
                     (13036, -19750), (13036, -30500)]:
            self.assertTrue(covers(joined, x, y), (x, y))
        for x, y in [(-9254, -1220), (965, -5548), (6136, 1192), (7088, 1192),
                     (13160, -15693), (13215, -12998)]:
            self.assertFalse(covers(joined, x, y), (x, y))

    def test_all_static_lane_centres_clear_of_colliders(self):
        campus = json.loads((DATA/'Campus.json').read_bytes())
        grid = (DATA/'Campus.walk').read_bytes()
        magic, width, height, x0, y0, step = struct.unpack_from('<4s5i', grid)
        self.assertEqual(magic, b'WALK')
        mill = campus['zones'][1]['at']
        repair = [mill[0]-11602, mill[1]+653]
        for a, b, _ in campus['paths']:
            if a == repair or (a[0] != b[0] and a[1] != b[1]):
                continue  # movable S03 exercise and sloped boarding ramp
            count = math.ceil(math.dist(a, b)/(step/2))
            for i in range(count+1):
                x, y = (round(u+(v-u)*i/count) for u, v in zip(a, b))
                col, row = round((x-x0)/step), round((y-y0)/step)
                self.assertTrue(0 <= col < width and 0 <= row < height)
                self.assertTrue(grid[24+row*width+col], f'Blocked at {x}, {y}')


if __name__ == '__main__':
    unittest.main()
