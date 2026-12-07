#!/usr/bin/env python3
"""Check the current MMS2 source structure against its ordered task manifest.

This gate checks ownership, task/part completeness and edition boundaries. It
neither proves mathematics nor authenticates an exam source or accepts a page.
book/mms2-task-order.json fixes the approved stable source IDs and their visible
order. Original P01—P06 identities remain stable when basic short tasks P07+
are inserted; PDF question numbers continue to follow the visible order.
"""
from pathlib import Path
import argparse
from datetime import date
import hashlib
import json
import re
import runpy

ROOT = Path(__file__).resolve().parents[1]


def unique_object(pairs):
    """Do not let a duplicate JSON key silently replace an approved unit."""
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate manifest key: {key}')
        result[key] = value
    return result


def task_manifest(checker, manifest_path=None):
    relative = manifest_path or 'book/mms2-task-order.json'
    text = checker.read(relative)
    try:
        data = json.loads(text, object_pairs_hook=unique_object)
        if not isinstance(data, dict):
            raise ValueError('manifest must be an object')
        checker.require(data.get('schema_version') == 1, 'MMS2 task manifest schema_version is 1')
        policy_date = data.get('policy_date')
        if not isinstance(policy_date, str):
            raise ValueError('policy_date must be an ISO date')
        checker.require(date.fromisoformat(policy_date).isoformat() == policy_date,
                        'MMS2 task manifest has a valid policy date')
        units = data.get('units')
        if not isinstance(units, dict):
            raise ValueError('manifest units must be an object')
        checker.require(list(units) == [f'{i:02}' for i in range(1, 21)],
                        'MMS2 task manifest contains exactly 01—20 in order')
    except (ValueError, TypeError) as exc:
        checker.errors.append(f'{relative}: {exc}')
        return {}, hashlib.sha256(text.encode()).hexdigest()
    approved = {}
    for number in [f'{i:02}' for i in range(1, 21)]:
        entry = units.get(number)
        if not isinstance(entry, dict):
            checker.errors.append(f'{number}: task manifest entry must be an object')
            continue
        values = {}
        for key in ['task_order', 'short_ids', 'long_ids']:
            value = entry.get(key)
            if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
                checker.errors.append(f'{number}: manifest {key} must be a list of source IDs')
                value = []
            values[key] = value
        order, short, long = (values[key] for key in ['task_order', 'short_ids', 'long_ids'])
        valid_id = re.compile(rf'EVII-M2-{number}-P([0-9]{{2}})')
        checker.require(all(valid_id.fullmatch(x) for x in order + short + long),
                        f'{number}: all manifest source IDs belong to this unit')
        checker.require(len(order) == len(set(order)), f'{number}: manifest task order has no duplicate source ID')
        retained = {f'EVII-M2-{number}-P{i:02}' for i in range(1, 7)}
        checker.require(retained <= set(order), f'{number}: original P01—P06 source identities are retained')
        added = [x for x in order if x not in retained]
        checker.require(added == [f'EVII-M2-{number}-P{i:02}' for i in range(7, 7+len(added))],
                        f'{number}: added source IDs are consecutive P07+ in order')
        checker.require(len(short) == len(set(short)) and len(long) == len(set(long)),
                        f'{number}: manifest task-type lists have no duplicate source ID')
        checker.require(not (set(short) & set(long)) and (set(short) | set(long)) == set(order),
                        f'{number}: manifest short/long types partition its approved task order')
        checker.require(short == [x for x in order if x in set(short)] and
                        long == [x for x in order if x in set(long)],
                        f'{number}: manifest type lists follow its visible task order')
        checker.require(set(added) <= set(short), f'{number}: all added tasks are short choice/fill tasks')
        checker.require(len(long) >= 4, f'{number}: manifest retains at least four solution tasks')
        approved[number] = {**values, 'added_ids': added}
    return approved, hashlib.sha256(text.encode()).hexdigest()


