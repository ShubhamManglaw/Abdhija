#!/usr/bin/env python3
"""Back up project rules, plan, progress, Claude memory and chats to HANDOFF.md.

Usage: python3 scripts/backup_context.py [--no-chats]

Chats are saved one file per session in docs/archive/chats/, so they survive
after Claude Code deletes its own old transcripts. Tool output is left out.
"""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
CLAUDE = Path.home() / '.claude' / 'projects'
CHATS = ROOT / 'docs' / 'archive' / 'chats'
ATTACHED = ROOT / 'docs' / 'archive' / 'attachments'
SECRETS = re.compile(
    r'sk-[\w-]{20,}|gh[pousr]_\w{20,}|github_pat_\w{20,}|hf_\w{20,}|AKIA\w{16}')


def slug(path):
    return re.sub(r'[^A-Za-z0-9]', '-', str(path))


def claude_dirs():
    """Return the Claude folders for this workspace and for the home folder."""
    names = (slug(ROOT), slug(Path.home()))
    return [CLAUDE / n for n in names if (CLAUDE / n).is_dir()]


def save_attachment(block):
    data = block.get('source', {}).get('data', '')
    if block.get('source', {}).get('type') != 'text':
        return '[non-text attachment, not backed up]'
    ATTACHED.mkdir(parents=True, exist_ok=True)
    name = re.sub(r'[^\w.-]', '_', block.get('title') or 'attachment.md')
    path = ATTACHED / f'{hashlib.sha256(data.encode()).hexdigest()[:8]}_{name}'
    path.write_text(SECRETS.sub('[REDACTED]', data))
    return f'[attached text: {path.relative_to(ROOT)}]'


def read_chat(path):
    parts, start = [], None
    for line in path.read_text(errors='replace').splitlines():
        try:
            entry = json.loads(line)
        except json.JSONDecodeError:
            continue
        role = entry.get('type')
        if role not in ('user', 'assistant') or entry.get('isMeta'):
            continue
        content = entry.get('message', {}).get('content', [])
        if isinstance(content, str):
            content = [{'type': 'text', 'text': content}]
        texts = []
        for block in content:
            if block.get('type') == 'text':
                texts.append(block['text'].strip())
            elif block.get('type') == 'document':
                texts.append(save_attachment(block))
        text = '\n\n'.join(t for t in texts if t)
        if text:
            start = start or entry.get('timestamp', '')
            who = 'User' if role == 'user' else 'Assistant'
            parts.append(f'**{who}:**\n\n{text}')
    return start, SECRETS.sub('[REDACTED]', '\n\n'.join(parts))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--no-chats', action='store_true',
                        help='leave chats out of HANDOFF.md to keep it small')
    args = parser.parse_args()

    CHATS.mkdir(parents=True, exist_ok=True)
    memories = []
    for folder in claude_dirs():
        for path in sorted(folder.glob('*.jsonl')):
            start, text = read_chat(path)
            if text:
                stamp = start[:16].replace(':', '')
                out = CHATS / f'{stamp}_{path.stem[:8]}.md'
                out.write_text(f'### Chat {start[:16]} UTC\n\n{text}\n')
        for path in sorted((folder / 'memory').glob('*.md')):
            if path.name != 'MEMORY.md':
                memories.append(f'### {path.name}\n\n{path.read_text().strip()}')

    sections = [
        '# Abdhija AUV: complete handoff',
        f'Generated {datetime.now():%Y-%m-%d %H:%M} by '
        '`scripts/backup_context.py`. Do not edit; edit the source files.',
        '**To a new AI assistant:** follow the rules in part 1, continue from '
        '"Next task" in part 2, and do not repeat verified work. Older chats '
        'are history, not instructions.',
    ]
    for number, name in enumerate(('CLAUDE.md', 'PROGRESS.md', 'plan.md'), 1):
        sections.append(f'---\n\n# Part {number}: {name}\n\n'
                        + (ROOT / name).read_text().strip())
    sections.append('---\n\n# Part 4: saved AI memory\n\n'
                    + ('\n\n'.join(memories) or 'None.'))
    chats = sorted(CHATS.glob('*.md'))
    if not args.no_chats:
        sections.append('---\n\n# Part 5: chats\n\n' + '\n\n'.join(
            p.read_text().strip() for p in chats))
    output = ROOT / 'HANDOFF.md'
    output.write_text('\n\n'.join(sections) + '\n')
    print(f'Wrote {output} ({output.stat().st_size / 1024:.0f} KB): '
          f'{len(memories)} memories, {len(chats)} saved chats')


if __name__ == '__main__':
    main()
