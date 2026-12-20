"""Exercise on-foot look and object interaction with the production viewport."""
import argparse
import re
from test_field_reason import actions, verify, root, FLAGS, test


def field_plan():
    plan = actions(mouse=True)

    def probe(tag):
        return [
            dict(do='lookState', key=tag+'Before', delay=2),
            dict(do='lookDelta', key='', n=4, x=42, y=23, dt=.033, delay=6),
            dict(do='lookState', key=tag+'After', delay=2),
        ]

    def key(k, frames=9):
        return dict(do='press', key=k, delay=frames)

    def view():
        return [dict(do='down', key='V', delay=3),dict(do='up', key='V', delay=15)]

    def where(op, number):
        return next(i for i, row in enumerate(plan) if row['do']==op and row.get('n')==number)

    # Let the avatar come to a complete stop within arm's reach of a lock.
    i = where('tap', 0)
    plan[i:i] = [dict(do='snap',key='NearItem',delay=12), *probe('Close'),
                 key('Tab'), dict(do='snap',key='FreeLook',delay=4), *probe('AfterTab'),
                 key('Tab'), *probe('Return'), *view(), *probe('FirstPerson'), *view()]
    # A changed target, elapsed window, mouse double click, Enter and a held E
    # must all leave the item on the cart until two fresh presses arrive.
    i = where('tap', 0)
    plan[i:i+1] = [
        key('E',0), dict(do='focus',key='',n=1,delay=0),
        key('E',0), dict(do='focus',key='',n=0,delay=0),
        key('E',45),  # At most 45 frames/s in test_field.
        *(dict(do=op, key='LeftMouseButton', delay=0) for op in ('down','up','down','up')),
        key('Enter',0), key('Enter',0),
        dict(do='snap',key='BeforeE',delay=3),
        dict(do='down',key='E',delay=0), dict(do='repeat',key='E',delay=0),
        dict(do='snap',key='FirstE',delay=1), dict(do='up',key='E',delay=1),
        dict(do='down',key='E',delay=0), dict(do='up',key='E',delay=4),
        dict(do='snap',key='SecondE',delay=3),
    ]
    i = where('tap', 1)
    plan[i:i] = [dict(do='snap',key='WithLock',delay=10), *probe('Packed'), key('Tab')]
    i = where('tap', 2)
    plan[i:i] = [dict(do='snap',key='NearSwitch',delay=10), *probe('Switch')]
    i = next(i for i,row in enumerate(plan) if row['key']=='Before')
    plan[i:i] = probe('Question')
    for marker, name in [('Worker', 'Talk'), ('Stopped', 'Continue'), ('Chief', 'Handover')]:
        i = next(i for i,row in enumerate(plan) if row['key']==marker)
        plan[i:i] = [dict(do='lookState', key=name, delay=2)]
        if name == 'Continue':
            plan[i:i] = [dict(do='lookDelta', key='', n=4, x=21, y=19, dt=.033, delay=4)]
    return plan


def check_look(name):
    log = (root/'Saved/Logs'/('Field-'+name+'.log')).read_text('utf8',errors='ignore')
    states = {tag:(float(y),float(p),int(fp)) for tag,y,p,fp in re.findall(
        r'SF_LOOK_STATE (\w+) yaw=([-\d.]+) pitch=([-\d.]+) fp=(\d)',log)}
    errors = []
    panels = {tag:(int(cursor),int(page)) for tag,cursor,page in re.findall(
        r'SF_LOOK_STATE (\w+) .*?cursor=(\d) page=(\d+)',log)}
    for tag,expected in [('Talk',(0,7)), ('QuestionBefore',(0,9)), ('QuestionAfter',(1,9)),
                         ('Continue',(0,10)), ('CloseBefore',(0,0)), ('Handover',(0,11))]:
        assert panels.get(tag)==expected,(tag,panels.get(tag),expected)
    first = log.index('SF_CHECK FirstE ')
    acquired = log.index('SF_HAND_USE S01 token=0 ')
    second = log.index('SF_CHECK SecondE ')
    assert first < acquired < second < log.index('SF_HAND_USE S01 token=1 '), 'Unexpected item or press'
    # The E hint is painted over a solid dark rectangle. Compare its bright
    # lettering, independent of moving scenery outside the prompt.
    from PIL import Image
    def lettering(tag):
        with Image.open(root/'Saved/FieldReview/Tests'/name/(tag+'.png')) as shot:
            return {(x,y) for y in range(601,631) for x in range(540,740)
                    if min(shot.getpixel((x,y))[:3]) > 175}
    before_e, first_e = lettering('BeforeE'), lettering('FirstE')
    assert len(before_e)>80 and len(before_e ^ first_e)<15, 'The first E changed the object hint'
    for tag in ('Question','Close','AfterTab','Return','FirstPerson','Packed','Switch'):
        before,after = states[tag+'Before'],states[tag+'After']
        change = [abs((b-a+180)%360-180) for a,b in zip(before[:2],after[:2])]
        print(tag, 'yaw/pitch change', [round(x,3) for x in change], 'first person', before[2])
        if tag == 'Question':
            if max(change)>.01:
                errors.append(tag+' allowed camera input')
        elif min(change)<.1 or max(change)>9.:
            errors.append(tag+' did not accept normal mouse input')
        if tag=='FirstPerson' and not before[2]:
            errors.append('First person view was not active')
    assert not errors,errors
    verify(root/'Saved/FieldReview/Tests'/name, mouse=True)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--build',default=(root/'Web/game-build.txt').read_text().strip())
    p.add_argument('--name',default='FieldLookItems')
    p.add_argument('--report',action='store_true')
    args=p.parse_args()
    if not args.report:
        test(field_plan(),args.build,args.name,flags=FLAGS.replace('-FieldMovies ','')+' -FieldSeed=209 -FieldLookQA',
             size='1280x720',fps=20,seconds=240,profile=args.name)
    check_look(args.name)