def check_book(root=ROOT):
    """(2026-12-06: ported to the unified mms markup: one exercise block per approved task, followed by its
    one solution or proof block; edition separation is done by the style (hints=none for MMS2), so the
    source only has to keep every answer in solution/proof blocks.)"""
    root = Path(root).resolve()
    m = runpy.run_path(str(root / 'scripts/check_workbook.py'), run_name='_mms2_parser')
    c = m['Checker'](root)
    manifest, manifest_sha256 = task_manifest(c)
    uncomment, arguments = m['uncomment'], m['arguments']
    contained, split_items, owner_at = m['contained'], m['split_items'], m['owner_at']
    units, catalogue_rows = m['registry_units'](c, 'book/units-MMS2.tex', 'MMS2')
    c.require([x[0] for x in units] == [f'{i:02}' for i in range(1, 21)], 'MMS2 registry contains exactly 01—20 in order')
    metadata = uncomment(c.read('book/structure-MMS2.tex'))
    catalogue = {n: (ch, title) for n, ch, title in catalogue_rows.values() and
                 [(n, v[0], v[1]) for n, v in catalogue_rows.items()]}
    chapters = {v[0]: v[1] for v, _, _ in m['command_records'](metadata, 'declarechapter', 4)}
    c.require(set(chapters) == {'1', '2', '3'}, 'MMS2 has the three declared chapters')
    c.require(set(catalogue) == {n for n, _, _ in units}, 'MMS2 curriculum and actual registry agree')
    summaries, ids = [], []
    for n, title, rel in units:
        approved = manifest.get(n, {'task_order': [], 'short_ids': [], 'long_ids': [], 'added_ids': []})
        expected_ids = approved['task_order']
        expected_count = len(expected_ids)
        p = (root / rel).resolve()
        c.require(p.is_relative_to(root / 'Exercises-MMS2'), f'{n}: MMS2 source remains within its class tree')
        t = c.read(rel); clean = uncomment(t); nodes = c.environments(clean, rel)
        c.require(catalogue.get(n) == (('1' if int(n) <= 6 else '2' if int(n) <= 14 else '3'), title), f'{n}: title and chapter ownership agree')
        c.require([v for v, _, _ in arguments(clean, 'unit')] == [n], f'{n}: one matching unit heading')
        c.require('% !FRR editorial-standard: 2026-07' in t, f'{n}: editorial marker')
        c.require(not m['OLD_MARKUP'].search(clean),
                  f'{n}: no pre-unification markup')
        c.require(not re.search(r'\\(?:newpage|clearpage|pagebreak|vspace|smallskip|medskip|bigskip|input|include)\b', clean), f'{n}: no local paging/spacing or hidden input')
        c.require(not any(x.name in {'example', 'analysis', 'hint', 'approach', 'thinkmap'} for x in nodes), f'{n}: homework has no worked demonstrations or hints')
        c.require(clean.rstrip().endswith(r'\answertable'), f'{n}: ends with the answer table')
        top = [x for x in nodes if x.parent is None]
        exercises = [x for x in top if x.name == 'exercise']
        c.require(len(exercises) == expected_count, f'{n}: all approved tasks have their own exercise block')
        c.require(len(arguments(clean, 'difficulty')) == expected_count, f'{n}: one difficulty mark per task')
        c.require(len([x for x in top if x.name in {'solution', 'proof'}]) == expected_count, f'{n}: one unique solution source per approved task')
        source_ids = re.findall(r'题源ID：([^；\n]+)', t)
        c.require(source_ids == expected_ids, f'{n}: exact stable source IDs in the approved visible task order')
        ledger = c.read(str(Path(rel).parent / 'SOURCES.md'))
        c.require(all(ledger.count(x) == 1 for x in source_ids), f'{n}: each source ID occurs exactly once in local SOURCES.md')
        ledger_ids = re.findall(r'(?m)^\|\s*(EVII-M2-\d{2}-P\d{2})\s*\|', ledger)
        c.require(len(ledger_ids) == len(source_ids) and set(ledger_ids) == set(source_ids),
                  f'{n}: local SOURCES.md contains exactly the approved source-ID rows')
        c.require((root / Path(rel).parent / 'checks/verify.py').is_file(), f'{n}: independent answer verifier exists')
        if approved['added_ids']:
            c.require((root / Path(rel).parent / 'checks/verify_added.py').is_file(),
                      f'{n}: added tasks have a separate independent answer verifier')
        originals = len(re.findall(r'题源ID：[^；\n]+；类别：原创', t))
        c.require(originals <= 1, f'{n}: at most one original task')
        c.require(not re.search(r'自编|原创', clean), f'{n}: no printed original-problem label')
        ids += source_ids; long_count = 0; parts_summary = []; ordinal_map = []
        for i, ex in enumerate(exercises, 1):
            source_id = source_ids[i-1] if i <= len(source_ids) else None
            where = f'{n} visible task {i} ({source_id or "missing source ID"})'
            question = ex.body(clean)
            # the blocks that follow the exercise, up to the next \difficulty
            nxt = exercises[i].start if i < len(exercises) else len(clean)
            follow = [x for x in top if ex.end <= x.start < x.end <= nxt]
            names = [x.name for x in follow]
            c.require(names in (['solution'], ['proof'], ['solution', 'remark'], ['proof', 'remark']), f'{where}: one answer block, optionally a remark')
            if not follow: continue
            sol = follow[0]; answer = sol.body(clean)
            c.require(not clean[ex.end:sol.start].strip() or bool(re.fullmatch(r'\s*', clean[ex.end:sol.start])), f'{where}: the answer follows its exercise directly')
            c.require(bool(m['MATH'].search(answer)), f'{where}: answer contains actual mathematical work')
            c.require(not re.search(r'TODO|TBD|待补|证明略|答案略|解略|自行证明|留给读者', answer, re.I), f'{where}: no placeholder answers')
            c.require(not re.search(r'\\(?:answerspace|needlines)\b', answer), f'{where}: answers have no writing blanks')
            c.require(not re.search(r'[“”‘’「」『』]', question), f'{where}: no quotation marks in student question')
            parts = contained(nodes, ex, 'parts', direct=True)
            items = split_items(clean, nodes, parts[0]) if parts else []
            spaces = arguments(question, 'answerspace')
            choices = contained(nodes, ex, 'choices', direct=True)
            blank = bool(re.search(r'\\blank\b', question))
            if spaces:
                long_count += 1
                c.require(source_id in approved['long_ids'], f'{where}: actual solution type matches the manifest')
                c.require(all(re.fullmatch(r'[1-9]\d*', x.strip()) for x, _, _ in spaces), f'{where}: positive integer answer spaces')
                c.require(not choices and not blank, f'{where}: solution task does not carry a short-answer blank')
                if items:
                    c.require(len(spaces) >= len(items), f'{where}: every subquestion has writing space')
            else:
                c.require(source_id in approved['short_ids'], f'{where}: actual short type matches the manifest')
                c.require(bool(choices) or blank, f'{where}: short task is a choice/fill question')
                c.require(not items, f'{where}: multi-part solution task has writing space')
            sparts = [x for x in nodes if x.name == 'parts' and sol.body_start <= x.start < x.end <= sol.body_end and x.parent is sol]
            answer_count = len(split_items(clean, nodes, sparts[0])) if sparts else 0
            c.require(answer_count == len(items) if items else answer_count <= 1,
                      f'{where}: all subquestions have corresponding answers')
            parts_summary.append(len(items) or 1)
            ordinal_map.append({'ordinal': i, 'source_id': source_id,
                                'kind': 'solution' if spaces else 'choice' if choices else 'fill',
                                'added': source_id in approved['added_ids']})
        c.require(long_count >= 4, f'{n}: at least four solution tasks')
        c.require(long_count == len(approved['long_ids']), f'{n}: exact approved number of solution tasks')
        summaries.append({'exercise': n, 'title': title, 'source': rel, 'tasks': len(exercises), 'long_tasks': long_count, 'short_tasks': len(exercises)-long_count, 'originals': originals, 'task_order': source_ids, 'ordinal_to_source_id': ordinal_map, 'question_parts_per_task': parts_summary, 'source_sha256': hashlib.sha256(t.encode()).hexdigest()})
    expected_total = sum(len(entry['task_order']) for entry in manifest.values())
    c.require(len(ids) == len(set(ids)) == expected_total, 'Exact approved total of globally unique stable source IDs')
    return {'status': 'FAIL' if c.errors else 'PASS', 'scope': 'MMS2 source structure and edition-boundary contract only; no mathematical/provenance/visual acceptance', 'manifest': 'book/mms2-task-order.json', 'manifest_sha256': manifest_sha256, 'approved_total_tasks': expected_total, 'checks_passed': len(c.checks), 'errors': c.errors, 'units': summaries, 'chapters': chapters}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--report',type=Path)
    a=p.parse_args();r=check_book(a.root)
    if a.report:
        a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(r,ensure_ascii=False,indent=2));return int(bool(r['errors']))


if __name__=='__main__':raise SystemExit(main())
