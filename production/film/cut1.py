"""The cut: one list that both picture and sound read. (shot, first frame of it, frames)"""
FPS = 24; BAR = 64; BEAT = 16
CUT = [('S01', 0, 128), ('S02', 0, 128), ('S03', 0, 128), ('S04', 0, 64), ('black', 0, 24), ('S05', 2, 40), ('S06', 0, 128), ('black', 0, 28), ('S07', 0, 96), ('black', 0, 4),
       ('S08', 4, 40), ('black', 0, 24), ('S09', 0, 64), ('S10', 4, 32), ('S11', 8, 32), ('S12', 0, 64), ('S13', 0, 104), ('black', 0, 24), ('S14', 0, 128),
       ('S15', 0, 64), ('S16', 0, 64), ('S17', 0, 64), ('S18', 0, 64), ('S19', 0, 64), ('S20', 0, 64),
       ('S10', 14, 16), ('S04', 14, 16), ('S03', 104, 16), ('S18', 40, 16), ('S07', 58, 16), ('S16', 44, 16), ('S14', 92, 16), ('S01', 70, 16), ('S21', 0, 128), ('S22', 0, 192), ('S23', 0, 192)]
START = []; _t = 0
for s, a, n in CUT: START.append(_t); _t += n
TOTAL = _t; assert TOTAL == 36 * BAR, TOTAL
def at(shot, f, k=0):
    """Film frame at which frame f of a shot is seen (k-th use)."""
    i = [j for j, c in enumerate(CUT) if c[0] == shot][k]; return START[i] + f - CUT[i][1]
# words: (first film frame, last, text, kind)  kind: say = Dan's words, card = a fact on black, low = a fact over picture
WORDS = [(24, 116, 'It has no business growing here,', 'say'), (152, 246, 'and yet it has.', 'say'), (276, 372, 'NEW MEXICO, 2126', 'low'), (390, 444, 'TWO THOUSAND PEOPLE', 'low'), (448, 472, 'THREE YEARS UNDERGROUND', 'card'), (556, 632, 'ONE WAY OUT', 'low', .945),
         (640, 668, 'FOUR MONTHS TO LEAVE EARTH', 'card'), (808, 832, 'THEN, FOUR DAYS', 'card'), (1036, 1078, 'TWELVE HUNDRED PEOPLE', 'low'), (1084, 1126, 'ONE MORNING', 'low'), (1164, 1214, 'We don\u2019t let the dirt bury us.', 'say', .93), (1222, 1274, 'We plant in it.', 'say', .93),
         (1976, 2100, 'A COLONYX NOVEL', 'sub1'), (2008, 2100, 'DAN ENGLISH', 'sub2'), (2214, 2296, 'May our blink not be forgotten.', 'say')]
if __name__ == '__main__': [print(f'{START[i]:5d}  bar {START[i] / BAR + 1:5.2f}  {c}') for i, c in enumerate(CUT)]
