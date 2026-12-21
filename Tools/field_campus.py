"""Compose a single walkable site, keeping each authored motion in its own cm frame.

Run after generating Main and Port.  No authored mesh, pose or worker is scaled.
The front and rear rows use independent origins. Aisles can move without
changing the dimensions of machinery, animation or interaction targets.
"""
from field_arch import *
from field_routes import bake
from field_walkways import paint

EXTENT = [-13800, -38500, 16100, 7240]
ORIGINS = [(0, 0), (6430, -260), (-6280, -430), (0, 3900), (0, -24800),
           (3420, 255), (-3730, 375)]
SEAM = -12300
CUT = SEAM - ORIGINS[4][1]
# Focus changes local coordinates only. Rectangles meet on outdoor walkways.
# Index 0 is the press, gate and central footpaths.
RECTS = [[], [-13800, -3950, -3000, 7240], [3000, -3950, 16100, 7240],
         [-5690, SEAM, 5550, -4300], [-13800, -38500, 16100, SEAM],
         [-13800, SEAM, -5690, -3950], [5550, SEAM, 16100, -3950]]
VERTEX = np.dtype([('p', '<f4', 3), ('other', 'V24')])
# The assembly bay faces the existing B2 material entrance.
ASSEMBLY = (-11560, -915)
VIEW_AISLE = ASSEMBLY[0] + 1280
BAY_ROW = ORIGINS[1][1] - 655 - 195
# Local quay rows and the outer edge of their last accessible north-south
# aisle. The original standalone port continues through the campus fence.
QUAY_ENDS = {11802: 12596, 5319: 13128, -2054: 13128, -5888: 13128, -7482: 12596}


def zone(p):
    x, y = p[:2]
    if x < -8200:
        return 5 if y < -4100 else 1
    if x > 8200:
        return 6 if y < -3760 else 2
    return 3 if y < -7900 else 0


def move(p, i):
    return [p[0]+ORIGINS[i][0], p[1]+ORIGINS[i][1], *p[2:]]


def quay(source, m, *, backdrop=False):
    """Retain the port-side scenery and remove the former approach to the yard."""
    source.seek(m['offset'])
    sections = []
    for _ in range(struct.unpack('<i', source.read(4))[0]):
        slot, count = struct.unpack('<ii', source.read(8))
        v = np.fromfile(source, VERTEX, count).reshape(-1, 4)
        if backdrop:
            # industrial_neighbours() gives the standalone port a row of
            # non-colliding sheds at y=18945. On the shared map that is
            # *inside* F1 and F2. Keep both flanking rows beyond the fence.
            y = 16800 - m['at'][1]  # clear gap between the two groups
            assert not ((v['p'][:,:,1].min(1)<y) & (v['p'][:,:,1].max(1)>y)).any()
            v = v[v['p'][:,:,1].max(1)<y]
            assert not len(v) or np.abs(v['p'][:,:,0]+m['at'][0]).min()>max(abs(EXTENT[0]),EXTENT[2])
        else:
            y = CUT - m['at'][1]
            v = v[v['p'][:, :, 1].min(1) < y]
            v['p'][:, :, 1] = np.minimum(v['p'][:, :, 1], y)
            if m['key'] == 'HJ · lanes' and slot == 0:
                # Shorten just the five green strips and their two borders.
                # Leave the roadway, pavement and vehicle markings intact.
                x = v['p'][:, :, 0]
                rows = np.flatnonzero((x.min(1) == -6810-m['at'][0]) &
                                      (x.max(1) == 17969-m['at'][0]))
                assert len(rows) == 3*len(QUAY_ENDS)
                for i in rows:
                    mid = v['p'][i,:,1].mean() + m['at'][1]
                    row = next(r for r in QUAY_ENDS if abs(mid-r) < 87)
                    x[i] = np.minimum(x[i], QUAY_ENDS[row]-m['at'][0])
        if len(v):
            sections.append((14 if slot == 11 else slot, v))
    assert source.tell() == m['offset'] + m['bytes']
    start = world.file.tell()
    world.file.write(struct.pack('<i', len(sections)))
    for slot, v in sections:
        world.file.write(struct.pack('<ii', slot, v.size))
        world.file.write(v.tobytes())
    world.d['meshes'].append(dict(m, at=move(m['at'], 4), center=move(m['center'], 4),
                                  offset=start, bytes=world.file.tell()-start,
                                  quads=sum(len(v) for _, v in sections)))


