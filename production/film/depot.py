"""FI: the supply depot at Midland burning, the helocraft getting out (ch 15, 19, 44: three moments in one)."""
from craft import *; from gasvol import gasvol
shot, args = sys.argv[1], sys.argv[2:]; r = random.Random(19); reset(['site', 'land', 'fx', 'lights', 'hidden', 'furn', 'craft']); C['hidden'].hide_render = True; n = 48; stage(float(os.environ.get('EV', '.0')), 110, .015, .5); s = bpy.context.scene
import re; exec(re.search(r'^def spot\(.*?(?=^\S)', open(f'{W}/film/fresh.py').read(), re.S | re.M).group(0))
gradient_sky([(0, (.085, .032, .016)), (.10, (.030, .018, .018)), (.45, (.006, .008, .014)), (1, (.003, .005, .010))], .9)
asp = over(scan('asp', 'asphalt_02', 3.4, .03, (.62, .60, .60), rough=.62), (.012, .012, .013), .46, .60, .12, .9, .03); stl = over(scan('stl', 'rusty_painted_metal', 2.2, .01, (.30, .27, .25), metal=.35, sat=.5), (.012, .010, .009), .40, .62, .5, .95); cor = over(scan('cor', 'container_side', 5.2, .05, (.34, .31, .29), metal=.3, sat=.5), (.010, .009, .008), .36, .58, .25, .97); con = over(scan('con', 'container_side', 5.2, .06, (.50, .20, .12), metal=.25), (.02, .015, .012), .5, .7, .3, .8); con2 = over(scan('con2', 'container_side', 5.2, .06, (.16, .24, .30), metal=.25), (.02, .015, .012), .5, .7, .3, .8); char = pm('char', (.010, .009, .008), .85)
box('yard', (-500, -200, -.3), (500, 700, 0), asp, 'land'); boxes('joint', [((x, 120, .004), (.05, 640, .008), 0) for x in range(-120, 121, 8)], char, 'land')
# the burned hall: portal frames every seven metres, the roof down in the middle, sheets hanging off the walls
X0, X1, Y0, Y1, EA, RI = -62, 58, 74, 112, 10.5, 15.0; F_, sag = [], lambda x: max(0, 1 - abs(x + 4) / 26) * 8.5
for i, x in enumerate(np.arange(X0, X1 + .1, 7.5)):
    dz = sag(x) * r.uniform(.8, 1.15); w = .34; ln = r.uniform(-.5, .5) * (1 if dz > 1 else .25)
    for y in (Y0, Y1): tube('col', [(x, y, 0), (x + ln * .4, y, EA * .6), (x + ln, y, EA - dz * .25)], w * .62, stl, 'site', 6)
    mid = ((Y0 + Y1) / 2, RI - dz); tube('raf', [(x + ln, Y0, EA - dz * .25), (x + ln * 1.6, (Y0 + mid[0]) / 2, (EA + mid[1]) / 2 - dz * .2), (x + ln * 2, mid[0], mid[1])], w * .5, stl, 'site', 6); tube('raf', [(x + ln * 2, mid[0], mid[1]), (x + ln * 1.4, (Y1 + mid[0]) / 2, (EA + mid[1]) / 2 - dz * .1), (x + ln, Y1, EA)], w * .5, stl, 'site', 6)
    if i: [tube('pur', [(px + pl, Y0 + q * (Y1 - Y0), z0), (x + ln, Y0 + q * (Y1 - Y0) + r.uniform(-.4, .4), z1)], .10, stl, 'site', 5) for q in (.0, .12, .25, .38) for z0, z1 in ((EA + (RI - EA) * q * 2 - pz * (.25 + q * 1.5), EA + (RI - EA) * q * 2 - dz * (.25 + q * 1.5)),) if r.random() < .86]; [tube('girt', [(px + pl * z / EA, Y0, z), (x + ln * z / EA, Y0, z + r.uniform(-.15, .15))], .08, stl, 'site', 5) for z in (2.6, 5.4, 8.2) if r.random() < .9]
    px, pl, pz = x, ln, dz
for i, x in enumerate(np.arange(X0 + .1, X1 - 1, 1.25)):
    if r.random() < .30 + .35 * (abs(x + 4) < 30): continue
    top = r.choice([EA - .3, EA - .3, 8.2, 5.4]) - sag(x) * .25; bot = 0 if r.random() < .8 else r.uniform(1, 3); obox('sheet', (x + .6, Y0 - .16 - r.random() * .25, (top + bot) / 2), (1.24, .05, top - bot), r.uniform(-.10, .10), cor, 'site', 0)
