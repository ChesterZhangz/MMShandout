#!/usr/bin/env python3
"""Read-only PDF checks; the only written artifact is the requested JSON report.

Run with the Codex bundled Python (pypdf), for example:
  python3 scripts/inspect_pdf.py output/pdf/ExerciseVII-MMS1-课后作业-学生版.pdf \
      output/pdf/ExerciseVII-MMS1-课后作业-教师版.pdf --class MMS1

This checks PDF structure and extracted text, never visual acceptance.

NOT YET PORTED (2026-12-06): 2026-12-06 migration note: the unified mms PDFs no longer carry the FRR anchors (evii.exercise.N, evii.chapter.N, evii.answers, evii.question-start/end, evii.proof.*) and the FRR bookmark layout this inspector checks. It must be rewritten against the mms anchors (or the style must emit question-start/end anchors) before use.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import subprocess
import unicodedata

try:
    import pypdf
    from pypdf import PdfReader
    from pypdf.generic import ArrayObject, IndirectObject, NameObject, NullObject
except ImportError as exc:
    raise SystemExit("pypdf is required; use the Codex bundled Python runtime.") from exc


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPORT = ROOT / "output/qa/Book/pdf-structure.json"
_SOURCE_PARSER = None


def load_theory_contract(units: list[dict]) -> dict:
    """Share the source checker for metadata and registered book-end proofs."""
    global _SOURCE_PARSER
    if _SOURCE_PARSER is None:
        _SOURCE_PARSER = runpy.run_path(str(ROOT / "scripts/check_workbook.py"),
                                      run_name="_exercise_source_contract")
    checker = _SOURCE_PARSER["Checker"](ROOT)
    entries = [(unit["exercise"], unit["title"], unit["source"]) for unit in units]
    contract = _SOURCE_PARSER["theory_contract"](checker, entries, check_style=False)
    contract["structure"] = _SOURCE_PARSER["structure_contract"](checker, entries)
    contract["definition_figures"] = _SOURCE_PARSER["figure_contract"](checker, contract, check_style=False)
    if checker.errors:
        raise ValueError("Invalid formal theory source contract: " + "; ".join(checker.errors))
    return contract


def uncomment(text: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def quotation_marks(text: str) -> dict:
    """Count quote glyphs, excluding only a word-internal Latin apostrophe."""
    def latin_letter(char: str) -> bool:
        return char.isalpha() and "LATIN" in unicodedata.name(char, "")

    marks = '“”‘’「」『』'
    apostrophes = sum(char == '’' and index > 0 and index + 1 < len(text)
                      and latin_letter(text[index - 1]) and latin_letter(text[index + 1])
                      for index, char in enumerate(text))
    return {"quotation_mark_count": sum(text.count(mark) for mark in marks) - apostrophes,
            "word_internal_latin_apostrophe_count": apostrophes}


def braced_argument(text: str, start: int) -> str:
    """Read one balanced TeX argument; escaped braces are not delimiters."""
    depth = 1
    index = start + 1
    while index < len(text):
        if text[index] == "\\":
            index += 2
            continue
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if not depth:
                return text[start + 1:index]
        index += 1
    raise ValueError("Unbalanced TeX argument while reading teacher comments")


def conditional_blocks(text: str, command: str) -> list[tuple[str, int, int]]:
    blocks = []
    for match in re.finditer(r"\\" + re.escape(command) + r"\s*\{", text):
        body = braced_argument(text, match.end() - 1)
        blocks.append((body, match.start(), match.end() + len(body) + 1))
    return blocks


def blank_ranges(text: str, ranges) -> str:
    for start, end in ranges:
        text = text[:start] + " " * (end-start) + text[end:]
    return text


def han_text(text: str) -> str:
    return "".join(re.findall(r"[\u3400-\u9fff]", text))


def teacher_comments(text: str) -> list[dict]:
    hidden = conditional_blocks(text, "TeacherOnly")
    student_han = han_text(blank_ranges(text, [(start, end) for _, start, end in hidden]))
    comments = []
    # Mathematical symbols can separate short Chinese phrases; compare the Han
    # sequence in source and PDF, without requiring global source uniqueness.
    for match in re.finditer(r"\\ProofComment\s*\{", text):
        prose = braced_argument(text, match.end() - 1)
        if not any(start <= match.start() < end for _, start, end in hidden):
            continue
        chinese = han_text(prose)
        width = min(16, len(chinese))
        candidates = ([chinese[index:index+width] for index in range(len(chinese)-width+1)]
                      if width >= 8 else [])
        fragment = next((value for value in candidates if value not in student_han), "")
        comments.append({"fragment": fragment, "comparison": "Han sequence distinct from student-visible prose"})
    return comments


def teacher_proof_fragments(text: str) -> list[dict]:
    blocks = conditional_blocks(text, "TeacherOnly")
    student_han = han_text(blank_ranges(text, [(start, end) for _, start, end in blocks]))
    result, seen = [], set()
    for body, start, _ in blocks:
        # Commentary already has its own visibility checks; fingerprints here
        # identify actual proof prose, keeping all mathematical text out of scope.
        comments = conditional_blocks(body, "ProofComment")
        proof_han = han_text(blank_ranges(body, [(a, b) for _, a, b in comments]))
        candidates = [proof_han[index:index+16] for index in range(max(0, len(proof_han)-15))]
        fragment = next((value for value in candidates if value not in student_han), "")
        if fragment and fragment in seen:
            continue
        if fragment:
            seen.add(fragment)
        if proof_han:
            result.append({"fragment": fragment, "source_offset": start,
                           "comparison": "16 consecutive Han characters, excluding student-visible prose and commentary"})
    return result


def load_units(selected: list[str] | None, task_override: int | None, classroom: str = "MMS1") -> list[dict]:
    registry = ROOT / f"book/units-{classroom}.tex"
    registry_text = uncomment(registry.read_text(encoding="utf-8"))
    if re.search(r"\\EVIncludeFoundations\b", registry_text):
        raise ValueError("Foundations must be included by main, not the Exercise registry")
    entries = re.findall(
        r"\\EVIncludeExercise\{(\d{2})\}\{([^}]*)\}\{([^}]*)\}",
        registry_text,
    )
    if not entries:
        raise ValueError(f"{registry}: no registered Exercises")
    last = 20
    if any(not 1 <= int(number) <= last for number, _, _ in entries):
        raise ValueError(f"{classroom} Exercise identities are within 01-{last}")
    wanted = {number.zfill(2) for number in selected} if selected else None
    units = []
    for number, title, relative in entries:
        if wanted is not None and number not in wanted:
            continue
        source = ROOT / relative
        source_bytes = source.read_bytes()
        text = uncomment(source_bytes.decode("utf-8"))
        groups = re.findall(r"\\begin\{problem\}(.*?)\\end\{problem\}", text, re.S)
        if len(groups) != 1:
            raise ValueError(f"{relative}: expected exactly one problem group")
        tasks = len(re.findall(r"\\item\s*\\(?:bs|st|mi|di|qn)\b", groups[0]))
        if not tasks:
            raise ValueError(f"{relative}: no main tasks found")
        units.append({"exercise": number, "title": title, "source": relative,
                      "source_sha256": hashlib.sha256(source_bytes).hexdigest(),
                      "tasks": tasks, "classroom": classroom, "comments": teacher_comments(text),
                      "teacher_proof_fragments": teacher_proof_fragments(text)})
    if wanted is not None and wanted != {unit["exercise"] for unit in units}:
        raise ValueError("Requested Exercise is absent from the class unit registry")
    if len({unit["exercise"] for unit in units}) != len(units):
        raise ValueError("Duplicate registered Exercise identity")
    if task_override is not None:
        if len(units) != 1 or task_override < 1:
            raise ValueError("--task-count needs exactly one selected Exercise and a positive count")
        units[0]["tasks"] = task_override
    return units


def dereference(value):
    return value.get_object() if isinstance(value, IndirectObject) else value


def scalar(value):
    value = dereference(value)
    if value is None or isinstance(value, NullObject):
        return None
    if isinstance(value, (int, float)):
        return round(float(value), 6)
    return str(value)


class Destinations:
    """Resolve both named GoTo targets and direct arrays against the page tree."""

    def __init__(self, reader: PdfReader):
        self.reader = reader
        self.names = reader.named_destinations
        self.references = {}
        self.objects = {}
        for index, page in enumerate(reader.pages, 1):
            self.objects[id(page)] = index
            ref = page.indirect_reference
            if ref is not None:
                self.references[(ref.idnum, ref.generation)] = index

    def page_number(self, page) -> int:
        if isinstance(page, IndirectObject):
            key = (page.idnum, page.generation)
            if key not in self.references:
                raise ValueError(f"Destination page object {key} is outside the page tree")
            return self.references[key]
        page = dereference(page)
        if id(page) in self.objects:
            return self.objects[id(page)]
        ref = getattr(page, "indirect_reference", None)
        if ref is not None and (ref.idnum, ref.generation) in self.references:
            return self.references[(ref.idnum, ref.generation)]
        raise ValueError("Destination does not reference a valid document page object")

    def resolve(self, target, visited: frozenset[str] = frozenset()) -> dict:
        target = dereference(target)
        if isinstance(target, str):
            name = str(target)
            if name not in self.names and isinstance(target, NameObject):
                name = name.removeprefix("/")
            if name not in self.names:
                raise ValueError(f"Named destination not found: {target}")
            if name in visited:
                raise ValueError(f"Circular named destination: {name}")
            result = self.resolve(self.names[name], visited | {name})
            return {**result, "name": name, "kind": "named"}
        if hasattr(target, "dest_array"):
            target = target.dest_array
        elif isinstance(target, dict) and "/D" in target:
            return self.resolve(target["/D"], visited)
        if not isinstance(target, (ArrayObject, list, tuple)) or len(target) < 2:
            raise ValueError("Malformed or unsupported local destination")
        page = self.page_number(target[0])
        if not 1 <= page <= len(self.reader.pages):
            raise ValueError(f"Destination page is out of range: {page}")
        fit = str(target[1])
        coordinates = [scalar(value) for value in target[2:]]
        return {"kind": "direct", "page": page, "fit": fit,
                "coordinates": coordinates, "signature": [page, fit, *coordinates]}


def destination_matches(actual: dict, expected_name: str, expected: dict) -> bool:
    if actual.get("kind") == "named":
        return actual.get("name") == expected_name
    return actual.get("signature") == expected.get("signature")


def vertical_position(target):
    coordinates = target.get("coordinates", [])
    if target.get("fit") == "/XYZ" and len(coordinates) > 1 and isinstance(coordinates[1], (int, float)):
        return coordinates[1]
    return None


def load_mms2_source_contract(root: Path) -> dict:
    parser = runpy.run_path(str(root / "scripts/check_mms2_contract.py"), run_name="_mms2_source_contract")
    return parser["check_book"](root)


def check_mms2_curriculum(root, units, named, bookmarks, expected, require, result):
    """MMS2 has no foundation chapter, worked-model page or K/T appendix."""
    structure = uncomment((root / "book/structure-MMS2.tex").read_text(encoding="utf-8"))
    chapters = dict(re.findall(r"\\EVDeclareBookChapter\{(\d+)\}\{([^}]*)\}", structure))
    catalogue = {n: {"exercise": n, "chapter": ch, "title": title} for n,ch,title in
                 re.findall(r"\\EVDeclareUnit\{(\d{2})\}\{(\d+)\}\{([^}]*)\}", structure)}
    active = [u["exercise"] for u in units]
    active_chapters = {catalogue[n]["chapter"] for n in active}
    require({n for n in named if re.fullmatch(r"evii\.exercise\.\d{2}", n)} ==
            {f"evii.exercise.{n}" for n in active}, "MMS2 Exercise target inventory differs from its class registry")
    require({n for n in named if re.fullmatch(r"evii\.chapter\.\d+", n)} ==
            {f"evii.chapter.{n}" for n in active_chapters}, "MMS2 chapter target inventory differs from actual units")
    require("evii.foundations" not in named and "evii.theory-proofs" not in named,
            "MMS2 must not acquire MMS1 foundation/proof appendices")
    chapter_checks, exercise_checks, ordering = [], [], []
    for n in sorted(active_chapters, key=int):
        target = expected(f"evii.chapter.{n}")
        matches = [b for b in bookmarks if chapters[n] in b["title"] and b["depth"] == 0]
        require(len(matches) == 1, f"MMS2 chapter {n}: one top-level bookmark")
        if target and len(matches) == 1:
            require(matches[0].get("destination", {}).get("page") == target["page"], f"MMS2 chapter {n}: bookmark points to the chapter")
        chapter_checks.append({"chapter": n, "title": chapters[n], "destination": target})
    for n in active:
        meta = catalogue[n]; target=expected(f"evii.exercise.{n}")
        task = expected(f"evii.task.{n}")
        matches=[b for b in bookmarks if meta["title"] in b["title"] and b["depth"] == 1]
        require(len(matches) == 1, f"MMS2 Exercise {n}: one section-level bookmark")
        if len(matches)==1:
            index=bookmarks.index(matches[0]);ordering.append(index)
            parent=next((b for b in reversed(bookmarks[:index]) if b["depth"]==0),None)
            require(parent is not None and chapters[meta["chapter"]] in parent["title"], f"MMS2 Exercise {n}: correct bookmark parent")
            if target:
                require(matches[0].get("destination",{}).get("page")==target["page"],f"MMS2 Exercise {n}: bookmark points to its heading")
        if target and task:
            require(target["page"]==task["page"], f"MMS2 Exercise {n}: first task follows its introduction on the heading page")
        exercise_checks.append({**meta,"destination":target})
    require(ordering==sorted(ordering),"MMS2 section bookmarks follow curriculum order")
    result["curriculum_checks"]={"classroom":"MMS2","printed_chapters":chapter_checks,"printed_exercises":exercise_checks}


def inspect_pdf(path: Path, units: list[dict], edition: str, classroom: str = "MMS1") -> dict:
    result = {"path": str(path), "classroom": classroom, "status": "FAIL", "errors": [], "warnings": []}
    errors = result["errors"]

    def require(condition: bool, message: str):
        if not condition:
            errors.append(message)

    if not path.is_file():
        errors.append("PDF file not found")
        return result
    try:
        reader = PdfReader(path, strict=False)
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        # Poppler's content-stream order is less vulnerable than layout extraction
        # to reordering CJK prose around tall formula glyphs. Keep both readings.
        raw = subprocess.run(["pdftotext", "-raw", str(path), "-"], capture_output=True, text=True, check=True).stdout

        compact = re.sub(r"\s+", "", text)
        pdf_han = han_text(text)
        pdf_han_raw = han_text(raw)
        resolved_edition = edition
        if edition == "auto":
            filename = path.stem.lower()
            if "teacher" in filename or "教师" in path.stem:
                resolved_edition = "teacher"
            elif "学生" in path.stem or "student" in filename or "workbook" in filename or "preview" in filename or path.stem in {"main", "exercise01"}:
                resolved_edition = "workbook"
            else:
                opening = re.sub(r"\s+", "", "".join(page.extract_text() or "" for page in reader.pages[:3]))
                resolved_edition = "teacher" if "教师版" in opening else "workbook" if "学生版" in opening or "练习册" in opening else "unknown"
        destinations = Destinations(reader)
        result.update({"sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                       "pages": len(reader.pages), "named_destination_count": len(destinations.names)})
        named = {}
        for name, target in destinations.names.items():
            try:
                named[name] = destinations.resolve(target)
            except Exception as exc:
                errors.append(f"Named destination {name}: {exc}")
                named[name] = {"error": str(exc)}
        result["named_destinations"] = named

        bookmarks = []

        def visit_outline(items, depth=0):
            for item in items:
                if isinstance(item, list):
                    visit_outline(item, depth + 1)
                    continue
                entry = {"title": str(item.get("/Title", "")), "depth": depth}
                try:
                    entry["destination"] = destinations.resolve(item)
                except Exception as exc:
                    entry["error"] = str(exc)
                    errors.append(f"Bookmark {entry['title']}: {exc}")
                bookmarks.append(entry)

        visit_outline(reader.outline)
        result["bookmark_count"] = len(bookmarks)
        result["bookmarks"] = bookmarks
        require(bool(bookmarks), "No PDF outline/bookmarks found")
        has_appendix = resolved_edition == "teacher" or classroom == "MMS1"
        # MMS1 students have hints; MMS2 students have neither hints nor answers.
        appendix_title = "参考解答" if resolved_edition == "teacher" else "问题提示"
        if has_appendix:
            require(any(appendix_title in entry["title"] for entry in bookmarks),
                    f"Appendix bookmark {appendix_title} not found")
        else:
            require(not any("参考解答" in entry["title"] or "问题提示" in entry["title"] for entry in bookmarks),
                    "MMS2 student book must have neither an answer nor a hint appendix")
        if resolved_edition != "teacher":
            require(not any("参考解答" in entry["title"] for entry in bookmarks),
                    "Student book must not contain a reference-answer appendix")

        links = []
        other_actions = {}

        def add_target(target, page, index, origin, rectangle):
            entry = {"page": page, "annotation": index, "origin": origin, "rectangle": rectangle}
            try:
                entry["destination"] = destinations.resolve(target)
            except Exception as exc:
                entry["error"] = str(exc)
                errors.append(f"Page {page} link {index} ({origin}): {exc}")
            links.append(entry)

        def visit_action(action, page, index, rectangle, seen=None):
            seen = set() if seen is None else seen
            action = dereference(action)
            if not isinstance(action, dict) or id(action) in seen:
                return
            seen.add(id(action))
            kind = str(action.get("/S", ""))
            if kind == "/GoTo":
                add_target(action.get("/D"), page, index, "/A/GoTo", rectangle)
            elif kind:
                other_actions[kind] = other_actions.get(kind, 0) + 1
            following = dereference(action.get("/Next"))
            for successor in following if isinstance(following, list) else [following]:
                if successor is not None:
                    visit_action(successor, page, index, rectangle, seen)

        annotation_count = 0
        for page_number, page in enumerate(reader.pages, 1):
            annotations = dereference(page.get("/Annots", [])) or []
            if not isinstance(annotations, list):
                errors.append(f"Page {page_number} has a malformed annotation array")
                continue
            for index, ref in enumerate(annotations, 1):
                annotation = dereference(ref)
                if not isinstance(annotation, dict):
                    errors.append(f"Page {page_number} annotation {index} is malformed")
                    continue
                if annotation.get("/Subtype") != "/Link":
                    continue
                annotation_count += 1
                rectangle = [scalar(value) for value in annotation.get("/Rect", [])]
                if "/Dest" in annotation:
                    add_target(annotation["/Dest"], page_number, index, "/Dest", rectangle)
                if "/A" in annotation:
                    visit_action(annotation["/A"], page_number, index, rectangle)
                if "/Dest" not in annotation and "/A" not in annotation:
                    errors.append(f"Page {page_number} link {index} has neither /Dest nor /A")
        result.update({"link_annotation_count": annotation_count, "local_goto_count": len(links),
                       "other_link_actions": other_actions, "local_links": links})

        def expected(name):
            target = named.get(name)
            require(target is not None, f"Expected destination not found: {name}")
            if target is not None and "error" in target:
                errors.append(f"Expected destination is dangling: {name}")
                return None
            if target is not None and "page" in target:
                page_box = reader.pages[target["page"]-1].mediabox
                coords = target.get("coordinates", [])
                if name.startswith(("evii.question-start.", "evii.question-end.", "evii.answer-end.")):
                    require(target.get("fit") == "/XYZ" and len(coords) >= 2,
                            f"Whole-task/answer boundary lacks a physical point: {name}")
                if target.get("fit") == "/XYZ" and len(coords) >= 2:
                    x, y = coords[:2]
                    require(isinstance(x, (int,float)) and isinstance(y, (int,float)) and
                            float(page_box.left)-1 <= x <= float(page_box.right)+1 and
                            float(page_box.bottom)-1 <= y <= float(page_box.top)+1,
                            f"Expected target lies outside its physical page: {name}")
            return target

        answer_start = expected("evii.answers") if has_appendix else None
        if not has_appendix:
            require("evii.answers" not in named, "MMS2 student book exposes an answer-appendix anchor")
            require(not any(name.startswith("frr-answer-") or name.startswith("evii.answer.") for name in named),
                    "MMS2 student book exposes answer targets")
        expected("evii.toc")
        unit_checks = []
        for unit in units:
            number = unit["exercise"]
            inventories = {}
            for kind in (("question", "answer") if has_appendix else ("question",)):
                prefix = f"frr-{kind}-v1.{number}."
                required_names = {f"{prefix}{task}" for task in range(1, unit["tasks"] + 1)}
                actual_names = {name for name in named if re.fullmatch(re.escape(prefix) + r"\d+", name)}
                # Without an appendix FRR does not create question badge links;
                # the independent whole-task anchors below still enumerate them.
                if has_appendix:
                    require(actual_names == required_names,
                            f"Exercise {number}: {kind} destination inventory differs from actual source tasks")
                inventories[kind] = {"expected": sorted(required_names), "actual": sorted(actual_names)}
            for boundary in ("question-start", "question-end", "answer-end"):
                prefix = f"evii.{boundary}.v1.{number}."
                required = {f"{prefix}{task}" for task in range(1, unit["tasks"]+1)} if has_appendix or boundary != "answer-end" else set()
                actual = {name for name in named if re.fullmatch(re.escape(prefix)+r"\d+", name)}
                require(actual == required,
                        f"Exercise {number}: {boundary} boundary inventory differs from source tasks")
            task_start = expected(f"evii.task.{number}")
            unit_answer = expected(f"evii.answer.{number}") if has_appendix else None
            if task_start and answer_start:
                require(task_start["page"] < answer_start["page"],
                        f"Exercise {number}: task group is not before the answer appendix")
            if unit_answer and answer_start:
                require(unit_answer["page"] >= answer_start["page"],
                        f"Exercise {number}: answer group precedes the answer appendix")
            checks = []
            for task in range(1, unit["tasks"] + 1):
                key = f"v1.{number}.{task}"
                question_name, answer_name = f"frr-question-{key}", f"frr-answer-{key}"
                question = expected(question_name) if has_appendix else None
                answer = expected(answer_name) if has_appendix else None
                check = {"task": task, "question_target": question_name, "answer_target": answer_name if has_appendix else None}
                start = expected(f"evii.question-start.{key}")
                end = expected(f"evii.question-end.{key}")
                require(start is not None and end is not None,
                        f"Exercise {number} task {task}: independent whole-task start/end targets are required")
                if start and end:
                    check.update({"whole_task_start": start, "whole_task_end": end, "question_page": start["page"]})
                    require(start["page"] == end["page"],
                            f"Exercise {number} task {task}: complete question and writing space cross a page")
                    if start["page"] == end["page"]:
                        sy, ey = start.get("coordinates", [None, None])[1], end.get("coordinates", [None, None])[1]
                        require(isinstance(sy, (int, float)) and isinstance(ey, (int, float)) and sy >= ey - 1,
                                f"Exercise {number} task {task}: whole-task vertical boundaries are reversed or undefined")
                    if question:
                        require(question["page"] == start["page"],
                                f"Exercise {number} task {task}: badge lies outside its whole task")
                if question and answer:
                    check.update({"question_page": question["page"], "answer_page": answer["page"]})
                    require(question["page"] < answer["page"], f"Exercise {number} task {task}: question is not before its answer")
                    if answer_start:
                        require(question["page"] < answer_start["page"] <= answer["page"],
                                f"Exercise {number} task {task}: question/answer appendix order is invalid")
                    answer_end = expected(f"evii.answer-end.{key}")
                    if answer_end:
                        require(answer_end["page"] == answer["page"],
                                f"Exercise {number} task {task}: complete answer crosses a page")
                        if answer_end["page"] == answer["page"]:
                            sy, ey = answer.get("coordinates", [None, None])[1], answer_end.get("coordinates", [None, None])[1]
                            require(isinstance(sy, (int, float)) and isinstance(ey, (int, float)) and sy >= ey - 1,
                                    f"Exercise {number} task {task}: answer vertical boundaries are reversed or undefined")
                        check["answer_end"] = answer_end
                    if unit_answer:
                        require(answer["page"] >= unit_answer["page"],
                                f"Exercise {number} task {task}: answer precedes its unit answer heading")
                    for direction, origin, name, target in [
                        ("question_to_answer", question, answer_name, answer),
                        ("answer_to_question", answer, question_name, question)]:
                        matches = [link for link in links if link["page"] == origin["page"] and
                                   destination_matches(link.get("destination", {}), name, target)]
                        check[direction] = bool(matches)
                        require(bool(matches), f"Exercise {number} task {task}: missing {direction} link")
                checks.append(check)
            unit_checks.append({"exercise": number, "expected_tasks": unit["tasks"], "destination_inventory": inventories, "tasks": checks})
        result["exercise_checks"] = unit_checks
        result["bidirectional_matching"] = "exact named target or full direct destination, on source-anchor page"

        if classroom == "MMS1":
            # A selected task can be checked inside a full book.  Numbering follows
            # every Exercise actually present in that PDF, not just --exercise.
            included = sorted(match.group(1) for name in named
                              if (match := re.fullmatch(r"evii\.task\.(\d{2})", name)))
            theory_units = load_units(included, None, classroom) if included else units
            theory = load_theory_contract(theory_units)
            result["theory_contract"] = theory
            foundations = theory.get("foundations")
            foundation_start = expected(foundations["destination"]) if foundations else None
            first_exercise = min((named[f"evii.task.{unit['exercise']}"]["page"] for unit in theory_units
                                  if f"evii.task.{unit['exercise']}" in named and
                                  "page" in named[f"evii.task.{unit['exercise']}"]), default=None)
            foundation_sections = []
            if foundations:
                chapter_bookmarks = [entry for entry in bookmarks if foundations["title"] in entry["title"]
                                     and entry["depth"] == 0]
                require(len(chapter_bookmarks) == 1, "Foundations chapter bookmark missing/ambiguous")
                if len(chapter_bookmarks) == 1 and foundation_start:
                    require(chapter_bookmarks[0].get("destination", {}).get("page") == foundation_start["page"],
                            "Foundations bookmark does not point to its chapter anchor page")
                if foundation_start and first_exercise:
                    require(foundation_start["page"] < first_exercise,
                            "Foundations chapter does not precede the first Exercise")
                bookmark_order = []
                for section in foundations["sections"]:
                    # The locked FRR template namespaces hyperref chapter anchors
                    # with its volume identity.  Match that complete named target,
                    # rather than guessing the standard book-class section.0.N.
                    section_names = [name for name in named if re.fullmatch(
                        r"section\.(?:frrvolume\.\d+\.chapter\.)?" +
                        re.escape(section["section_number"]), name)]
                    require(len(section_names) == 1,
                            f"Foundations section has no unique named target: {section['section_number']}")
                    section_name = section_names[0] if len(section_names) == 1 else ""
                    section_target = expected(section_name) if section_name else None
                    matches = [entry for entry in bookmarks if entry["title"].split() ==
                               [section["section_number"], section["title"]] and
                               entry["depth"] == 1 and "page" in entry.get("destination", {})]
                    require(len(matches) == 1,
                            f"Foundations section bookmark is missing/ambiguous: {section['title']}")
                    destination = matches[0]["destination"] if len(matches) == 1 else None
                    if len(matches) == 1:
                        bookmark_order.append(bookmarks.index(matches[0]))
                    if destination and section_target:
                        require(destination_matches(destination, section_name, section_target),
                                f"Foundations section {section['title']}: bookmark does not point to its exact section")
                    if destination and foundation_start:
                        require(destination["page"] >= foundation_start["page"] and
                                (first_exercise is None or destination["page"] < first_exercise),
                                f"Foundations section {section['title']}: outside its chapter")
                    foundation_sections.append({**section, "named_destination": section_name,
                                                "destination": destination})
                require(bookmark_order == sorted(bookmark_order),
                        "Foundations section bookmarks are not in source order")
            proof_start = expected("evii.theory-proofs")
            proof_bookmarks = [entry for entry in bookmarks if entry["title"] == "定理证明"]
            require(len(proof_bookmarks) == 1, "Book-end proof appendix bookmark missing/ambiguous")
            if proof_start and answer_start:
                require(proof_start["page"] > answer_start["page"],
                        "Author proofs must follow the exercise answers at the end")
            if proof_bookmarks:
                require(proof_bookmarks[0] == bookmarks[-1],
                        "The final book-level contents entry must be the theorem proofs")
            structure = theory["structure"]
            catalogue = {item["exercise"]: item for item in structure["units"]}
            active = [unit["exercise"] for unit in theory_units]
            active_chapters = {catalogue[number]["chapter"] for number in active}
            actual_exercises = {name for name in named if re.fullmatch(r"evii\.exercise\.\d{2}", name)}
            require(actual_exercises == {f"evii.exercise.{number}" for number in active},
                    "Printed Exercise targets differ from completed units; unfinished catalogue entries must not print")
            require({name for name in named if re.fullmatch(r"evii\.chapter\.\d+", name)} ==
                    {f"evii.chapter.{identity}" for identity in active_chapters},
                    "Printed chapter targets differ from completed-unit ownership")
            chapter_checks, section_checks = [], []
            for chapter in structure["chapters"]:
                all_matches = [entry for entry in bookmarks if chapter["title"] in entry["title"]]
                matches = [entry for entry in all_matches if entry["depth"] == 0]
                if chapter["id"] not in active_chapters:
                    require(not all_matches and f"evii.chapter.{chapter['id']}" not in named,
                            f"Unwritten chapter {chapter['id']} is present in the PDF")
                    continue
                target = expected(f"evii.chapter.{chapter['id']}")
                require(len(matches) == len(all_matches) == 1, f"Chapter {chapter['id']}: one top-level bookmark is required")
                if len(matches) == 1 and target:
                    require(matches[0].get("destination", {}).get("page") == target["page"],
                            f"Chapter {chapter['id']}: bookmark points to another chapter page")
                chapter_checks.append({**chapter, "destination": target})
            section_order = []
            for number in active:
                metadata = catalogue[number]
                target = expected(f"evii.exercise.{number}")
                all_matches = [entry for entry in bookmarks if metadata["title"] in entry["title"]]
                matches = [entry for entry in all_matches if entry["depth"] == 1]
                require(len(matches) == len(all_matches) == 1, f"Exercise {number}: one section-level bookmark is required")
                if len(matches) == 1:
                    index = bookmarks.index(matches[0])
                    section_order.append(index)
                    parent = next((entry for entry in reversed(bookmarks[:index]) if entry["depth"] == 0), None)
                    chapter_title = next(item["title"] for item in structure["chapters"] if item["id"] == metadata["chapter"])
                    require(parent is not None and chapter_title in parent["title"],
                            f"Exercise {number}: section bookmark is nested under the wrong chapter")
                    if target:
                        require(matches[0].get("destination", {}).get("page") == target["page"],
                                f"Exercise {number}: section bookmark points to another Exercise page")
                        heading_y = vertical_position(target)
                        section_y = vertical_position(matches[0].get("destination", {}))
                        task_target = named.get(f"evii.task.{number}", {})
                        task_y = vertical_position(task_target)
                        # The two worked examples fill the heading page; problems begin on the next page.
                        require(heading_y is not None and section_y is not None and task_y is not None and
                                section_y >= heading_y and
                                (task_target.get("page") != target["page"] or heading_y >= task_y),
                                f"Exercise {number}: heading target is outside its section-heading region")
                if target:
                    task_target = named.get(f"evii.task.{number}", {})
                    task_page = task_target.get("page")
                    require(task_page == target["page"] + 1,
                            f"Exercise {number}: worked examples do not fill exactly the heading page before the problems")
                    if answer_start:
                        require(target["page"] < answer_start["page"], f"Exercise {number}: heading is inside answers")
                section_checks.append({**metadata, "destination": target})
            require(section_order == sorted(section_order), "Exercise section bookmarks are not in curriculum order")
            for number, metadata in catalogue.items():
                if number not in active:
                    require(not any(metadata["title"] in entry["title"] for entry in bookmarks),
                            f"Unwritten Exercise {number} has a fabricated bookmark/page number")
            result["curriculum_checks"] = {"source_contract": structure, "printed_chapters": chapter_checks,
                                           "printed_exercises": section_checks}
            declarations = {item["label"]: item for item in theory["declarations"]}
            theory_inventory = {}
            for kind in theory["counts"]:
                required_names = {item["pdf_destination"] for item in theory["declarations"] if item["environment"] == kind}
                actual_names = {name for name in named if re.fullmatch(re.escape(kind) + r"\.\d+", name)}
                theory_inventory[kind] = {"expected": sorted(required_names), "actual": sorted(actual_names)}
                require(actual_names == required_names, f"Missing, unexpected or non-cumulative {kind} destinations")
            for declaration in theory["declarations"]:
                statement = expected(declaration["pdf_destination"])
                if statement and answer_start:
                    require(statement["page"] < answer_start["page"],
                            f"Theory {declaration['label']}: statement is not in main matter")
                if statement and declaration["role"] == "foundations" and foundation_start:
                    require(statement["page"] >= foundation_start["page"] and
                            (first_exercise is None or statement["page"] < first_exercise),
                            f"Theory {declaration['label']}: outside the foundations chapter")

            proof_checks = []
            require({name for name in named if name.startswith("evii.proof.")} ==
                    {f"evii.proof.{proof['target']}" for proof in theory["proofs"]},
                    "Book-end proof targets differ from the source-owned proofs")
            for proof in theory["proofs"]:
                declaration = declarations[proof["target"]]
                statement_name, proof_name = declaration["pdf_destination"], f"evii.proof.{proof['target']}"
                statement, author_proof = expected(statement_name), expected(proof_name)
                check = {"label": proof["target"], "statement_target": statement_name,
                         "proof_target": proof_name, "source": proof["source"]}
                if statement and author_proof:
                    check.update({"statement_page": statement["page"], "proof_page": author_proof["page"]})
                    require(proof_start is not None and author_proof["page"] >= proof_start["page"]
                            and author_proof["page"] > statement["page"],
                            f"Theory {proof['target']}: proof is not in the final appendix")
                    statement_y, proof_y = vertical_position(statement), vertical_position(author_proof)
                    forward = [link for link in links if link["page"] == statement["page"] and
                               destination_matches(link.get("destination", {}), proof_name, author_proof)]
                    category_links = []
                    for link in forward:
                        rect = link.get("rectangle", [])
                        if len(rect) == 4 and statement_y is not None:
                            center_y = (rect[1]+rect[3])/2
                            width = rect[2]-rect[0]
                            left = statement.get("coordinates", [None])[0]
                            if (isinstance(left, (int, float)) and abs(rect[0]-left) <= 4
                                    and statement_y-28 <= center_y <= statement_y+6
                                    and 13 <= width <= 32):
                                category_links.append(link)
                    require(len(category_links) == 1,
                            f"Theory {proof['target']}: link must cover the category word in the heading only")
                    # A separate trailing 'proof' link or a whole-heading link is rejected.
                    require(len(forward) == 1,
                            f"Theory {proof['target']}: unexpected extra forward proof link")
                    reverse = [link for link in links if link["page"] == author_proof["page"] and
                               destination_matches(link.get("destination", {}), statement_name, statement)]
                    reverse_heading = []
                    for link in reverse:
                        rect = link.get("rectangle", [])
                        if len(rect) == 4 and proof_y is not None:
                            center_y = (rect[1]+rect[3])/2
                            if proof_y-30 <= center_y <= proof_y+6:
                                reverse_heading.append(link)
                    require(bool(reverse_heading), f"Theory {proof['target']}: proof heading has no return link")
                    check.update({"category_word_link": bool(category_links),
                                  "category_word_link_rectangle": category_links[0]["rectangle"] if category_links else None,
                                  "proof_heading_return": bool(reverse_heading)})
                proof_checks.append(check)
            student_theory_checks = []
            for declaration in theory["declarations"]:
                if declaration.get("theory_role") != "T":
                    continue
                label = declaration["label"]
                statement = expected(declaration["pdf_destination"])
                answer_name = f"frr-answer-v1.{declaration['answer_exercise']}.{declaration['answer_task']}"
                answer = expected(answer_name)
                require(f"evii.proof.{label}" not in named, f"T theory {label}: must not have a book-end proof target")
                check = {"label": label, "theory_role": "T", "answer_target": answer_name,
                         "student_proof_target_absent": f"evii.proof.{label}" not in named}
                if statement:
                    statement_y = vertical_position(statement)
                    left = statement.get("coordinates", [None])[0]
                    heading_links = []
                    for link in links:
                        rect = link.get("rectangle", [])
                        if link["page"] != statement["page"] or len(rect) != 4 or statement_y is None:
                            continue
                        center_y = (rect[1]+rect[3])/2
                        if isinstance(left, (int, float)) and abs(rect[0]-left) <= 4 and statement_y-28 <= center_y <= statement_y+6:
                            heading_links.append(link)
                    if resolved_edition == "teacher":
                        matching = [link for link in heading_links if answer and
                                    destination_matches(link.get("destination", {}), answer_name, answer) and
                                    13 <= link["rectangle"][2]-link["rectangle"][0] <= 32]
                        require(len(heading_links) == len(matching) == 1,
                                f"T theory {label}: teacher category word must link only to its actual task answer")
                        check["teacher_category_word_answer_link"] = len(matching) == 1
                    elif resolved_edition == "workbook":
                        require(not heading_links, f"T theory {label}: student category word must not link to a proof")
                        check["student_category_word_unlinked"] = not heading_links
                student_theory_checks.append(check)
            result["theory_checks"] = {
                "foundations": {"source": foundations["source"], "destination": foundation_start,
                                "section_labels": foundation_sections, "first_exercise_page": first_exercise}
                                if foundations else None,
                "numbering_inventory": theory_inventory, "book_end_author_proofs": proof_checks,
                "student_theorems": student_theory_checks,
                "proof_appendix_is_last": bool(proof_bookmarks and proof_bookmarks[0] == bookmarks[-1])}

            figure_source = theory.get("definition_figures", {})
            figure_names = [name for name in named if name.startswith("frrfigure.")]
            require(len(figure_names) == figure_source.get("panel_count", 0),
                    "Definition figure destinations differ from registered panels")
            figure_checks = []
            # Figure counters restart in each chapter (frrfigure....chapter.C.N); the
            # registered panels are numbered in print order, so match them by rank.
            def figure_order(name):
                found = re.search(r"chapter\.(\d+)\.(\d+)$", name)
                return (int(found.group(1)), int(found.group(2))) if found else (10**6, name)
            ordered_figures = sorted(figure_names, key=figure_order)
            for group in figure_source.get("groups", []):
                targets = []
                for number in group["figure_numbers"]:
                    matches = [ordered_figures[number-1]] if 0 < number <= len(ordered_figures) else []
                    require(len(matches) == 1, f"Definition figure {number}: unique destination")
                    if len(matches) == 1:
                        targets.append({"number": number, "name": matches[0], "destination": expected(matches[0])})
                pages = [x["destination"]["page"] for x in targets if x["destination"]]
                for name in group["definition_targets"]:
                    target = expected(name)
                    if target:
                        pages.append(target["page"])
                require(bool(pages) and len(set(pages)) == 1,
                        f"{group['macro']}: figures and associated definitions must share a page")
                by_label = dict(zip(group["figure_labels"], targets))
                reference_checks = []
                for record in group["definition_references"]:
                    statement = expected(record["definition_target"])
                    for label in record["figure_labels"]:
                        diagram = by_label.get(label)
                        matching = [link for link in links if statement and diagram and
                                    link["page"] == statement["page"] and
                                    destination_matches(link.get("destination", {}),
                                                        diagram["name"], diagram["destination"])]
                        require(bool(matching),
                                f"{record['label']}: parenthetical figure reference links to {label}")
                        reference_checks.append({"definition": record["label"], "figure_label": label,
                                                 "linked": bool(matching)})
                figure_checks.append({"macro": group["macro"], "targets": targets,
                                      "columns": group["columns"], "references": reference_checks,
                                      "definition_targets": group["definition_targets"],
                                      "same_page": bool(pages) and len(set(pages)) == 1})
            result["definition_figure_checks"] = figure_checks

        else:
            included = sorted(match.group(1) for name in named
                              if (match := re.fullmatch(r"evii\.task\.(\d{2})", name)))
            curriculum_units = load_units(included, None, classroom) if included else units
            check_mms2_curriculum(ROOT, curriculum_units, named, bookmarks, expected, require, result)

        result["language_checks"] = quotation_marks(text)
        if resolved_edition == "workbook":
            require(result["language_checks"]["quotation_mark_count"] == 0,
                    "Student-facing PDF still contains quotation marks")
        require("??" not in text, "PDF still contains unresolved reference markers")
        heading_count = compact.count("书写点评")
        comments = [comment for unit in units for comment in unit["comments"]]
        fragments = [{**comment, "found": comment["fragment"] in pdf_han or comment["fragment"] in pdf_han_raw}
                     for comment in comments if comment["fragment"]]
        result["edition_checks"] = {"edition": resolved_edition, "comment_heading_count": heading_count,
                                    "expected_source_comments": len(comments), "comment_fragments": fragments}
        if len(fragments) < len(comments):
            result["warnings"].append("Some teacher comments have no student-distinct eight-to-sixteen-Han-character fingerprint")
        proof_fragments = [entry for unit in units for entry in unit.get("teacher_proof_fragments", [])]
        detectable = [{**entry, "found": entry["fragment"] in pdf_han or entry["fragment"] in pdf_han_raw}
                      for entry in proof_fragments if entry["fragment"]]
        result["edition_checks"]["teacher_proof_fragments"] = detectable
        result["edition_checks"]["proof_visibility_boundary"] = (
            "Detectable teacher-only prose is checked in the PDF; formula-only or shared prose remains a visual/manual review obligation.")
        if len(detectable) < len(proof_fragments):
            result["warnings"].append("Some teacher-only proof prose has no distinguishable 16-Han-character fingerprint")
        if resolved_edition == "teacher":
            require(all(item["found"] for item in detectable), "Teacher PDF is missing detectable complete-proof prose")
        elif resolved_edition == "workbook":
            require(not any(item["found"] for item in detectable), "Workbook PDF exposes teacher-only complete-proof prose")
        if resolved_edition == "teacher":
            require(heading_count == len(comments),
                    f"Teacher PDF has {heading_count} writing-comment headings; "
                    f"current sources contain {len(comments)}")
            require(all(item["found"] for item in fragments), "Teacher PDF is missing source-comment prose")
        elif resolved_edition == "workbook":
            require(heading_count == 0, "Workbook PDF exposes the writing-comment heading")
            require(not any(item["found"] for item in fragments), "Workbook PDF exposes hidden teacher-comment prose")
        else:
            errors.append("Could not identify PDF edition; use --edition workbook or teacher")
    except Exception as exc:
        errors.append(f"PDF inspection failed: {type(exc).__name__}: {exc}")
    result["status"] = "PASS" if not errors else "FAIL"
    return result


def main(argv=None) -> int:
    raise SystemExit("2026-12-06 migration note: the unified mms PDFs no longer carry the FRR anchors (evii.exercise.N, evii.chapter.N, evii.answers, evii.question-start/end, evii.proof.*) and the FRR bookmark layout this inspector checks. It must be rewritten against the mms anchors (or the style must emit question-start/end anchors) before use.")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", nargs="+", type=Path, help="One or more PDFs to inspect")
    parser.add_argument("--class", dest="classroom", choices=["auto", "MMS1", "MMS2"], default="auto", help="Class registry; auto reads MMS1/MMS2 from each filename")
    parser.add_argument("--exercise", action="append", help="Registered Exercise number; repeat to select several")
    parser.add_argument("--task-count", type=int, help="Override task count for one selected Exercise")
    parser.add_argument("--edition", choices=["auto", "workbook", "teacher"], default="auto")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = parser.parse_args(argv)
    report = {"scope": "PDF structure and extracted-text checks only; no visual acceptance",
              "generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "source_checker_sha256": hashlib.sha256((ROOT / "scripts/check_workbook.py").read_bytes()).hexdigest(),
              "python": sys.executable, "pypdf_version": pypdf.__version__, "errors": [], "pdfs": []}
    try:
        report["units"] = {}
        for path in args.pdf:
            classroom = args.classroom
            if classroom == "auto":
                matches = re.findall(r"MMS[12]", path.name, re.I)
                if not matches:
                    raise ValueError(f"Cannot infer class from {path.name}; provide --class MMS1 or MMS2")
                classroom = matches[0].upper()
            units = load_units(args.exercise, args.task_count, classroom)
            if classroom == "MMS2":
                contract = load_mms2_source_contract(ROOT)
                if contract["errors"]:
                    raise ValueError("MMS2 source contract failed: " + "; ".join(contract["errors"]))
                report["mms2_source_contract"] = contract
                report["mms2_contract_checker_sha256"] = hashlib.sha256(
                    (ROOT / "scripts/check_mms2_contract.py").read_bytes()).hexdigest()
            report["units"][classroom] = [{key: value for key, value in unit.items() if key != "comments"} for unit in units]
            report["pdfs"].append(inspect_pdf(path.expanduser().resolve(), units, args.edition, classroom))
    except Exception as exc:
        report["errors"].append(f"Source expectation loading failed: {type(exc).__name__}: {exc}")
    report["status"] = "PASS" if not report["errors"] and report["pdfs"] and all(
        item["status"] == "PASS" for item in report["pdfs"]) else "FAIL"
    destination = args.report.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "report": str(destination),
                      "errors": report["errors"], "pdfs": [
                          {key: item[key] for key in ["path", "status", "pages", "bookmark_count",
                                                    "named_destination_count", "link_annotation_count", "errors"]
                           if key in item} for item in report["pdfs"]]}, ensure_ascii=False, indent=2))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