def through_hall():
    """Build the B2 envelope with a north and an east pedestrian opening.

    Keep the original animated doors, shop equipment and their indices.
    Only the two solid walls below need new jambs and collision boxes.
    """
    from field_machine import industrial_hall
    d = world.d
    saved = {name:d[name] for name in ('doors', 'plan', 'boxes', 'blocks')}
    d.update({k:[] for k in saved})
    dx, dy = ORIGINS[1]
    with local((dx,dy,0)):
        industrial_hall(through=True)
    fresh = d['boxes']
    d.update(saved)
    def portal(b):
        x,y=b[0]-dx,b[1]-dy
        return ((abs(y+3310)<65 and abs(x+12702)<3150 and b[6]==180)
             or (abs(x+9600)<65 and -3270<y<1940 and b[6]==-90))
    walls = [b for b in d['boxes'] if portal(b) and b[3] in (6600,5310) and b[4]==22]
    assert len(walls)==2, walls
    for b in walls:
        d['boxes'].remove(b)
    edges = [b for b in fresh if portal(b) and b[4] in (14,22,23)]
    assert len(edges)==14, edges
    d['boxes'].extend(edges)
    with surface('Campus · B2 connections', far=6400):
        # The two brackets on each dock extend 58 cm into the hall.
        # The rear face of a 3.4 cm plate rests on their tips.
        mount = 58. + 3.4 / 2
        x, y = dx-12702, dy-3310
        poster('F1   자원 재활용', x,y+mount,333,225,39,90,'teal')
        x, y = dx-9600, dy+1605
        poster('A1   프레스동',x-mount,y,333,218,39,180,'cobalt')


def omitted_port_boxes(port):
    """Drop collision together with Y1 orientation and parked vehicles."""
    omitted = {(1375, -5360, 105.5), (576, 11242, 152)}
    for kind, x, y, z, yaw, scale, *_ in port['instances']:
        if y > CUT or not kind.startswith(('Car','Truck','Supply')):
            continue
        # Mirror field_arch.vehicle, including the offset of the model pivot.
        lo, hi = np.array(S['meshes'][S['objects'][kind]['mesh']]['localBounds'])
        with local((x,y,z),yaw):
            omitted.add(tuple(cm((lo+hi)*.5*scale)))
    return omitted


