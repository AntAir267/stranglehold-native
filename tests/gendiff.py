"""Unified diffs of the functions whose translated C differs between two gen folders (comments and
   traced stores ignored): python3 tests/gendiff.py <old gen> <new gen> <file of hex addresses>"""
import difflib, glob, re, sys
start = re.compile(r'^/\* ([0-9a-f]{8}) \*/$')
traced = re.compile(r'\b(W8|W16|W32|W64|WF32|WF64|W128)T\(0x[0-9a-f]+, ')
comment = re.compile(r'/\*.*?\*/')
want = set(open(sys.argv[3]).read().split())
def bodies(gen):
    out = {}
    for path in sorted(glob.glob(gen + '/code_*.c')):
        cur = None
        for line in open(path, errors='replace'):
            m = start.match(line.rstrip('\n'))
            if m:
                cur = m.group(1) if m.group(1) in want else None
                if cur: out[cur] = []
            elif cur:
                t = traced.sub(lambda m: m.group(1) + '(', comment.sub('', line)).strip()
                if t: out[cur].append(t)
    return out
a, b = bodies(sys.argv[1]), bodies(sys.argv[2])
for f in sorted(want):
    print('=====', f, len(a[f]), len(b[f]))
    for l in difflib.unified_diff(a[f], b[f], lineterm='', n=0):
        if l[:3] not in ('+++', '---') and l[:2] != '@@': print(l[:200])
