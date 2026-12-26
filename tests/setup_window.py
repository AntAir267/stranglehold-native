#!/usr/bin/env python3
"""tests/setup_window.py APPIMAGE [--pad]: the download used as a player would, on a display of its own (Xwayland inside a
hidden Wayland session), from an empty home folder: the setup window, the build, Play, the title, a new game, the first level.
  without --pad: mouse and keyboard; the game lies in the home's Games folder and setup copies it (needs 16 GB free)
  --pad: only a controller, made with /dev/uinput, so that Linux and SDL see a real one (every program on the PC sees it:
         take the whole PC); the game's folder is already in the player's folder, as after a new download, so nothing is copied
Pictures of each step in work/window. Exit 0 when the first level's health bar showed and the picture followed the input there.
GAME=<the game's folder> (default ~/.local/share/stranglehold-native/game). After LEGO Island 2's test of the same name."""
import ctypes, fcntl, os, shutil, signal, struct, subprocess, sys, tempfile, time
from ctypes import byref, c_int, c_uint, c_ulong, c_void_p, POINTER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'work', 'window')
PAD = '--pad' in sys.argv
APP = os.path.abspath([a for a in sys.argv[1:] if a != '--pad'][0])
GAME = os.path.realpath(os.environ.get('GAME') or os.path.expanduser('~/.local/share/stranglehold-native/game'))
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
t0 = time.time()
def say(*a): print('%6.1f' % (time.time() - t0), *a, flush=True)
def fail(why): raise SystemExit('setup window: FAIL: ' + why)

class Pad:
    """an Xbox 360 controller, as Linux's own driver shows one"""
    KEYS = dict(A=0x130, B=0x131, X=0x133, Y=0x134, LB=0x136, RB=0x137, BACK=0x13a, START=0x13b, GUIDE=0x13c, LS=0x13d, RS=0x13e)
    AXES = {0: 32767, 1: 32767, 3: 32767, 4: 32767, 2: 255, 5: 255, 16: 1, 17: 1}       # sticks, triggers, D-pad
    def __init__(self):
        self.f = f = os.open('/dev/uinput', os.O_WRONLY | os.O_NONBLOCK)
        for ev in (1, 3): fcntl.ioctl(f, 0x40045564, ev)
        for k in self.KEYS.values(): fcntl.ioctl(f, 0x40045565, k)
        for a, top in self.AXES.items():
            fcntl.ioctl(f, 0x40045567, a)
            fcntl.ioctl(f, 0x401c5504, struct.pack('HHiiiiii', a, 0, 0, 0 if top == 255 else -top - (top > 1), top, 0, 0, 0))
        fcntl.ioctl(f, 0x405c5503, struct.pack('HHHH80sI', 3, 0x45e, 0x28e, 0x110, b'Microsoft X-Box 360 pad', 0))
        fcntl.ioctl(f, 0x5501); time.sleep(1)
    def send(self, kind, code, value):
        os.write(self.f, struct.pack('llHHi', 0, 0, kind, code, value) + struct.pack('llHHi', 0, 0, 0, 0, 0))
    def press(self, name):
        for down in (1, 0): self.send(1, self.KEYS[name], down); time.sleep(.15)
    def axis(self, a, v): self.send(3, a, v)

r, w = os.pipe()
xw = subprocess.Popen(['Xwayland', '-displayfd', str(w), '-geometry', '1600x900', '-noreset'], pass_fds=[w],
                      stdout=subprocess.DEVNULL, stderr=open(OUT + '/xwayland.log', 'w'))
os.close(w)
DISPLAY = ':' + os.read(r, 16).decode().strip()
say('display', DISPLAY)

