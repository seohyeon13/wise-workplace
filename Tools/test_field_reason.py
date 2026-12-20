"""Verify the D03 answer hold and its handoff to each kind of field action."""
import argparse
import re

from PIL import Image

from test_replay_impact import FLAGS, root, test


def actions(mouse=False):
    plan = []

    def add(op, key='', delay=0, **options):
        plan.append(dict(do=op, key=key, delay=delay, **options))

    def wait(page, name):
        add('await', name, 3, page=page, max=370)

    add('log', 'Home', 22)
    if not mouse:
        add('drill', n=0, delay=20)
        add('snap', 'Route')
        add('press', 'M', 6)
        add('snap', 'Map')
        add('press', 'M', 6)
    add('drill', n=1, delay=14)
    add('enter', delay=15)
    add('snap', 'Task')
    add('align', 'worker', 15)
    add('press', 'E', 22)
    add('snap', 'Worker')
    if mouse:
        add('clickui', 'Request', delay=8, x=1030, y=598)
    else:
        add('press', 'One', 8)
    add('snap', 'Before')
    if mouse:
        # With FieldSeed 209 the first S01 correct answer is on the right.
        add('clickui', 'ReasonRight', x=1067, y=450)
    else:
        add('answer', n=1, delay=4)
        add('snap', 'Wrong')
        add('answer', n=0)
    # At 20 simulation frames/s the answer should still be visible after
    # 0.8 s. Further input must not cancel it or deduct a second point.
    add('snap', 'Correct')
    add('answer', n=1)
    add('press', 'Escape')
    add('press', 'M')
    add('press', 'E')
    add('press', 'Three', 9)
    add('snap', 'Held', 5)
    add('snap', 'Advancing')
    wait(10, 'Stop')
    add('snap', 'Stopped')
    add('press', 'Tab', 5)
    add('snap', 'AfterTab')
    add('press', 'Tab', 5)
    add('snap', 'Restored')
    add('press', 'E', 8)

    for i, name in enumerate(['Lock', 'Sign', 'Power', 'Latch', 'Tag']):
        add('hand', n=i, delay=12)
        add('tap', n=i, delay=3)
        if i >= 2:
            add('answer', n=0, delay=3)
            add('snap', name + 'Correct')
            add('exercise', name, 0, n=i, mouse=mouse)
            add('grip', name, 1, t=1.66, max=175)
        else:
            add('checkhand', name, n=i)
        wait(10 if i >= 2 else 0, name)
        if i >= 2:
            add('press', 'E', 7)

    add('align', 'lead', 16)
    add('press', 'E', 21)
    add('snap', 'Chief')
    if mouse:
        add('clickui', 'Confirm', delay=5, x=1030, y=598)
    else:
        add('press', 'One', 5)
    add('answer', n=0, delay=6)
    add('snap', 'HandoverCorrect')
    wait(10, 'Signed')
    add('press', 'E', 6)
    wait(13, 'EndPractice')
    add('snap', 'Complete')
    add('quit')
    return plan


def verify(folder, mouse=False):
    summary = (folder / 'summary.txt').read_text(encoding='utf8')

    def check(name, ui, marks, moving=False):
        line = next(line for line in summary.splitlines() if line.startswith(name + ' '))
        state = dict(re.findall(r'(\w+)=(\d+)', line))
        assert int(state['ui']) == ui and int(state['marks']) == marks, line
        assert bool(int(state['cmd'])) == moving, line
        return state

    def selected(name):
        # Look for one white ring with the same green inside and outside it.
        # The shuffled order must not matter.
        with Image.open(folder / (name + '.png')) as shot:
            frame = shot.convert('RGB')
        sx, sy = frame.width / 1280, frame.height / 720

        def pixel(i, dx=0, dy=0):
            return frame.getpixel((round((i * 1280 / 3 + 68 + dx) * sx),
                                   round((.39 * 720 + 84 + dy) * sy)))

        def green(rgb):
            r, g, b = rgb
            return g > 70 and g > r + 35 and g > b + 12

        matches = [i for i in range(3) if green(pixel(i)) and green(pixel(i, 40))
                   and all(min(pixel(i, dx, dy)) > 200 for dx, dy in
                           [(0, 22), (22, 0), (-22, 0), (0, -22)])]
        return matches

    marks = 0 if mouse else 1
    check('Before', 9, 0)
    assert not selected('Before')
    if mouse:
        assert selected('Correct') == [2]
    else:
        check('Wrong', 9, 1)
        assert not selected('Wrong')
    for name in ['Correct', 'Held', 'PowerCorrect', 'LatchCorrect', 'TagCorrect', 'HandoverCorrect']:
        check(name, 9, marks)
        assert len(selected(name)) == 1, name
    assert selected('Correct') == selected('Held')
    check('Advancing', 0, marks, moving=True)
    # Tab must neither dismiss the result nor replace it with a field preview.
    for name in ('Stopped', 'AfterTab', 'Restored'):
        check(name, 10, marks)
        with Image.open(folder / (name + '.png')) as shot:
            # Inspect the white completion icon and the two outer yellow
            # margins, avoiding the E keycap and the action text.
            frame = shot.convert('RGB')

            def pixel(x, y):
                return frame.getpixel((round(x * shot.width / 1280), round(y * shot.height / 720)))

            def yellow(x):
                r, g, b = pixel(x, 610)
                return r > 190 and g > 135 and b < 145

            assert yellow(555) and yellow(722) and not yellow(516) and not yellow(765), name
            assert any(min(pixel(640, y)) > 220 for y in range(90, 135)), name
    assert not selected('Advancing')
    result = check('Complete', 13, marks)
    assert int(result['grade']) == 10 - marks, result
    print('D03 OK:', 'mouse' if mouse else 'retry', 'with repeat inputs, 0.8 s hold, auto-advance, '
          'three equipment actions and handover.', result['grade'] + '/10')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--build', default=(root / 'Web/game-build.txt').read_text().strip())
    parser.add_argument('--name')
    parser.add_argument('--mouse', action='store_true', help='Click the correct choice on the first try.')
    args = parser.parse_args()
    name = args.name or ('ReasonMouse' if args.mouse else 'ReasonFeedback')
    flags = FLAGS.replace('-FieldMovies ', '')
    if args.mouse:
        flags += ' -FieldSeed=209'
    test(actions(args.mouse), args.build, name, flags=flags,
         size='1280x720', fps=20, seconds=160, profile=name)
    verify(root / 'Saved/FieldReview/Tests' / name, args.mouse)

