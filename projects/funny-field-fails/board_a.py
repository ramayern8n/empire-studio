# a quick board of the part A shots only (several moments per shot) -> out/field_boardA.jpg
import json, copy
d = json.load(open('projects/funny-field-fails/final.json')); out = []
for t in d['shots']['shots']:
    if not t['id'].startswith('a'): continue
    for u in {'a1_plant': (0.45, 0.9, 1), 'a2_snag': (0.02, 0.14, 0.33, 0.45, 0.62, 0.98), 'a7_kitten': (0.25, 0.9)}.get(t['id'], (0.25, 0.9)):
        q = copy.deepcopy(t); q['frames'] = 1; q['startAt'] = int(round(u * (t['frames'] - 1))); q['id'] += f'_{int(u*100)}'; out.append(q)
d['shots']['shots'] = out; d.pop('audio', None)
json.dump(d, open('projects/funny-field-fails/board_a.json', 'w')); print(len(out))