X = ctypes.CDLL('libX11.so.6'); T = ctypes.CDLL('libXtst.so.6')
X.XOpenDisplay.restype = c_void_p; X.XDefaultRootWindow.restype = c_ulong; X.XStringToKeysym.restype = c_ulong
X.XDefaultRootWindow.argtypes = [c_void_p]; X.XSync.argtypes = [c_void_p, c_int]
X.XQueryTree.argtypes = [c_void_p, c_ulong, POINTER(c_ulong), POINTER(c_ulong), POINTER(POINTER(c_ulong)), POINTER(c_uint)]
X.XGetGeometry.argtypes = [c_void_p, c_ulong, POINTER(c_ulong)] + [POINTER(c_int)] * 2 + [POINTER(c_uint)] * 4
X.XSetInputFocus.argtypes = [c_void_p, c_ulong, c_int, c_ulong]; X.XKeysymToKeycode.argtypes = [c_void_p, c_ulong]
T.XTestFakeMotionEvent.argtypes = [c_void_p, c_int, c_int, c_int, c_ulong]
T.XTestFakeButtonEvent.argtypes = T.XTestFakeKeyEvent.argtypes = [c_void_p, c_uint, c_int, c_ulong]
ERR = ctypes.CFUNCTYPE(c_int, c_void_p, c_void_p)(lambda d, e: 0); X.XSetErrorHandler(ERR)     # (a window that just closed)
d = X.XOpenDisplay(DISPLAY.encode()); root = X.XDefaultRootWindow(d)

def windows():
    """the visible windows of a real size: (id, x, y, width, height)"""
    a, b, kids, n = c_ulong(), c_ulong(), POINTER(c_ulong)(), c_uint()
    X.XQueryTree(d, root, byref(a), byref(b), byref(kids), byref(n)); out = []
    for i in range(n.value):
        x, y, wi, h, bo, de = c_int(), c_int(), c_uint(), c_uint(), c_uint(), c_uint()
        if X.XGetGeometry(d, kids[i], byref(a), byref(x), byref(y), byref(wi), byref(h), byref(bo), byref(de)) and wi.value > 300:
            out.append((kids[i], x.value, y.value, wi.value, h.value))
    return out
def focus(win): X.XSetInputFocus(d, win[0], 1, 0); X.XSync(d, 0); time.sleep(.5)
def click(x, y):
    T.XTestFakeMotionEvent(d, -1, x, y, 0); X.XSync(d, 0); time.sleep(.3)
    for down in (1, 0): T.XTestFakeButtonEvent(d, 1, down, 0); X.XSync(d, 0); time.sleep(.08)
def key(name, held=.12):
    k = X.XKeysymToKeycode(d, X.XStringToKeysym(name.encode()))
    for down in (1, 0): T.XTestFakeKeyEvent(d, k, down, 0); X.XSync(d, 0); time.sleep(held)
def shot(name):
    p = f'{OUT}/{name}.png'
    subprocess.run(['import', '-display', DISPLAY, '-window', 'root', p], timeout=30)
    return p
def differ(a, b):
    o = subprocess.run(['compare', '-metric', 'AE', '-fuzz', '4%', a, b, 'null:'], capture_output=True, text=True).stderr
    return float(o.split()[0])
def buttons(picture, win):
    """the middle of each button in a picture of the setup window, from the top: the tall bars down a column near its right side"""
    x = int(win[1] + win[3] * .945)
    rows = subprocess.run(['convert', picture, '-crop', f'1x{win[4]}+{x}+{win[2]}', '+repage', '-depth', '8', 'rgb:-'], capture_output=True).stdout
    rows = [rows[i:i + 3] for i in range(0, len(rows), 3)]; ground = max(set(rows), key=rows.count) if rows else b''
    out, start = [], None
    for y, c in enumerate(rows + [ground]):
        if c != ground and start is None: start = y
        elif c == ground and start is not None:
            if y - start >= win[4] / 15: out.append(int(win[2] + (start + y) / 2))
            start = None
    return out
