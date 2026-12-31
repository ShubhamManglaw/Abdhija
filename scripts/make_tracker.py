#!/usr/bin/env python3
"""Draw docs/tracker.png from docs/tracker.csv.

Set a task's status to todo, doing or done in the CSV, then run:
    python3 scripts/make_tracker.py
The first task that is not done is highlighted as NEXT.
"""
import csv
from datetime import date
from pathlib import Path
import textwrap

from PIL import Image, ImageDraw, ImageFont

DOCS = Path(__file__).resolve().parent.parent / 'docs'
FONTS = Path('/usr/share/fonts/truetype/dejavu')
W, MARGIN, GAP, CARD_H = 2800, 60, 16, 292
BG, INK, MUTED = '#F4F6F8', '#17212B', '#5A6875'
DONE, NEXT, LINE, WHITE = '#1E8E5A', '#D9580D', '#CBD3DA', '#FFFFFF'
ROWS = [
    ('START', 'Foundation', 0, 1),
    ('WEEK 1', 'ROS basics and simulator test', 1, 8),
    ('WEEK 2', 'Autopilot link and mission logic', 8, 15),
    ('WEEK 3', 'Arena, cameras and detection', 15, 22),
    ('WEEK 4', 'Full SAUVC mission', 22, 29),
    ('SPARE', 'Overruns, video, write-up', 29, 32),
]


def font(size, bold=False):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    return ImageFont.truetype(str(FONTS / name), size)


def wrapped(draw, xy, text, fnt, fill, chars, step):
    x, y = xy
    for line in textwrap.wrap(text, chars):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def card(draw, x, y, w, task, number, is_next):
    done = task['status'] == 'done'
    edge = DONE if done else NEXT if is_next else LINE
    fill = '#E6F4EC' if done else '#FFF1E6' if is_next else WHITE
    draw.rounded_rectangle((x, y, x + w, y + CARD_H), 14, fill=fill,
                           outline=edge, width=6 if is_next else 3)
    day = date.fromisoformat(task['date'])
    label = f'DAY {number}' if number else 'DAY 0'
    draw.text((x + 18, y + 16), label, font=font(24, True), fill=INK)
    draw.text((x + w - 18, y + 18), f'{day:%a} {day.day} {day:%b}',
              font=font(21), fill=MUTED, anchor='ra')
    state = ('DONE' if done else 'NEXT' if is_next
             else 'DOING' if task['status'] == 'doing' else '')
    draw.text((x + 18, y + 54), task['milestone'], font=font(24, True),
              fill=edge if edge != LINE else '#2563A8')
    if state:
        draw.text((x + w - 18, y + 54), state, font=font(22, True),
                  fill=edge if edge != LINE else '#2563A8', anchor='ra')
    wrapped(draw, (x + 18, y + 94), task['task'], font(24, True), INK, 21, 31)
    draw.line((x + 18, y + 196, x + w - 18, y + 196), fill=LINE, width=2)
    wrapped(draw, (x + 18, y + 208), task['done_when'], font(21), MUTED,
            25, 27)


def main():
    with open(DOCS / 'tracker.csv', newline='') as handle:
        tasks = list(csv.DictReader(handle))
    for task in tasks:
        if task['status'] not in ('todo', 'doing', 'done'):
            raise SystemExit(f"Bad status {task['status']!r} on {task['date']}")
    next_i = next((i for i, t in enumerate(tasks) if t['status'] != 'done'),
                  None)
    finished = sum(t['status'] == 'done' for t in tasks)

    row_h = CARD_H + 74
    top = 300
    image = Image.new('RGB', (W, top + row_h * len(ROWS) + 60), BG)
    draw = ImageDraw.Draw(image)
    draw.text((MARGIN, 44), 'ABDHIJA AUV: January tracker',
              font=font(56, True), fill=INK)
    draw.text((MARGIN, 120), 'Goal: a SAUVC 2027 mission running by itself in '
              'simulation by 31 January. About 5 hours a day.',
              font=font(28), fill=MUTED)
    bar = (MARGIN, 182, W - MARGIN, 214)
    draw.rounded_rectangle(bar, 16, fill='#DDE3E8')
    if finished:
        end = bar[0] + (bar[2] - bar[0]) * finished / len(tasks)
        draw.rounded_rectangle((*bar[:2], max(end, bar[0] + 32), bar[3]), 16,
                               fill=DONE)
    draw.text((MARGIN, 230), f'{finished} of {len(tasks)} days done',
              font=font(26, True), fill=DONE)
    text = 'All done' if next_i is None else (
        f"NEXT: {tasks[next_i]['milestone']}  {tasks[next_i]['task']}")
    draw.text((W - MARGIN, 230), text, font=font(28, True), fill=NEXT,
              anchor='ra')

    card_w = (W - 2 * MARGIN - 6 * GAP) // 7
    for row, (name, theme, first, last) in enumerate(ROWS):
        y = top + row * row_h
        draw.text((MARGIN, y), name, font=font(28, True), fill=INK)
        offset = draw.textlength(name, font=font(28, True)) + 20
        draw.text((MARGIN + offset, y + 2), theme, font=font(26), fill=MUTED)
        for col, i in enumerate(range(first, last)):
            card(draw, MARGIN + col * (card_w + GAP), y + 44, card_w,
                 tasks[i], i, i == next_i)
    lx = MARGIN + card_w + 60
    ly = top + 60
    for line, bold in (('How to read a card', True),
                       ('Bold: what to do that day. Below the line: the test '
                        'it must pass before it counts as done.', False),
                       ('Green: done.  Orange: do this next.  White: later.',
                        False),
                       ('GATE: a weekly checkpoint. If a gate fails, fix it or '
                        'cut scope before moving on.', False)):
        draw.text((lx, ly), line, font=font(28, bold),
                  fill=INK if bold else MUTED)
        ly += 52
    image.save(DOCS / 'tracker.png')
    print(f"Wrote {DOCS / 'tracker.png'}: {finished}/{len(tasks)} done")


if __name__ == '__main__':
    main()