def layout(main, port):
    d = world.d
    removed = omitted_port_boxes(port)
    d['zones'] = [dict(id=i, at=[*a, 0], walkRect=RECTS[i], meshes=[], crew=[], cells=[], cases=[])
                  for i, a in enumerate(ORIGINS)]
    keep = ('A1', 'D1', 'ProductionRoof', 'GateFence', 'FrontGates', 'G1Entrance',
            'Plaza', 'Atmosphere', 'SliderEast', 'SliderWest', 'SliderShipping', 'SliderGatehouse')
    # Animated actors are tagged independently from the static buildings.
    # Disable both halves of removed park installations before reusing them.
    motions = {f"Campus_{r['label']}{i:02d}" for r in S['motions'].values()
               if r['group'] in ('B1','E1') for i in range(len(r['instances']))}
    d['disable'] = sorted(set(main['disable']) | motions |
                          {'Campus_'+k for k in S['objects'] if not k.startswith(keep)} |
                          {'Access_'+k for k, r in S['access'].items() if 4 <= r['index'] <= 8})
    d['replaceSkin'] = main['replaceSkin']
    d['entryNames'] = [a for a in main['entryNames'] if a['index'] in (1, 2, 3, 9)]
    d['entries'] = {}
    d['finish'] = 0
    d['tour'] = ['Gate', 'A1', 'A1A', 'B2', 'F1', 'F2', 'F3', 'Harbour']
    d['portTour'] = ['Harbour', 'Warehouse', 'Steel', 'Block', 'DryDock', 'Ladder', 'Vessel', 'Gate']
    for site in (main, port):
        yard = site is port

        def local_zone(p):
            return 4 if yard else zone(p)

        assigned = {s['number']: local_zone(s['talk']) for s in site['stations']}
        for j, m in enumerate(site['meshes']):
            if j == site['pod']:
                for z in d['zones']:
                    if yard == (z['id'] == 4):
                        z['meshes'].append(j)
                continue
            # Remove the old gatehouse, dispatch handset, parking and transport set.
            if yard:
                if m['key'].startswith(('Y1 ·', 'HJ · vest 1 ', 'HJ · vest 2 ')):
                    continue
                if j in (65, 67, 69, 70, 71, 72, 78, 79, 80, 303):
                    continue
            elif (3 <= j <= 23 and j not in (10, 11, 13, 15, 17)) or m['key'] in (
                    'F3 · dispatch handset', 'SF · vest 0 배차'):
                continue
            elif m['key'].startswith(('B20 · ', 'B21 · ', 'B22 · ', 'B23 · ', 'B2 · post ')) or \
                    m['key'] in ('B2 · shell','B2 · roof','B2 · rafters'):
                continue  # the connected layout builds this shell in through_hall()
            i = assigned.get(m['state'][0], local_zone(m['center']))
            if ' · vest ' in m['key']:
                i = local_zone(m['center'])
            if not yard and j < 24:
                i = 0
            d['zones'][i]['meshes'].append(j)
        for j, person in enumerate(site['crew']):
            if (yard and person['at'][1] > CUT) or person.get('label') == '배차':
                continue
            i = local_zone(person['at'])
            assert person['patch'] in d['zones'][i]['meshes'], person
            d['zones'][i]['crew'].append(j)
        for j, cell in enumerate(site['cells']):
            i = local_zone(cell['at'])
            d['zones'][i]['cells'].append(j)
        for s in site['stations']:
            number = s['number']
            i = assigned[number]
            d['zones'][i]['cases'].append(number)
            for obj in s['objects']:
                if obj.get('mesh', -1) >= 0:
                    assert obj['mesh'] in d['zones'][i]['meshes'], (number, obj['label'])
            a = s['arrival']
            d['stations'].append(dict(number=number, talk=move(s['talk'], i), report=move(s['report'], i),
                also=[dict(talk=move(r['talk'], i)) for r in s.get('also', [])],
                arrival=dict(at=move(a['at'], i), approach=dict(at=move(a['approach']['at'], i))),
                objects=[dict(label=r['label'], stand=move(r['stand'], i)) for r in s['objects']]))
        for j, b in enumerate(site['boxes']):
            if yard:
                if j == 2:
                    top = b[1]-b[4]*.5
                    b = list(b)
                    b[1], b[4] = (CUT+top)*.5, CUT-top
                if b[1] > CUT or tuple(b[:3]) in removed:
                    continue
            elif j < 350 or b[:2] == [-935, 4350]:
                continue
            placed = move(b, local_zone(b))
            if not yard and tuple(b[:2]) in ((15110.,-4739.),(11009.,-1519.)):
                placed[-1] |= 8  # raised S16 / S05 decks remain floors after translation
            d['boxes'].append(placed)
        for a in site['doors']:
            if yard and a['index'] == 14:
                continue
            d['doors'].append(dict(a, index=a['index']+(11 if yard else 0),
                                   at=move(a['at'], local_zone(a['at']))))
        for key, a in site['anchors'].items():
            if key in ('Office', 'Robots', 'Depot', 'Depart') or yard and key in ('Gate', 'Y1'):
                continue
            d['anchors'][key] = dict(a, at=move(a['at'], local_zone(a['at'])))
        for key, a in site['entries'].items():
            if not yard:
                d['entries'][key] = dict(at=move(a['at'], local_zone(a['at'])))
        for j, r in enumerate(site['plan']):
            if yard:
                if j in (41, 42, 43, 44, 74, 75) or r[0] == 'pin' and j not in (16, 33, 46, 55, 64, 75, 83):
                    continue
            elif j not in (0, 1, 2, 14, 15, 35, 36, 44, 45, 51, 52, 58, 59, 68, 71, 73, 75, 77, 85):
                continue
            if r[0] in ('hall', 'water', 'dock', 'ship', 'pin'):
                p = [r[0], *move(r[1:], local_zone(r[1:]))]
                if yard:
                    for axis in (1, 2):
                        a, b = p[axis], p[axis+2]/2
                        lo, hi = max(a-b, EXTENT[axis-1]), min(a+b, EXTENT[axis+1])
                        p[axis], p[axis+2] = (lo+hi)*.5, hi-lo
                d['plan'].append(p)
    for k, p in port['anchors'].items():
        if k == 'Ladder':
            d['entries']['Y1'] = dict(at=move(p['at'], 4))
    # Paths painted on the retained shop floors stay with those floors.
    # Discard the approach roads and gardens from the original Main site.
    for a,b,w in main['paths']:
        i = zone(a)
        if not i or zone(b)!=i or (abs(a[0])==12660 and a[1]==-4380):
            # The standalone F1/F2 entrance strips belong to the removed
            # Main forecourt. Their new approaches are drawn below.
            continue
        if i==3 or (abs(a[0])>9480 and abs(b[0])>9480 and
                    max(a[1],b[1])<=2670 and min(a[1],b[1])>=-12000):
            d['paths'].append([move(a,i),move(b,i),w])
    for a, b, w in port['paths']:
        if min(a[1], b[1]) > CUT:
            continue
        if a == [12815, 9107]:
            continue  # P2 is closed on this map.
        if a[0] == -6810 and b[0] == 17969:
            b = [QUAY_ENDS[a[1]], b[1]]
        # Apply the same clip as quay() to the long yard spine.
        if max(a[1], b[1]) > CUT:
            assert a[0] == b[0]
            a, b = ([p[0], min(p[1], CUT)] for p in (a, b))
        d['paths'].append([move(a, 4), move(b, 4), w])
    for inst in port['instances']:
        if inst[2] <= CUT and not inst[0].startswith(('Car', 'Truck', 'Supply')):
            d['instances'].append([inst[0], *move(inst[1:], 4)])
    for row in port.get('grove', []):
        pts = [move(p, 4) for p in row['plants'] if p[1] < CUT]
        if pts:
            d.setdefault('grove', []).append(dict(row, plants=pts))
    address('Harbour', 990, -12820, 0, -90, '해진조선   보행 연결로')
    address('A1A', -1486, -4800, 0, -90, 'A1A   조립 · 보수동')
    assert sorted(s['number'] for s in d['stations']) == list(range(1, 25))
    with (OUTPUT/'Port.sfmesh').open('rb') as source:
        for j in (78, 79, 80, 303):
            quay(source, port['meshes'][j])
        assert port['meshes'][70]['key']=='City · engineering district'
        quay(source, port['meshes'][70], backdrop=True)


