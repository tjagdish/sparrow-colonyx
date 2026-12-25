from bus import *
shot, args = sys.argv[1], sys.argv[2:]; reset(['site', 'land', 'fx', 'lights', 'hidden', 'furn', 'bus', 'craft']); C['hidden'].hide_render = True; stage(.2, 90, .02, 0); gradient_sky([(0, (.9, .55, .30)), (.25, (.5, .42, .40)), (1, (.16, .22, .34))], .55); box('g', (-60, -60, -.2), (60, 60, 0), scan('gr', 'gravelly_sand', 3, .03, (.8, .7, .6)), 'land'); B = busmats(); schoolbus('b', B); sunlamp((-.3, -.7, .5), 3.2, (1, .80, .58), 1.5)
r = random.Random(2)
for i in range(4): me = bush(i, 1.1); [scatter('bs', [(r.uniform(-9, 9), r.uniform(-5.2, -3.4), 0) for _ in range(2)], [r.uniform(0, 6)] * 2, [r.uniform(.6, 1.1)] * 2, me, 'land')]
me = tuft(1); scatter('tf', [(r.uniform(3, 8.5), r.uniform(-5.5, -3.2), 0) for _ in range(22)], [r.uniform(0, 6) for _ in range(22)], [r.uniform(.5, 1.2) for _ in range(22)], me, 'land')
fly(8, lambda t, f: dict(pos=(10.5, -7.2, 1.9), to=(.9, 0, 1.45)), lens=34); roll_film(shot, 8, args)
