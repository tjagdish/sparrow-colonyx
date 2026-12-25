from pathlib import Path
src=Path('film/reprise/berth.py').read_text()
src=src[:src.index('rim=lamp(')]+'''rim=lamp('window',4.63,(.22,.14,.184),.081,(1,.62,.344))
key(rim.data,'energy',[(0,2.6),(19,4.64),(32,4.1)])
lamp('evening',1.17,(-.09,-.30,.42),.28,(.19,.42,.78))
door=lamp('daylight',1.42,(-.26,-.32,.18),.058,(1,.718,.474))
key(door.data,'energy',[(0,1.21),(14,1.6),(32,.93)])
def setupshot(t,f):
 cam=mix((.075,-.307,.242),(.036,-.284,.216),t)
 aim=loc(.006-.006*t,.006,.037)
 return dict(pos=cam,to=tuple(aim),roll=-7.3+2.6*t,focus=(Vector(cam)-Vector(loc(-.026,.005,.043))).length)
fly(32,setupshot,67,5.6)
p=Path('out/reprise/remember');p.mkdir(exist_ok=True)
'''+src[src.index('for a in sys.argv[1:]'):]
exec(compile(src,'film/reprise/remember.py','exec'))
