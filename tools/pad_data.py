"""The setup's step for the controller data (upkpatch.py): made in a work folder first, then put into the user folder,
where the game reads it before its own files. A file there that is neither the same nor one of the last setup's is the
player's: it is kept beside the new one as NAME.kept-N.

    pad_data.py GAME USER WORK
"""
import hashlib
import os
import shutil
import subprocess
import sys

LIST = '.pad-data-made-by-setup'


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def main():
    game, user, work = sys.argv[1:4]
    shutil.rmtree(work, ignore_errors=True)
    os.makedirs(work)
    here = os.path.dirname(os.path.abspath(__file__))
    subprocess.run([sys.executable, '-B', os.path.join(here, 'upkpatch.py'), game, work], check=True)
    made = {}
    listed = os.path.join(user, LIST)
    if os.path.isfile(listed) and not os.path.islink(listed):
        with open(listed, encoding='utf-8') as f:
            made = {n: h for h, n in (line.rstrip('\n').split(' ', 1) for line in f if ' ' in line)}
    new = {}
    for folder, dirs, names in os.walk(work):
        dirs.sort()
        rel = os.path.relpath(folder, work)
        to = os.path.join(user, rel)
        if rel != '.' and os.path.islink(to):
            sys.exit('%s is a link: move it away first (setup writes files there)' % to)
        os.makedirs(to, exist_ok=True)
        for n in sorted(names):
            src, dst, key = os.path.join(folder, n), os.path.join(to, n), os.path.normpath(os.path.join(rel, n))
            new[key] = sha(src)
            if os.path.lexists(dst):
                known = os.path.isfile(dst) and not os.path.islink(dst) and sha(dst) in (new[key], made.get(key))
                if not known:
                    k = 1
                    while os.path.lexists('%s.kept-%d' % (dst, k)):
                        k += 1
                    os.rename(dst, '%s.kept-%d' % (dst, k))
                    print('kept: %s.kept-%d' % (key, k))
            shutil.copyfile(src, dst + '.new')
            os.replace(dst + '.new', dst)
    with open(listed + '.new', 'w', encoding='utf-8') as f:
        f.writelines('%s %s\n' % (h, n) for n, h in sorted(new.items()))
    os.replace(listed + '.new', listed)
    shutil.rmtree(work, ignore_errors=True)
    print('controller data: %d files' % len(new))


if __name__ == '__main__':
    main()
