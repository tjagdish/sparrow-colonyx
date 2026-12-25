from pathlib import Path
import sys
sys.path.insert(0,'film/v6')
import lines
lines.p=Path('out/reprise/art')
lines.p.mkdir(exist_ok=True)
lines.lines[-2:]=[
 (1022,1233,150,5,.03,'vow',7,9,[(975,'“I miss Mommy.”')]),
 (1238,763,173,5,.03,'vow',11,14,[(1144,'“We’re not leaving')]),
 (1238,979,184,5,.03,'vow',10,14,[(1179,'without her.”')])]
lines.build()
