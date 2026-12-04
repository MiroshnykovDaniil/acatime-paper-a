#!/usr/bin/env python3
"""Anonymize an AcaTime api-scheduledata.json DTO for public release.

Replaces personal identifiers with stable pseudonyms:
  - teacher.name      -> "T<teacherId>"
  - teacher.position  -> "Faculty staff"
  - group.name        -> "G<groupId>"
  - group.subgroupName-> None (already null)
  - classroom.name    -> "R<classroomId>"
Everything else (subjects/disciplines, course years, educational programs,
classroom types, rule scripts structure, counts) is kept, so the instance
stays fully reproducible with identical scores.
"""
import json, sys

def anonymize(src, dst):
    d = json.load(open(src, encoding='utf-8'))
    fs = d['facultySeason']
    n_t = n_g = n_r = 0
    for gs in fs.get('groupSubjects', []):
        t = gs.get('teacher') or {}
        if t.get('name'):
            t['name'] = 'T%d' % t.get('id', 0); n_t += 1
        if t.get('position'):
            t['position'] = 'Faculty staff'
        for g in gs.get('groups', []):
            if g.get('name'):
                g['name'] = 'G%d' % g.get('id', 0); n_g += 1
            for k in ('subgroupName', 'subgroupVariantName'):
                if g.get(k):
                    g[k] = None
    for c in fs.get('classrooms', []):
        if c.get('name'):
            c['name'] = 'R%d' % c.get('id', 0); n_r += 1
    # rule scripts must not contain personal data; verify
    for key, val in (d.get('userFunctions') or {}).items():
        s = json.dumps(val, ensure_ascii=False)
        import re
        cyr = re.findall(r'[А-ЯІЇЄ][а-яіїє]+\s+[А-ЯІЇЄ]\.[А-ЯІЇЄ]\.', s)
        if cyr:
            print('WARNING: possible personal names in userFunctions[%s]: %s' % (key, cyr[:3]))
    json.dump(d, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # verify counts unchanged
    d2 = json.load(open(dst, encoding='utf-8'))
    a = d['facultySeason']; b = d2['facultySeason']
    assert len(a['groupSubjects']) == len(b['groupSubjects'])
    assert sum(g['subject'].get('numberOfLessons', 0) for g in a['groupSubjects']) == \
           sum(g['subject'].get('numberOfLessons', 0) for g in b['groupSubjects'])
    groups = {gr['id'] for g in b['groupSubjects'] for gr in g['groups']}
    print('%s -> %s | teachers anonymized: %d, groups: %d (distinct %d), classrooms: %d' %
          (src.split('/')[-1], dst.split('/')[-1], n_t, n_g, len(groups), n_r))

if __name__ == '__main__':
    anonymize(sys.argv[1], sys.argv[2])
