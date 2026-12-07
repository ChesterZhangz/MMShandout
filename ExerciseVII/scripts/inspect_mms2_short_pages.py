#!/usr/bin/env python3
"""Report unused page tails after MMS2 short tasks in a native class PDF.

The manifest maps visible question ordinals to stable source IDs and short/long
types. Complete question-end anchors already include AnswerSpace, so this tool
does not count the writing area inside a solution task as unused page space.
Only a page whose final task is short is subject to --max-tail-pt (default90).
All question pages, including mixed and long-only pages, remain in the report.

Run with Python containing pypdf, for example:
  python3 scripts/inspect_mms2_short_pages.py output/pdf/ExerciseVII-MMS2-课后作业-学生版.pdf
For an earlier PDF, pass its matching task manifest with --manifest PATH.
Missing or extra anchors are hard failures; this never accepts a partial scan.
The sole written artifact is the requested JSON report. This is a layout
measurement and does not replace visual, mathematical or navigation review.

NOT YET PORTED (2026-12-06): 2026-12-06 migration note: the unified mms PDFs no longer carry the FRR anchors (evii.exercise.N, evii.chapter.N, evii.answers, evii.question-start/end, evii.proof.*) and the FRR bookmark layout this inspector checks. It must be rewritten against the mms anchors (or the style must emit question-start/end anchors) before use.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import math
from pathlib import Path
import re
import runpy

try:
    from pypdf import PdfReader
except ImportError as exc:
    raise SystemExit('pypdf is required; use the Codex bundled Python runtime.') from exc


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_BODY_BOTTOM_TOP_PT = 736.69
BOUNDARY = re.compile(r'evii\.question-(?:start|end)\.v1\.\d{2}\.\d+')
HEADING = re.compile(r'evii\.exercise\.\d{2}')


def read_manifest(path: Path):
    parser = runpy.run_path(str(ROOT/'scripts/check_workbook.py'), run_name='_short_page_source_parser')
    gate = runpy.run_path(str(ROOT/'scripts/check_mms2_contract.py'), run_name='_short_page_manifest_gate')
    checker = parser['Checker'](ROOT)
    units, digest = gate['task_manifest'](checker, str(path))
    if checker.errors:
        raise ValueError('Invalid task manifest: ' + '; '.join(checker.errors))
    return units, digest


def inspect_pdf(path: Path, units: dict, max_tail: float, body_bottom: float):
    result = {'path': str(path), 'status': 'FAIL', 'errors': [], 'layout_alerts': [],
              'max_tail_pt': max_tail, 'text_body_bottom_top_pt': body_bottom}
    errors = result['errors']
    try:
        # An immutable snapshot binds every coordinate to the reported PDF hash.
        pdf_bytes = path.read_bytes()
        result['sha256'] = hashlib.sha256(pdf_bytes).hexdigest()
        reader = PdfReader(BytesIO(pdf_bytes))
        result['physical_pages'] = len(reader.pages)
        resolver_module = runpy.run_path(str(ROOT/'scripts/inspect_pdf.py'), run_name='_short_page_destinations')
        destinations = resolver_module['Destinations'](reader)
        names = destinations.names
        expected_boundaries = {
            f'evii.question-{boundary}.v1.{unit}.{ordinal}'
            for unit, meta in units.items()
            for ordinal in range(1, len(meta['task_order'])+1)
            for boundary in ['start', 'end']
        }
        actual_boundaries = {name for name in names if BOUNDARY.fullmatch(name)}
        expected_headings = {f'evii.exercise.{unit}' for unit in units}
        actual_headings = {name for name in names if HEADING.fullmatch(name)}
        missing = sorted((expected_boundaries | expected_headings) - set(names))
        unexpected = sorted((actual_boundaries - expected_boundaries) | (actual_headings - expected_headings))
        result['anchor_inventory'] = {
            'expected_question_boundaries': len(expected_boundaries),
            'actual_question_boundaries': len(actual_boundaries),
            'expected_exercise_headings': len(expected_headings),
            'missing': missing, 'unexpected': unexpected,
        }
        if missing or unexpected:
            errors.append(f'Anchor inventory mismatch: {len(missing)} missing, {len(unexpected)} unexpected. No partial page scan was accepted.')
            return result

        def point(name: str):
            target = destinations.resolve(names[name])
            page = target['page']
            coords = target.get('coordinates', [])
            if target.get('fit') != '/XYZ' or len(coords) < 2:
                raise ValueError(f'Anchor lacks an explicit physical point: {name}')
            x, y = coords[:2]
            if not all(isinstance(value, (int, float)) and math.isfinite(value) for value in [x, y]):
                raise ValueError(f'Anchor has invalid physical coordinates: {name}')
            box = reader.pages[page-1].mediabox
            if not (float(box.left)-1 <= x <= float(box.right)+1 and
                    float(box.bottom)-1 <= y <= float(box.top)+1):
                raise ValueError(f'Anchor is outside its page: {name}')
            return page, float(box.top)-y

        tasks = []
        unit_headings = {}
        for unit, meta in units.items():
            unit_headings[unit] = point(f'evii.exercise.{unit}')[0]
            for ordinal, source_id in enumerate(meta['task_order'], 1):
                key = f'v1.{unit}.{ordinal}'
                start_page, start_top = point(f'evii.question-start.{key}')
                end_page, end_top = point(f'evii.question-end.{key}')
                if start_page != end_page:
                    errors.append(f'{unit} visible task {ordinal} ({source_id}) crosses pages {start_page}—{end_page}')
                if start_top > end_top+1:
                    errors.append(f'{unit} visible task {ordinal} ({source_id}) has reversed boundaries')
                if not 0 < body_bottom < float(reader.pages[start_page-1].mediabox.height):
                    errors.append(f'Configured text-body bottom is outside page {start_page}')
                if end_top > body_bottom+1:
                    errors.append(f'{unit} visible task {ordinal} ({source_id}) ends below the configured text body')
                tasks.append({'page': start_page, 'unit': unit, 'ordinal': ordinal,
                              'source_id': source_id,
                              'type': 'short' if source_id in meta['short_ids'] else 'long',
                              'start_top_pt': round(start_top, 3),
                              'end_top_pt': round(end_top, 3),
                              'complete_task_height_pt': round(end_top-start_top, 3)})
        result['tasks'] = tasks
        result['unit_heading_pages'] = unit_headings
        if errors:
            return result
        ordered_tasks = sorted(tasks, key=lambda task: (task['page'], task['start_top_pt']))
        if [x['source_id'] for x in tasks] != [x['source_id'] for x in ordered_tasks]:
            errors.append('Physical question order differs from the supplied manifest.')
            return result
        grouped = defaultdict(list)
        for task in ordered_tasks:
            grouped[task['page']].append(task)
        pages = []
        for page, page_tasks in sorted(grouped.items()):
            for previous, following in zip(page_tasks, page_tasks[1:]):
                if following['start_top_pt'] < previous['end_top_pt']-1:
                    errors.append(f'Complete tasks overlap on page {page}: {previous["source_id"]}, {following["source_id"]}')
            last = page_tasks[-1]
            types = {task['type'] for task in page_tasks}
            page_kind = 'mixed' if len(types) > 1 else 'short-only' if types == {'short'} else 'long-only'
            tail = max(0.0, body_bottom-last['end_top_pt'])
            alert = last['type'] == 'short' and tail > max_tail+0.01
            entry = {'page': page, 'units': list(dict.fromkeys(t['unit'] for t in page_tasks)),
                     'page_kind': page_kind, 'tasks': page_tasks,
                     'last_unit': last['unit'], 'last_ordinal': last['ordinal'],
                     'last_source_id': last['source_id'], 'last_task_type': last['type'],
                     'last_task_start_top_pt': last['start_top_pt'],
                     'last_task_end_top_pt': last['end_top_pt'],
                     'tail_space_pt': round(tail, 3), 'tail_space_mm': round(tail*25.4/72, 2),
                     'threshold_applies': last['type'] == 'short', 'tail_alert': alert}
            pages.append(entry)
            if alert:
                result['layout_alerts'].append({key: entry[key] for key in [
                    'page', 'last_unit', 'last_ordinal', 'last_source_id', 'page_kind',
                    'last_task_end_top_pt', 'tail_space_pt', 'tail_space_mm']})
        result['question_pages'] = pages
        result['pages_without_question_anchors'] = [page for page in range(1, len(reader.pages)+1) if page not in grouped]
        result['question_count'] = len(tasks)
        result['alert_units'] = list(dict.fromkeys(item['last_unit'] for item in result['layout_alerts']))
        result['status'] = 'FAIL' if errors or result['layout_alerts'] else 'PASS'
    except Exception as exc:
        errors.append(f'PDF page-tail inspection failed: {type(exc).__name__}: {exc}')
    return result


def main(argv=None):
    raise SystemExit("2026-12-06 migration note: the unified mms PDFs no longer carry the FRR anchors (evii.exercise.N, evii.chapter.N, evii.answers, evii.question-start/end, evii.proof.*) and the FRR bookmark layout this inspector checks. It must be rewritten against the mms anchors (or the style must emit question-start/end anchors) before use.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', nargs='+', type=Path, help='Native MMS2 class PDF(s), with unprefixed task anchors')
    parser.add_argument('--manifest', type=Path, default=ROOT/'book/mms2-task-order.json', help='Matching approved task-order manifest; can describe an earlier PDF')
    parser.add_argument('--max-tail-pt', type=float, default=90, help='Maximum unused page tail after a short task (default:90 PDF points)')
    parser.add_argument('--body-bottom-top-pt', type=float, default=DEFAULT_BODY_BOTTOM_TOP_PT,
                        help='Nominal text-body bottom measured from the page top; current template:736.69 PDF points')
    parser.add_argument('--report', type=Path, default=ROOT/'output/qa/Book/mms2-short-pages.json')
    args = parser.parse_args(argv)
    if not math.isfinite(args.max_tail_pt) or args.max_tail_pt < 0:
        parser.error('--max-tail-pt must be finite and nonnegative')
    if not math.isfinite(args.body_bottom_top_pt) or args.body_bottom_top_pt <= 0:
        parser.error('--body-bottom-top-pt must be finite and positive')
    report = {'status': 'FAIL', 'scope': 'Read-only PDF complete-task page-tail measurements, not visual or mathematical acceptance',
              'generated_at_utc': datetime.now(timezone.utc).isoformat(),
              'checker_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'manifest': str(args.manifest.expanduser().resolve()),
              'max_tail_pt': args.max_tail_pt, 'text_body_bottom_top_pt': args.body_bottom_top_pt,
              'errors': [], 'pdfs': []}
    try:
        units, digest = read_manifest(args.manifest.expanduser().resolve())
        report['manifest_sha256'] = digest
        report['approved_tasks'] = sum(len(unit['task_order']) for unit in units.values())
        report['pdfs'] = [inspect_pdf(path.expanduser().resolve(), units, args.max_tail_pt, args.body_bottom_top_pt) for path in args.pdf]
        if report['pdfs'] and all(item['status'] == 'PASS' for item in report['pdfs']):
            report['status'] = 'PASS'
    except Exception as exc:
        report['errors'].append(f'Manifest loading failed: {type(exc).__name__}: {exc}')
    output = args.report.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps({'status': report['status'], 'report': str(output), 'errors': report['errors'],
                      'pdfs': [{key: item[key] for key in ['path', 'status', 'physical_pages', 'question_count', 'alert_units', 'errors'] if key in item}
                               | {'tail_alerts': len(item['layout_alerts'])} for item in report['pdfs']]}, ensure_ascii=False, indent=2))
    return 0 if report['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