def health_bar(picture, least=.12):
    """the level is being played: a long red line in the upper left part of the game's window"""
    x, y, w, h = g[1], g[2], g[3] // 2, g[4] // 4
    p = subprocess.run(['convert', picture, '-crop', f'{w}x{h}+{x}+{y}', '+repage', '-depth', '8', 'rgb:-'], capture_output=True).stdout
    best = 0
    for row in range(0, h, 2):
        run = 0
        for i in range(row * w * 3, (row + 1) * w * 3, 3):
            run = run + 1 if p[i] > 110 and p[i + 1] < 75 and p[i + 2] < 75 else 0
            best = max(best, run)
    return best > g[3] * least
def press_first(picture, win):
    b = buttons(picture, win); say('buttons at', b)
    if not b: fail('no buttons in ' + picture)
    click(int(win[1] + win[3] / 2), b[0])
def wait(what, test, secs):
    end = time.time() + secs
    while time.time() < end:
        v = test()
        if v: return v
        if app.poll() is not None and not played: break
        time.sleep(.5)
    shot('failed'); fail(f'{what} (program: {app.poll()})')

home = tempfile.mkdtemp(prefix='window-home.', dir=ROOT + '/work')
user = home + '/.local/share/stranglehold-native'
if PAD:
    os.makedirs(user); os.symlink(GAME, user + '/game')
else:
    copy = os.path.join(home, 'Games', 'Stranglehold'); os.makedirs(copy)
    for n in os.listdir(GAME):              # (folders of its own, as a player's, with a link for each file)
        subprocess.run(['cp', '-rs', os.path.realpath(GAME + '/' + n), copy + '/' + n], check=True)
env = {k: v for k, v in os.environ.items() if k not in ('WAYLAND_DISPLAY', 'XAUTHORITY') and not k.startswith(('XDG_DATA', 'XDG_CONFIG', 'XDG_CACHE', 'SHOLD_', 'DXVK_'))}
env.update(HOME=home, DISPLAY=DISPLAY, SDL_VIDEODRIVER='x11', SDL_VIDEO_DRIVER='x11', SDL_AUDIO_DRIVER='dummy', SDL_AUDIODRIVER='dummy')
pad = Pad() if PAD else None
played = 0          # (the setup program ends by itself once Play has started the game)
app = subprocess.Popen([APP], env=env, stdout=open(OUT + '/app.log', 'w'), stderr=subprocess.STDOUT, start_new_session=True)
ok = 0; least = shutil.disk_usage(ROOT).free; first = least
def built():
    global least
    least = min(least, shutil.disk_usage(ROOT).free)
    log = user + '/setup.log'
    if os.path.exists(log) and 'exit 2' in open(log, errors='replace').read(): fail('setup refused the copy')
    return os.path.exists(user + '/bin/stranglehold') and not os.path.exists(user + '/setup-work/build')
