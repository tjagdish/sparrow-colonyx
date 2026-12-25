"""Regenerate the word cues from the earlier art direction. Do not touch old masters."""
import sys,os
from pathlib import Path
sys.path.insert(0,'film/v6')
import lines
lines.p=Path('out/v10/art')
lines.p.mkdir(parents=True,exist_ok=True)
# Both halves of the child's exchange come from David Webb's scene in chapter 90.
lines.lines[-2:]=[
 (1024,864,188,5,.03,'vow',8,8,[(974,'“I miss Mommy.”')]),
 (1238,763,182,5,.03,'vow',11,14,[(1132,'“We’re not leaving')]),
 (1238,979,193,5,.03,'vow',10,14,[(1179,'without her.”')])]
# Let the shaft and the Eagle take over as the eye settles at the vanishing point.
lines.lines[6:10]=[
 (450,1136,155,5,.025,'prose',9,9,[(388,'Beneath the'),(394,'New Mexico desert,')]),
 (537,1056,155,5,.02,'prose',9,11,[(451,'2,000'),(458,'people are training')]),
 (537,1269,177,5,.027,'prose',9,11,[(476,'to leave Earth.')])]
lines.build()
