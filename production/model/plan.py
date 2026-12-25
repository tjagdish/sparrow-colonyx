"""Every number for Sparrow. Metres, x east, y north, z up; (0,0,0) is the ground at the foot of the tower.
From the book: the tower juts fifty feet above the main building (ch 13); fences one and two miles out (ch 4); geodesic domes, at
least three (ch 2, 109); over 3,000 ft (ch 13). Not in the book, so chosen plain: building sizes and layout."""
import math
SHIFT = (-40.0, 150.0)            # the tower's place in the downloaded ground, from its centre
SUN_EL, SUN_AZ = 2.4, 295.2       # 7:49 pm Mountain time, 7 July 2126, at 32.45 N 103.82 W
EYE = 1.62
ROOF = 7.6                        # main building, to its roof
DECK = ROOF + 15.24               # fifty feet above it
R_DECK = 4.3                      # the lookout, centre to corner
DOMES = [((-94.0, -2.0), 20.0), ((-66.0, 76.0), 20.0), ((-88.0, 146.0), 20.0)]
GATE = (-1470.0, 654.0)            # one mile out, where the buses went
FENCES = (1609.0, 3219.0)
STATION_TOWER = dict(pos=(-1.84, 0.82, DECK + EYE), az=294.0)
def az(a): a = math.radians(a); return (math.sin(a), math.cos(a))
# Renee's dome: its own axes, centre at 0,0. Her desk is against the wall at the south edge, looking in over the rows.
DESK = (0.0, -17.15); STATION_DOME = dict(pos=(0.0, -17.98, 1.44), az=0.0)
MOON_EL, MOON_AZ = 17.0, 121.0     # about 10:50 pm, a few days past full
