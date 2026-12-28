"""Chi Mai photo Reel: 26.4 s, silent. Cut to the recording started at 0:35.
usage: chi_mai_reel.py still OUT.jpg | render OUT.mp4"""
import sys, glob, subprocess
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps

SRC = '/mnt/project-files/uploads/hearth/'
W, H, FPS = 1080, 1920, 30
START = 35.0                                  # second of the song at frame 0
bar = lambda k: 38.86 + 1.874 * k - START     # measured bars, k=0 is the bass entry
END = bar(12)
PX, PY, PW, PH = 150, 390, 780, 975           # photo window, 4:5
SERIF = '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf'
SANS = '/usr/share/fonts/opentype/inter/Inter-ExtraLight.otf'
TABLE = 'f7295bf3'
# start, photo, horizontal centre of crop, exposure, field, ink, line, (zoom from, to)
S = [
 (0,       TABLE,      .50, 1.00, (205,194,176), (38,32,26),    'Someone said\nthey would come.', (1.00,1.05)),
 (bar(0),  '90e19569', .50, 1.05, (138,134,127), (24,23,22),    'The street waited.',             (1.00,1.07)),
 (bar(2),  '4ca8573a', .62, 1.00, (62,60,58),    (226,222,214), 'The lamps waited.',              (1.00,1.07)),
 (bar(4),  TABLE,      .50, .50,  (46,37,29),    (226,214,196), 'The coffee went cold.',          (1.06,1.11)),
 (bar(6),  '78a1d00d', .55, 1.05, (28,27,26),    (222,218,210), 'No one.',                        (1.00,1.04)),
 (bar(7),  '31f98b78', .50, 1.00, (21,21,21),    (222,218,210), 'No one.',                        (1.00,1.04)),
 (bar(8),  'c909edad', .62, 1.10, (15,15,16),    (222,218,210), 'No one.',                        (1.00,1.04)),
 (bar(9),  TABLE,      .50, .36,  (10,9,9),      (226,214,196), 'Chi mai.',                       (1.12,1.16)),
]
LAST_LINE = (bar(10), 'Who, ever?')
OUT_FROM, OUT_TO = bar(10), bar(11)           # the light leaves the window

def photo(pid, cx, ex):
    im = ImageOps.exif_transpose(Image.open(glob.glob(SRC + pid + '*')[0])).convert('RGB')
    a = np.asarray(im)
    rows = np.where((a.max(2) > 40).mean(1) > .02)[0]      # drop the screenshot's black bars
    a = a[rows[0] + 6: rows[-1] - 5]
    h, w = a.shape[:2]
    cw = min(w, int(h * .8)); ch = min(h, int(cw / .8))
    x = int(np.clip(cx * w - cw / 2, 0, w - cw)); y = (h - ch) // 2
    a = cv2.resize(a[y:y+ch, x:x+cw], (PW * 5 // 4, PH * 5 // 4), interpolation=cv2.INTER_LANCZOS4)
    if pid != TABLE:                                        # streets: silver
        g = cv2.cvtColor(a, cv2.COLOR_RGB2GRAY)
        a = np.dstack([g, g, (g * .97).astype(np.uint8)])
    t = np.arange(256) / 255.
    lut = np.clip(255 * (t * ex), 0, 255)
    return cv2.LUT(a, np.dstack([lut * k for k in ((1, 1, 1) if ex > .9 or pid != TABLE else (.96, .98, 1.08))]).clip(0, 255).astype(np.uint8))

def text_mask(line):
    m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); f = ImageFont.truetype(SERIF, 54)
    for i, l in enumerate(line.split('\n')):
        d.text((W / 2, 1462 + i * 70), l, font=f, fill=255, anchor='mm')
    return np.asarray(m)

def base(field, ink):
    im = Image.new('RGB', (W, H), field); d = ImageDraw.Draw(im); f = ImageFont.truetype(SANS, 19)
    c = tuple(int(a * .35 + b * .65) for a, b in zip(field, ink))
    d.text((90, 1640), 'Reeraa', font=f, fill=c, anchor='lm'); d.text((W - 90, 1640), 'CHI MAI', font=f, fill=c, anchor='rm')
    return np.asarray(im)

smooth = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
SC = [dict(t=s[0], im=photo(s[1], s[2], s[3]), bg=base(s[4], s[5]), ink=s[5], tm=text_mask(s[6]), z=s[7]) for s in S]
for a, b in zip(SC, SC[1:] + [dict(t=END)]): a['e'] = b['t']
last_mask = text_mask(LAST_LINE[1])
rng = np.random.default_rng(3)
GR = [cv2.GaussianBlur(rng.normal(0, 9, (PH, PW)).astype(np.float32), (0, 0), .7) for _ in range(6)]
GR = [(np.maximum(g, 0).astype(np.uint8), np.maximum(-g, 0).astype(np.uint8)) for g in GR]
GR = [(cv2.merge([p] * 3), cv2.merge([n] * 3)) for p, n in GR]

def put(fr, mask, ink, a):
    if a <= 0: return
    y0, y1 = 1420, 1580
    m = (mask[y0:y1, :, None].astype(np.float32) / 255) * a
    fr[y0:y1] = (fr[y0:y1] * (1 - m) + np.array(ink, np.float32) * m).astype(np.uint8)

def frame(t):
    i = max(k for k, s in enumerate(SC) if s['t'] <= t + 1e-6); s = SC[i]
    u = (t - s['t']) / (s['e'] - s['t']); z = s['z'][0] + (s['z'][1] - s['z'][0]) * u
    k = z * .8
    M = np.float32([[k, 0, PW / 2 - k * PW * .625], [0, k, PH / 2 - k * PH * .625]])
    p = cv2.warpAffine(s['im'], M, (PW, PH), flags=cv2.INTER_AREA if k < .8 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if i == len(SC) - 1: p = cv2.convertScaleAbs(p, alpha=1 - smooth((t - OUT_FROM) / (OUT_TO - OUT_FROM)))
    if i == 0: p = cv2.convertScaleAbs(p, alpha=1 - .15 * u)
    gp, gn = GR[int(t * 12) % 6]
    fr = s['bg'].copy(); fr[PY:PY+PH, PX:PX+PW] = cv2.subtract(cv2.add(p, gp), gn)
    if i == len(SC) - 1:
        put(fr, s['tm'], s['ink'], smooth((t - s['t']) / .5) * (1 - smooth((t - LAST_LINE[0] + .5) / .5)))
        put(fr, last_mask, s['ink'], smooth((t - LAST_LINE[0]) / .7))
    else:
        put(fr, s['tm'], s['ink'], 1 if i in (0, 5, 6) else smooth((t - s['t']) / .35))
    return fr

if sys.argv[1] == 'still':
    ts = [0, 3.5, 6, 9, 13, 16, 18, 20, 22, 23.5, 24.4, 26]
    sh = np.vstack([np.hstack([cv2.resize(frame(t), (400, 711), interpolation=cv2.INTER_AREA) for t in ts[r:r+4]]) for r in (0, 4, 8)])
    Image.fromarray(sh).save(sys.argv[2], quality=88)
else:
    p = subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
        '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-vf','scale=out_color_matrix=bt709:out_range=tv',
        '-c:v','libx264','-preset','medium','-crf','21','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:a','aac','-b:a','64k','-movflags','+faststart',sys.argv[2]], stdin=subprocess.PIPE)
    for n in range(round(END * FPS)): p.stdin.write(frame(n / FPS).tobytes())
    p.stdin.close(); sys.exit(p.wait())