for x, y, a, m in ((-46, 58, .04, con), (-39, 60, -.12, con2), (-41, 58.5, .0, con), (33, 57, .10, con2), (41, 60, -.05, con), (48, 58, .3, con2), (-22, 66, .02, con2), (18, 67, .5, con)): obox('ctr', (x, y, 1.3), (6.06, 2.44, 2.59), a, m, 'site', .03)
obox('ctr', (-42, 59, 3.92), (6.06, 2.44, 2.59), .16, con2, 'site', .03); [obox('rub', (r.uniform(-50, 50), r.uniform(63, 73), r.uniform(.1, .5)), (r.uniform(.5, 3.5), r.uniform(.2, 1.2), r.uniform(.1, .7)), r.uniform(0, 3), r.choice([char, cor, stl]), 'site', .02) for _ in range(150)]
for x in (-78, -30, 26, 82): tube('pole', [(x, 131, 0), (x + .2, 131, 13)], .17, char, 'site', 8); boxes('arm', [((x + .2, 131, 12.2), (3.0, .14, .14), 0)], char, 'site')
[tube('wire', [(a + t * (b - a), 131, 12.4 - 6.4 * t * (1 - t)) for t in np.linspace(0, 1, 12)], .022, char, 'site', 4) for a, b in ((-78, -30), (-30, 26), (26, 82))]
# the fire, simulated: two copies of one hour of burning, a second apart, so they do not match
gasvol('fireA', 'depot', (-8, 93, -5.2), 1.0, 0.0, 0, 1.0, .26, (.075, .062, .055), float(os.environ.get('HE', '2.7')), .16, None, 1.5)
c_ = s.cycles; c_.volume_biased = True; c_.volume_step_rate = 1.0; c_.volume_max_steps = 200; c_.volume_bounces = 1
def flick(x, y, z, p, k, rad=5, col=(1, .40, .11)): lt = point('fl', (x, y, z), 1, rad, col); key(lt.data, 'energy', [(f, p * (1 + .22 * math.sin(f * 1.1 + k) + .14 * math.sin(f * 2.7 + 2 * k))) for f in range(-1, n + 2)]); lin(lt.data)
for k, (x, p) in enumerate(((-38, 7e4), (-10, 1.2e5), (14, 7e4))): flick(x, 88, 14, p * float(os.environ.get('FP', '.55')), k, 6); flick(x + 6, 90, 34, p * .5, k + 3, 9, (1, .33, .08))
# sparks: drawn long by the shutter as they ride the heat
for g_ in range(9):
    d_ = ball('em', (0, 0, 0), .011, emit(f'em{g_}', (1, .42, .10), r.uniform(120, 380)), 'hidden', 5).data; P = [(r.gauss(-10, 20), r.uniform(62, 108), abs(r.gauss(16, 14))) for _ in range(26)] + [(r.gauss(4, 16), r.uniform(8, 60), abs(r.gauss(9, 7))) for _ in range(6)]; q = scatter('embers', P, [0] * len(P), [r.uniform(.5, 1.5) for _ in P], d_, 'fx'); vx, vz = r.uniform(10, 26), r.uniform(9, 26); a = r.uniform(0, 6)
    for f in range(-1, n + 2, 3): q.location = (vx * f / 24 + math.sin(f * .16 + a) * .9, math.cos(f * .13 + a) * .8, vz * f / 24 + math.sin(f * .21 + a) * .7); q.keyframe_insert('location', frame=f)
# the craft: nose to the right and a little toward us, lifting out of its own spray
e, nac = helocraft('craft', 1.42, n)
for f in range(-1, n + 1): t = max(0, f) / n; e.location = (mix(-3.0, 8.0, t ** 1.5), mix(27, 22, t), mix(2.4, 10.5, ease(t) * .55 + t * .45)); e.rotation_euler = (math.radians(mix(2, 9, ease(t))), math.radians(mix(-3, 7, ease(t))), math.radians(mix(-24, -14, t))); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
lin(e)
for na in nac: [(setattr(na, 'rotation_euler', (0, math.radians(a), 0)), na.keyframe_insert('rotation_euler', frame=f)) for f, a in ((-1, 0), (14, 2), (n, 24))]
area('moon', (-34, -46, 46), 42000, 14, (.46, .64, 1), rot=(math.radians(47), 0, math.radians(-36))); area('front', (26, -20, 5), 5200, 5, (.62, .76, 1), rot=(math.radians(82), 0, math.radians(28)))
for q in C['lights'].objects:
    if q.data.type == 'AREA': q.visible_glossy = False
def fly_(f, k=.012): return tuple(k * math.sin(f * a + b) for a, b in ((1.7, 0), (2.3, 1), (2.9, 2)))
fly(n, lambda t, f: dict(pos=tuple(a + b for a, b in zip(mix((-9, -7.5, 1.25), (-6.5, -5.5, 1.35), t), fly_(f, .02))), to=mix((-1.0, 36, 7.6), (3.0, 36, 14.5), ease(t)), roll=mix(-1.5, 1.5, t)), lens=27)
roll_film(shot, n, args)