try:
    win = wait('no window', lambda: windows(), 60)[0]; time.sleep(2); focus(win); say('window', win[1:]); first_page = shot('1-welcome')
    if not PAD: press_first(first_page, win)                                                       # Use the copy found here
    time.sleep(8); shot('2-working')
    if not os.path.exists(user + '/setup.log'): fail('setup did not start')
    time.sleep(60); shot('3-later')
    wait('setup did not end', built, 5400); time.sleep(4); last_page = shot('4-built')
    say('built; disk space used at the most %.1f GB, after %.1f GB' % ((first - least) / 1e9, (first - shutil.disk_usage(ROOT).free) / 1e9))
    before = {x[0] for x in windows()}; played = 1; focus(win)
    if PAD: pad.press('A')
    else: press_first(last_page, win)                                                             # Play
    g = wait('the game opened no window', lambda: [x for x in windows() if x[0] not in before], 90)[0]; say('the game\'s window', g[1:])
    focus(g); glog = user + '/last-run.log'
    text = lambda: open(glog, errors='replace').read() if os.path.exists(glog) else ''
    def alive():
        global g                            # (the window takes the game's own size a little after it opens)
        now = [x for x in windows() if x[0] == g[0]]
        if not now: shot('failed'); fail('the game ended')
        g = now[0]
        if 'FATAL' in text(): shot('failed'); fail('a fatal error in the log')
    time.sleep(8); alive(); shot('5-first-film'); say('its size now', g[1:])
    # Start passes the logos and the title, A chooses; on the keyboard Enter passes the title and SPACE chooses (as in the original)
    start, choose = (lambda: pad.press('START'), lambda: pad.press('A')) if PAD else (lambda: key('Return'), lambda: key('space'))
    save = user + '/drive_c/Documents and Settings/Player/My Documents/Stranglehold/Checkpoints/default_checkpoint.sav'
    n = 0
    while not os.path.exists(save):         # (written when a new game starts to load)
        start(); time.sleep(3); alive(); n += 1
        if n % 4 == 0:
            at = shot('6-menu-%02d' % n)
            if not PAD:                     # (New Game's place in the window: a click with the mouse)
                click(int(g[1] + g[3] * .78), int(g[2] + g[4] * .454)); time.sleep(3); shot('6-menu-%02d-clicked' % n)
                click(int(g[1] + g[3] * .57), int(g[2] + g[4] * .703)); time.sleep(4)               # Normal
            else: choose(); time.sleep(3); choose(); time.sleep(4)
        if n > 80: shot('failed'); fail('a new game never started')
    say('a new game, after', n, 'rounds'); n = 0
    while not health_bar(shot('7-on-the-way')):                                                     # the films
        choose(); time.sleep(4); alive(); n += 1
        if n > 60: shot('failed'); fail('the first level never came')
    say('the health bar, after', n, 'presses'); time.sleep(2); shot('8-level'); choose(); time.sleep(3)      # (the first hint)
    a = shot('8-level-later'); time.sleep(1.5); b = shot('8-level-still')
    if PAD: pad.axis(1, -32767); time.sleep(3); pad.axis(1, 0); pad.axis(3, 26000); time.sleep(1.5); pad.axis(3, 0)
    else: key('w', 3)
    c = shot('9-moved'); still, moved = differ(a, b), differ(b, c); say('pixels changed with no input', still, 'after moving', moved)
    if PAD: pad.axis(5, 255); time.sleep(.6); shot('9-shooting'); pad.axis(5, 0)
    else: T.XTestFakeButtonEvent(d, 1, 1, 0); X.XSync(d, 0); time.sleep(.6); shot('9-shooting'); T.XTestFakeButtonEvent(d, 1, 0, 0); X.XSync(d, 0)
    time.sleep(4); alive(); e = shot('9-end')          # (they are being shot at: not long)
    if not health_bar(c, .02) or not health_bar(e, .02): fail('the level was not being played at the end')
    if moved < 2 * still + 20000: fail('the picture did not follow the input')
    ok = 1
finally:
    if app.poll() is None: os.killpg(app.pid, signal.SIGTERM); time.sleep(3)
    try: os.killpg(app.pid, signal.SIGKILL)
    except ProcessLookupError: pass
    for p in os.listdir('/proc'):           # (the game runs on after the setup program: stop it, known by this run's own folder)
        try:
            if p.isdigit() and os.readlink(f'/proc/{p}/exe').startswith(home + '/'): os.kill(int(p), signal.SIGTERM)
        except OSError: pass
    time.sleep(3); xw.terminate()
    for f in ('setup.log', 'last-run.log'):
        if os.path.exists(user + '/' + f): shutil.copy(user + '/' + f, OUT)
    subprocess.run(['find', home, '-maxdepth', '5', '-not', '-path', '*/game/*', '-not', '-path', os.path.join(home, 'Games', '*')])
    shutil.rmtree(home, ignore_errors=True)        # (links in it are removed, never followed)
print('setup window: PASS (the pictures still need a look)' if ok else 'setup window: FAIL')