def assembly_bay():
    """Move both original roller lines together, including their guard fence."""
    x, y = ASSEMBLY
    shed('B1','자동 조립',x,y,3160,3560,794,'foundry','navy',
         front=[(VIEW_AISLE-x,390,364,'보행자 통로')],
         right=[(y-BAY_ROW,515,417,'B2   산업기계')],ridge=117)
    cells = world.d['rollerCells'] = []
    motion = next(r for r in S['motions'].values() if r['label']=='RollerCell')
    beds = ['B1Machinery','B1MachineryWest']
    origin = np.mean([s['at'] for s in motion['instances']],axis=0)
    offset = np.array([x,y,0])-origin
    for i, (bed, actor) in enumerate(zip(beds,motion['instances'],strict=True)):
        item = S['objects'][bed]
        assert actor['at']==item['at'] and actor['yaw']==item['yaw']
        # One position drives the static base and the complete skeletal clip.
        cells.append(dict(motion=f"Campus_{motion['label']}{i:02d}",
                          bed=[bed,*(np.array(item['at'])+offset).tolist(),
                               item['yaw'],*item['scale'],0,1]))
    safety = S['objects']['B1Safety']
    placed('B1Safety',*(np.array(safety['at'])+offset))
    # Match the four physical fence panels in campus_robots.automation.
    # The viewing aisle and the access to the adjacent hall remain open.
    with local(offset):
        for edge in (-1798,754):
            fence_hit((-6594,edge),(-4409,edge),178,12,trace=3)
        for edge in (-6594,-4409):
            fence_hit((edge,-1798),(edge,754),178,12,trace=3)


