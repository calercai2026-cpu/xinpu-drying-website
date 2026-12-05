#!/usr/bin/env python3
"""Publish the built site or its assets to a remote server.

The images are processed locally (uniform covers, WebP, byte budgets) and the
build writes docs/assets-manifest.json, so the upload is a short, verifiable
file list instead of a full re-upload.

Usage:
  python3 tools/deploy_assets.py --host user@server --path /var/www/xinpu --scope site
  python3 tools/deploy_assets.py --host user@server --path /var/www/xinpu --scope assets --dry-run
  python3 tools/deploy_assets.py --list            # show what would be uploaded
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
MANIFEST = os.path.join(DOCS, 'assets-manifest.json')


def manifest():
    if not os.path.exists(MANIFEST):
        raise SystemExit('run "python3 src/build.py" first: %s is missing' % MANIFEST)
    with open(MANIFEST, encoding='utf-8') as fh:
        return json.load(fh)


def verify(entries):
    broken = []
    for item in entries:
        full = os.path.join(DOCS, item['path'])
        if not os.path.exists(full):
            broken.append(item['path'] + ' (missing)')
            continue
        data = open(full, 'rb').read()
        if hashlib.sha256(data).hexdigest() != item['sha256']:
            broken.append(item['path'] + ' (checksum mismatch)')
    return broken


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', help='remote target, for example deploy@203.0.113.10')
    ap.add_argument('--path', help='remote directory, for example /var/www/xinpu')
    ap.add_argument('--scope', choices=['assets', 'site'], default='assets')
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--list', action='store_true', dest='show_list')
    ap.add_argument('--no-verify', action='store_true')
    args = ap.parse_args()

    data = manifest()
    entries = data['files']
    if not args.no_verify:
        broken = verify(entries)
        if broken:
            print('verification failed:')
            for line in broken[:20]:
                print('  ' + line)
            sys.exit(1)
    total = sum(item['bytes'] for item in entries)
    print('manifest: %d files, %.1f MB (verified)' % (len(entries), total / 1048576))

    if args.show_list:
        for item in entries:
            print('%9d  %s' % (item['bytes'], item['path']))
        return

    if not args.host or not args.path:
        raise SystemExit('--host and --path are required (or use --list)')

    listing = os.path.join(ROOT, '.deploy-files.txt')
    if args.scope == 'assets':
        paths = [item['path'] for item in entries]
    else:
        paths = []
        for dirpath, _dirs, files in os.walk(DOCS):
            for name in files:
                full = os.path.join(dirpath, name)
                paths.append(os.path.relpath(full, DOCS).replace(os.sep, '/'))
        paths.sort()
    with open(listing, 'w', encoding='utf-8') as fh:
        fh.write('\n'.join(paths) + '\n')

    command = ['rsync', '-avz', '--checksum', '--files-from=' + listing]
    if args.dry_run:
        command.append('--dry-run')
    command += [DOCS + '/', '%s:%s/' % (args.host, args.path.rstrip('/'))]
    print('rsync %s scope=%s -> %s:%s' % ('(dry run)' if args.dry_run else '', args.scope, args.host, args.path))
    result = subprocess.run(command, capture_output=True, text=True)
    os.remove(listing)
    print(result.stdout[-4000:] if result.stdout else '', end='')
    if result.returncode != 0:
        print(result.stderr[-2000:], file=sys.stderr)
        sys.exit(result.returncode)
    print('done')


if __name__ == '__main__':
    main()
