"""Check free exploration and camera centring on a packaged Windows build."""
import argparse
import re
import test_field


def check(build, size):
    name = 'View' + size
    plan = []

    def step(op, key='', delay=1, **args):
        plan.append(dict(do=op, key=key, delay=delay, **args))

    def capture(label, delay=8):
        step('lookState', label, delay)
        step('log', label)
        step('snap', label)

    step('log', 'Menu', 21)
    step('press', 'Two', 4)
    capture('Free', 19)
    step('look', yaw=44, pitch=-9)
    capture('Turn')
    step('down', 'W')
    capture('Walk', 12)
    step('down', 'LeftShift')
    capture('Run', 15)
    step('up', 'LeftShift')
    step('up', 'W')
    for label in ['First', 'Third']:
        step('down', 'V', 3)
        step('up', 'V', 14)
        capture(label)
    step('drill', n=0, delay=21)
    capture('Exam')
    step('look', yaw=0, pitch=-9)
    capture('Side')
    step('quit')
    test_field.test(plan, build, name, '-FieldMenu -FieldLookQA -FieldLineQA -RenderOffscreen',
                    size, seconds=180, fps=24, profile='Run-' + name)
    raw = (test_field.root / 'Saved/Logs' / ('Field-' + name + '.log')).read_text('utf8', 'replace')
    gate = re.search(r'SF_CHECK Menu .*? X=([^ ]+) Y=([^ ]+)', raw)
    free = re.search(r'SF_CHECK Free .*?stage=0 ui=0 .*? X=([^ ]+) Y=([^ ]+)', raw)
    assert gate and free and gate.groups() == free.groups(), 'free exploration should start directly at the main gate'
    assert re.search(r'SF_LOOK_STATE First .*fp=1', raw) and re.search(r'SF_LOOK_STATE Third .*fp=0', raw)
    points = re.findall(r'SF_CAMERA_AXIS (\w+) viewport=(\d+x\d+) dx=(-?[\d.]+)', raw)
    assert {'Free','Turn','Walk','Run','Third','Exam','Side'} <= {k for k,_,_ in points}, points
    assert all(res == size and abs(float(dx)) < 1 for k,res,dx in points if k != 'First'), points
    print('Camera centred', size, points)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('build')
    parser.add_argument('--size', action='append')
    options = parser.parse_args()
    for size in options.size or ['1280x720', '1280x800']:
        check(options.build, size)