def pedestrian_paint():
    """Connect retained aisles to the relocated doors and draw the union."""
    paths = world.d['paths']
    # Three old straight strips run into a pipe cart or a solid partition.
    # Only in the shared campus, cover the obsolete part with its floor finish
    # and trim the same range from the navigation and minimap geometry.
    def interrupt(start, stop, row, finishes):
        old = next(p for p in paths if p[0][1] == p[1][1] == row
                   and p[0][0] <= start < stop < p[1][0])
        a, b, width = old
        pieces = [[[stop, row], b, width]]
        if a[0] < start:
            pieces.insert(0, [a, [start, row], width])
        i = paths.index(old)
        paths[i:i+1] = pieces
        for end, material in finishes:
            flat(material, start, row-width/2, end, row+width/2, .99)
            start = end
        assert start == stop

    # The original hall shader uses dark epoxy. Match it on the campus deck
    # material. B2's rebuilt floor already uses the regular campus finish.
    palette['aisleEpoxy'] = (.030, .099, .078, .03, 13.64)
    interrupt(-9552, -9000, -1220, [(-9000, 'shopFloor')])
    interrupt(650, 1120, -5548, [(964.5, 'aisleEpoxy'), (1120, 'concreteDeck')])
    interrupt(5950, 7300, 1192, [(6136, 'aisleEpoxy'), (7088.5, 'concreteDeck'),
                                  (7300, 'aisleEpoxy')])
    # Hide the redundant P2 loading approach on this side of the fence.
    flat('deck', 12815, -15816, 13215, -15570, .99)
    # The inclined gangway and the S03 exercise have independent surfaces.
    # Neither is a static junction on the pedestrian deck.
    retained = [(a, b, w) for a, b, w in paths
                if (a[0] == b[0] or a[1] == b[1]) and a != move((-11602, 653), 1)]
    added = []
    doors = {d['index']: d['at'][:2] for d in world.d['doors']}

    def lane(a, b, width=180):
        added.append([a, b, width])

    def via_door(index, start, turn, aisle, end):
        # Turn at the clear row behind the personnel door. Each 160 cm
        # strip extends half a width beyond a bend to fill the outside corner.
        x, y = doors[index]
        assert turn < y < start and x < aisle and end < turn
        lane((x, start), (x, turn-80), 160)
        lane((x-80, turn), (aisle+80, turn), 160)
        lane((aisle, turn+80), (aisle, end), 160)

    for x in (-1690, 1690):
        lane((x, 2490), (x, -4540))
        lane((x, 1100), (math.copysign(250, x), 1100))
    lane((1690, -2160), (1215, -2160))
    lane((-740, 6900), (-740, 2490), 194)
    lane((-11810, 2490), (11505, 2490), 198)
    lane((-11810, -4015), (11505, -4015), 178)
    for x in (-2670, 2670):
        lane((x, 2490), (x, -4015), 168)

    # Match each retained gallery's centre and width at the threshold.
    bx, by = move((-12770, 2070), 1)
    lane((bx, 2490), (bx, by), 246)
    # Narrow toward the rear jamb, keeping the eastern edge continuous.
    neck, rear = move((-12734, -3081), 1)
    lane((neck, rear), (neck, -4015), 174)
    east = move((-9811, 1623), 1)
    lane(east, (-1690, east[1]), 161)
    west = move((-13214, 794), 1)
    lane(west, (bx, west[1]), 162)
    fx, fy = move((-12660, -4942), 5)
    lane((fx, -4015), (fx, fy), 207)
    cx, cy = move((12912, 2667), 2)
    lane((cx, 2490), (cx, cy), 174)
    lane(move((12912, -2794), 2), (cx, -4015), 174)
    sx, sy = move((12661, -4690), 6)
    lane((sx, -4015), (sx, sy), 177)

    # Rear approaches, annex and port. Carry both sides of a turn to the
    # outer edge, so a pair of centre-line endpoints cannot leave a notch.
    yard_row = -11775  # clear the freestanding direction board at -11935
    lane((-5910, -4015), (-5910, yard_row-96), 172)
    lane((5610, -4015), (5610, yard_row-96), 184)
    lane((-5910, -10120), (5610, -10120), 182)
    lane((996, -10120), (996, SEAM), 211)
    lane((-5996, yard_row), (5702, yard_row), 192)
    lane((-5910, -4540), (5610, -4540), 176)
    lane((-4024, -5092), (-4024, -4540), 144)
    lane((-1487, -5125), (-1487, -4540), 148)
    # The east annex is separated from the main aisle by a full-height
    # partition. Enter from the open side instead of routing through it.
    lane((1690, -4540), (1690, -5548), 160)
    lane((1680, -5548), (1680, -10120), 110)
    lane((fx, -4540), (-5910, -4540), 176)
    lane((5610, -6070), (doors[16][0], -6070), 160)
    # B2 has one continuous route round the pipe carts. Extend both legs
    # to the far side of each bend instead of leaving a second blocked lane.
    lane((VIEW_AISLE,2490), (VIEW_AISLE,BAY_ROW-80),160)
    lane((VIEW_AISLE-80,BAY_ROW), (-9428,BAY_ROW),160)
    lane((-9500,BAY_ROW+80), (-9500,-1530),144)
    lane((-9572,-1458), (-8928,-1458),144)
    lane((-9000,-1530), (-9000,-1148),144)

    # Lead both sides through the existing side openings in A1A and F3.
    # Preserve the north-south main strip across F3's retired crossing.
    for left, right, row, opening, half, reach in (
            (650,1120,-5548,-6775,65,79), (5950,7300,1192,-210,64,78.5)):
        for x in (left, right):
            lane((x,row+reach), (x,opening-half), half*2)
        lane((left-half,opening), (right+half,opening), half*2)
    lane((6632,1290), (6632,1090),174)

    for index, start, end in (
            (11, 2490, 1363), (12, 2490, 1363), (13, -4015, -5404),
            (14, -4015, -5050), (16, -5990, -6676), (17, -5990, -6676),
            (18, 2490, 1192), (19, 2490, 1192), (26, -12998, -15486)):
        x, y = doors[index]
        assert end <= y <= start
        lane((x, start), (x, end), 160)
    # F1's guard rail has a pedestrian opening to the side of the door.
    # In F2 the silos occupy the direct line from both doors to the road.
    lane((doors[14][0]-80, -4970), (-7370, -4970), 160)
    lane((-7450, -4890), (-7450, -5404), 160)
    lane((doors[16][0]-80, -6070), (doors[17][0]+80, -6070), 160)
    lane((-6574, doors[15][1]), (-5910, doors[15][1]), 160)
    lane((-6500.5, doors[15][1]-80), (-6500.5, -8655.5), 147)
    lane(tuple(doors[20]), (cx, doors[20][1]), 160)

    # Short perpendicular branches end just past the arrival point. Keep
    # the interactive S03 repair, elevated work decks and stairs separate.
    stops = {s['number']: s['arrival']['at'] for s in world.d['stations']}
    for number, row in ((2,-5404), (3,1363), (4,-8729), (6,-15058),
                        (7,-5548), (8,1192), (9,-1590), (11,-5404),
                        (12,-8729), (13,-1220), (14,534), (15,-8993),
                        (19,1192), (20,-1220), (22,-8993), (23,-5548)):
        x, y, _ = stops[number]
        lane((x, row), (x, y-50), 132)

    # Take the clear rows around the warehouse racks and hull fixtures.
    # The disused P2 shop and the restricted CO2 room stay off this network.
    via_door(22, yard_row, -13600, -1860, -15058)
    via_door(23, -19481, -20360, -3900, -21930)
    via_door(24, -19481, -19910, 8100, -21808)
    lane((-4799, -12998), (-4799, -13489), 217)
    # Extend the open loading bays to the common spine. Using the front
    # personnel doors for these trips would send people around the sheds.
    lane((-1277,-15058), (996,-15058), 203)
    lane((996,-15486), (3288,-15486), 218)
    lane((-1210,-21930), (996,-21930), 212)
    lane((996,-21808), (3196,-21808), 203)
    lane((-7341, -12511), (-6723.5, -12511), 161)
    lane((-6810, -12430.5), (-6810, -13084.5), 173)
    lane((-6896.5, -12998), (-6810, -12998), 173)
    # The eastern quay aisle used to stop short of both crosswalks.
    lane((13036, -19939), (13036, -19394.5), 184)
    lane((13036, -30331), (13036, -30774.5), 184)
    for x, y, end, stop in ((6544,-23453,-23609,6402), (-4131,-23183,-23266,-4284)):
        lane((x,y), (x,end-72), 144)
        lane((x+72,end), (stop-42,end), 144)
    # The yard branches originally ended just short of their cross aisles.
    for x, start, end, width in ((-4799, 9881, 9742, 217),
                                 (-4131, 2751, 2870, 188),
                                 (6544, 2734, 2992, 196)):
        lane(move((x, start), 4), move((x, end), 4), width)
    green, white = paint(retained, added)
    # The highest inherited aisle edge is at 0.971 cm, the first yard
    # direction arrow at 1.07 cm. Repaint junctions between those layers.
    for colour, height, quads in (('path', 1.02, green), ('chalk', 1.111, white)):
        for x, y, u, v in quads:
            flat(colour, x, y, u, v, height)
    paths.extend(added)


