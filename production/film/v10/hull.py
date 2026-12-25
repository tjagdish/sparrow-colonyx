"""Export true transforms for each rigid part of the Eagle at the first reveal."""
from pathlib import Path
source=Path('film/v9/transit/export.py').read_text()
source=source.replace('parents[3]','parents[2]').replace('S19','S06').replace('out/v9/transit/eagle.bin','out/v10/eagle.bin')
exec(compile(source,'film/v10/hull.py','exec'))
