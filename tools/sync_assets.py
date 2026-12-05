#!/usr/bin/env python3
"""Keep assets-src/ in sync with the binary files in docs/assets/ and publish them.

The GitHub connector used for this repository can only write text files, so the
images and fonts are stored base64-encoded under assets-src/ and decoded by the
publishing workflow before the site is built.

Usage:
  python3 tools/sync_assets.py          # write the encoded copies and report
  python3 tools/sync_assets.py --push   # also push them to GitHub
"""
import base64
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'assets-src')
STATE = os.path.join(ROOT, '.sync-state.json')
OWNER = 'calercai2026-cpu'
REPO = 'xinpu-drying-website'
BINARY_DIRS = ('docs/assets/img', 'docs/assets/fonts')
BINARY_EXT = ('.webp', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.ico', '.woff2', '.woff', '.ttf')
MAX_BYTES = 0.45 * 1024 * 1024


def binaries():
    found = []
    for folder in BINARY_DIRS:
        base = os.path.join(ROOT, folder)
        for dirpath, _dirs, files in os.walk(base):
            for name in files:
                if not name.lower().endswith(BINARY_EXT):
                    continue  # text files such as the font licences are pushed as text
                full = os.path.join(dirpath, name)
                rel = os.path.relpath(full, ROOT).replace(os.sep, '/')
                found.append(rel)
    return sorted(found)


def encode(rel):
    data = open(os.path.join(ROOT, rel), 'rb').read()
    return base64.encodebytes(data).decode('ascii')


def main():
    push = '--push' in sys.argv
    os.makedirs(SRC, exist_ok=True)
    assets = binaries()
    wanted = {}
    changed = []
    for rel in assets:
        content = encode(rel)
        wanted['%s.b64' % rel] = content
        target = os.path.join(SRC, rel + '.b64')
        os.makedirs(os.path.dirname(target), exist_ok=True)
        old = None
        if os.path.exists(target):
            old = open(target, encoding='utf-8').read()
        if old != content:
            with open(target, 'w', encoding='utf-8') as fh:
                fh.write(content)
            changed.append(rel)
    removed = []
    for dirpath, _dirs, files in os.walk(SRC):
        for name in files:
            if not name.endswith('.b64'):
                continue
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, SRC).replace(os.sep, '/')
            if rel not in wanted:
                os.remove(full)
                removed.append(rel)
    manifest = ''.join(rel + '\n' for rel in assets)
    manifest_path = os.path.join(SRC, 'MANIFEST.txt')
    previous = open(manifest_path, encoding='utf-8').read() if os.path.exists(manifest_path) else None
    if previous != manifest:
        with open(manifest_path, 'w', encoding='utf-8') as fh:
            fh.write(manifest)
        changed.append('MANIFEST.txt')
    print('%d binary assets, %d updated, %d removed' % (len(assets), len(changed), len(removed)))
    for rel in changed[:20]:
        print('  updated %s' % rel)
    if len(changed) > 20:
        print('  ... and %d more' % (len(changed) - 20))
    if not push:
        print('run again with --push to publish the encoded copies to GitHub')
        return

    state = json.load(open(STATE)) if os.path.exists(STATE) else {'done': {}}
    items = []
    for rel, content in wanted.items():
        digest = hashlib.sha1(content.encode()).hexdigest()
        repo_path = 'assets-src/' + rel
        if state['done'].get(repo_path) != digest:
            items.append((repo_path, content, digest))
    items.append(('assets-src/MANIFEST.txt', manifest, hashlib.sha1(manifest.encode()).hexdigest()))
    batches = []
    current = []
    size = 0
    for rel, content, digest in items:
        n = len(content) + len(rel) + 40
        if current and (len(current) >= 400 or size + n > MAX_BYTES):
            batches.append(current)
            current = []
            size = 0
        current.append((rel, content, digest))
        size += n
    if current:
        batches.append(current)
    for index, batch in enumerate(batches):
        payload = {'owner': OWNER, 'repo': REPO, 'branch': 'main',
                   'message': 'Add encoded assets' if index == 0 else 'Add encoded assets (continued)',
                   'files': [{'path': rel, 'content': content} for rel, content, _ in batch]}
        args_file = os.path.join(ROOT, '.sync-push.json')
        with open(args_file, 'w', encoding='utf-8') as fh:
            json.dump(payload, fh, ensure_ascii=True)
        result = subprocess.run(['mcode-tools', 'connector', 'call', 'connector__github__push_files',
                                 '--args-file', args_file], capture_output=True, text=True)
        if result.returncode != 0:
            print('push failed:', (result.stdout or result.stderr)[-400:])
            sys.exit(1)
        for rel, _content, digest in batch:
            state['done'][rel] = digest
        with open(STATE, 'w') as fh:
            json.dump(state, fh)
        print('pushed batch %d/%d (%d files)' % (index + 1, len(batches), len(batch)))
    os.remove(args_file)
    print('encoded assets published')


if __name__ == '__main__':
    main()
