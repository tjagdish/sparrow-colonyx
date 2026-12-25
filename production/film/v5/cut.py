"""The cut, fifth version: every place is seen once. One list that both picture and sound read. (shot, first frame of it, frames)
The score is the first version's, untouched, so every hit keeps its film frame: blast 930, ignition 1290-1301, cloud break 1432, engines 1574, loop 1640."""
FPS = 24; BAR = 64; BEAT = 16
CUT = [('A1', 0, 256), ('NY', 0, 128), ('S03', 0, 128), ('SH', 0, 64), ('S06', 34, 64), ('black', 0, 28), ('S07', 0, 96), ('black', 0, 4), ('RE', 4, 40), ('black', 0, 24),
       ('FI', 2, 44), ('HB', 6, 44), ('S11', 0, 40), ('S12', 0, 64), ('S13', 0, 104), ('black', 0, 24), ('S23', 46, 128), ('S15', 0, 64), ('S16', 0, 64), ('S17', 0, 64), ('VP', 0, 64), ('S19', 0, 64), ('LP', 0, 64),
       ('WH', 4, 32), ('WI', 4, 32), ('MW', 4, 32), ('SP', 4, 32), ('S21', 0, 128), ('S22', 0, 192), ('S14', 0, 192)]
START = []; _t = 0
for s, a, n in CUT: START.append(_t); _t += n
TOTAL = _t; assert TOTAL == 36 * BAR, TOTAL
_n = [c[0] for c in CUT if c[0] != 'black']; assert len(_n) == len(set(_n)), 'a place is used twice'
def at(shot, f, k=0):
    i = [j for j, c in enumerate(CUT) if c[0] == shot][k]; return START[i] + f - CUT[i][1]
assert (at('S11', 10), at('S15', 10), at('S17', 24), at('S19', 38), at('LP', 40)) == (930, 1290, 1432, 1574, 1640), (at('S11', 10), at('S15', 10), at('S17', 24), at('S19', 38), at('LP', 40))
# Dan's own sentences are set as he wrote them ('say'): epilogue p. 637 opens the film, ch 173 p. 625 is the stake, epilogue p. 638 closes it. Facts are in capitals.
WORDS = [(24, 122, 'In the timeline of the cosmos, we were a flicker.', 'say'), (150, 246, 'And yet, what a mark we made.', 'say'), (290, 376, 'EARTH, 2126', 'low'), (396, 504, 'NEW MEXICO', 'low'), (516, 574, 'TWO THOUSAND PEOPLE UNDERGROUND', 'low'), (584, 638, 'ONE WAY OUT', 'low', .945),
         (640, 668, 'FOUR MONTHS TO LEAVE EARTH', 'card'), (808, 832, 'AND A TRAITOR AMONG THEM', 'card'), (961, 1024, 'Twelve hundred lives hidden in the dark.', 'say', .917), (1036, 1122, 'Either we all fly or none of us do.', 'say', .93), (1164, 1214, 'We don\u2019t let the dirt bury us.', 'say', .93), (1222, 1274, 'We plant in it.', 'say', .93),
         (1976, 2100, 'A COLONYX NOVEL', 'sub1'), (2008, 2100, 'DAN ENGLISH', 'sub2'), (2118, 2218, 'This way someone here will still remember us even after we’re gone.', 'say', .935), (2222, 2296, 'May our blink not be forgotten.', 'say', .918)]
if __name__ == '__main__': [print(f'{START[i]:5d}  bar {START[i] / BAR + 1:5.2f}  {c}') for i, c in enumerate(CUT)]