def walkways():
    mill, chem = ORIGINS[1], ORIGINS[2]
    bx, by = mill[0]-12770, mill[1]
    cx = chem[0]+12912
    # World-space corridors. Near presses, raised work platforms, open
    # water and the gangway the operator keeps the normal precision pace.
    world.d['travelLanes'] = [
        # Gate court, front promenade, west and east sides of A1.
        [-1870,3870,-300,6980], [-13200,2090,13200,4070],
        [-3580,-4140,-1320,2620], [1320,-4140,3900,2620],
        # Rear crossing, F3 roofed connecting aisle, F2 hygiene approach.
        [-13100,-4650,13100,-3700], [-6090,-5090,5640,-3590],
        [cx-272,-4040,cx+258,2410], [8680,-6220,9160,-4000],
        # Both sides of the maintenance annex and the path to the yard.
        [-6090,-11800,-5690,-4080], [5330,-11800,5710,-4080],
        [1100,-8600,1460,-4860], [-5660,-12130,5460,-8440],
        [380,-12740,1460,-11940],
        # The pier has two long, unobstructed approaches between sheds.
        # Stop short of the quay, dry dock and boarding ramp.
        [-12810,-13180,12920,-12640], [-1390,-31450,3220,-12560],
        [-8360,-19470,12280,-18220], [-8650,-31130,-7000,-13000],
        [11000,-31200,12340,-13000], [-6600,-32200,12160,-30750],
    ]
    # Pedestrians can reach the shared spine from either side of the press.
    # Slightly lower rendering plane avoids z-fighting with retained shop floors.
    with surface('Campus · pedestrian court', casts=False, ao=False):
        surface_xy('concreteDeck', 0, (SEAM+17900)/2, -.32, 45500, 17900-SEAM)
        hit(0, (SEAM+7270)/2, -12, 29900, 7270-SEAM, 24)
        world.d["boxes"].insert(0, world.d["boxes"].pop())
        tarmac((-13532, 3360), (13532, 3360), 680)
        # Keep raised crosswalk markings visible above the connected paint.
        for x in (-2230, 2230):
            tarmac((x, 3000), (x, -4250), 498)
            zebra(x, 2490, 0, 498, z=1.2)
            zebra(x, -4015, 0, 498, z=1.2)
        zebra(-2230, 1623+by, 0, 498, z=1.2)
        for x in (-740, bx, cx):
            zebra(x, 3360, 90, 680, z=1.2)
        pedestrian_paint()
    with surface('Campus · boundary', far=23000):
        # The two quays, gangway and dock keep their authored safety rails.
        fence((-13660, 7140), (-13660, -13027))
        fence((-13660, -13027), (-9975, -13027))
        # The old auxiliary pipe shop is outside the training perimeter.
        fence((13524, 7140), (13524, -12525))
        fence((13524, -12525), (13215, -12525))
        fence((13215, -12525), (13215, -33496))
        fence((-13660, 7190), (13524, 7190), 208)
    with surface('Campus · promenade'):
        for i, x in enumerate((-9900, -4040, 4500, 9800)):
            green(x, 5080, 4310, 1410, 8, seed=309+i)
        green(11640, -770, 1310, 4430, 7, seed=218)
        for x in (-5380, -1920, 1920, 4130):
            streetlight(x, 2210, 90)
            streetlight(x, -3730 if x == -5380 else -3580, -90)
        for x in (-4508, -2100, 1840, 4670):
            streetlight(x, -9820, -90)
        for x in (-8600, -4520, 4080, 8200):
            streetlight(x, 3890, -90)
        for text, x, y, width, tone in (
                ('← B2 · F1     ↑ A1     F2 · F3 →', -1265, 4055, 537, 'navy'),
                ('← 산업기계 · 선별     프레스 ↑', -3970, 2210, 506, 'cobalt'),
                ('↑ 조립 · 보수     재생 · 식품 →', 4870, 2210, 516, 'kelp'),
                ('A1A  조립 · 보수동', -760, -4950, 349, 'navy'),
                ('← F1  선별동     조립 · 보수 →', -6560, -4405, 459, 'teal'),
                ('↑ 해진조선    A1A →', -5350, -4920, 359, 'teal'),
                ('↑ 해진조선    F2 →', 5080, -6210, 368, 'teal'),
                ('← P1 자재동    ↑ 선박    S2 →', 1610, -11935, 518, 'cobalt')):
            post_sign(text, x, y, width, 82, 90, tone)
        post_sign('↑ 공장 단지    B2 · A1 · F2', 380, -12140, 481, 82, -90, 'navy')
        for x in (694, 1278):
            solid('foundry', x, -12360, 209, 28, 28, 418)
            for h in (51, 85, 119):
                B('saffron', x, -12360, h, 29, 29, 17)
        poster('해진조선    |    보행자 전용 통로', 986, -12360, 391, 621, 92, 90, 'kelp', t=15)
        poster('세이프팩토리    |    공장 단지', 986, -12377, 391, 621, 92, -90, 'navy', t=15)


def storage_bays():
    """Use the deep unused wall recesses without narrowing working aisles."""
    # Coordinates stay local to the same shop as its machines. Keep the
    # front of each rack clear for servicing, outside the exercise envelope.
    for zone_id, bays in (
            (1, [(-15030, -3020), (-10830, -3120)]),
            (5, [(-14140, -11575), (-11180, -11155), (-14360, -8275)]),
            (6, [(11010, -11355), (14630, -11695)]),
            (2, [(11240, -510), (14900, -670), (15000, -2770)])):
        with surface(f'Campus · supplies {zone_id}', far=4900):
            for u, v in bays:
                x, y = move((u,v), zone_id)
                rim(x,y,780,182,'stripe')
                rack(x,y,count=3,tier=2,w=238,d=126,h=121,bins=zone_id in (2,6))


def make():
    main, port = (read(OUTPUT/(key+'.json')) for key in ('Main', 'Port'))
    world.begin('Campus', EXTENT, main['gate'])
    layout(main, port)
    through_hall()
    assembly_bay()
    walkways()
    storage_bays()
    world.end()
    area = lambda e: (e[2]-e[0])*(e[3]-e[1])
    print('Campus boundary / former combined area: %.1f%%' %
          (100*area(EXTENT)/(area(main['extent']) + area(port['extent']))))
    if not bake('Campus'):
        raise SystemExit('Campus has unreachable points')


if __name__ == '__main__':
    make()
