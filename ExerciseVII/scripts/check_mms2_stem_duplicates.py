#!/usr/bin/env python3
"""Read-only, source-bound screening of MMS2 student-visible question stems.

Exact normalized matches or reuse of an owning exam T slot involving MMS2 fail.
Similarity is only a ranked
human-review aid; it never declares two questions equivalent. The corpus is the
active 2026Fall/2027Winter Lessons trees (including Homework) and FRR Volume*/
Chapter* sources. Build, output, archive and raw exam-source trees are excluded.
Answers, source badges and layout commands are excluded; numerical values,
conditions, choices, tables and diagram code remain. No source is changed.

Use --draft while authors are still writing. Rerun without it on frozen sources.
The JSON includes every input SHA and each extracted stem, so it is reviewable
and cannot be confused with acceptance of later source revisions.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
ENV = re.compile(r"\\(begin|end)\s*\{([A-Za-z*]+)\}")
ITEM = re.compile(r"\\item(?![A-Za-z@])")
SOURCE_ID = re.compile(r"题源ID[：:]\s*([A-Za-z0-9][A-Za-z0-9_.:-]*)")
COMMAND = re.compile(r"\\([A-Za-z@]+|.)", re.S)
ANSWER_ENVS = {"solution", "answer", "analysis", "approach", "remark", "proof", "subanswer", "subanswerinline"}
WRAPPERS = {"text", "textrm", "textnormal", "textbf", "textit", "emph", "mathrm", "mathit", "operatorname", "mbox", "hbox", "term"}
IGNORE = {"QuestionStart", "QuestionLabel", "bs", "st", "mi", "di", "im", "noindent", "displaystyle", "textstyle", "scriptstyle", "scriptscriptstyle", "left", "right", "big", "Big", "bigg", "Bigg", "bigl", "bigr", "Bigl", "Bigr", "small", "footnotesize", "normalsize", "centering", "raggedright", "arraybackslash", "toprule", "midrule", "bottomrule", "hline", "par", "quad", "qquad", "enspace", "enskip", "hfill", "hrulefill", "dotfill", "relax", "ignorespaces"}
DROP_ARGS = {"answerspace": 1, "needlines": 1, "choice": 1, "ExamSource": 1, "TeacherOnly": 1, "ProofComment": 1, "AnswerSpace": 1, "ProofBlank": 1, "label": 1, "importance": 1, "difficulty": 1, "setcounter": 2, "addtocounter": 2, "hspace": 1, "vspace": 1, "Needspace": 1, "workarea": 0, "color": 1}
DROP_ARGS.update({"aux": 1, "LessonMethodApplication": 3, "TeacherExampleFigure": 3,
                  "TeacherExampleFigurePair": 5, "TeacherAuxiliaryFigure": 3,
                  "TeacherAuxiliaryFigurePair": 5, "LessonTeacherDiagrams": 1,
                  "LessonTeacherFigureBlock": 1, "LessonExampleFigure": 1})
ALIASES = {"dfrac": "frac", "tfrac": "frac", "le": "leq", "ge": "geq", "ne": "neq", "cdots": "dots", "ldots": "dots", "emptyset": "varnothing", "to": "rightarrow", "vec": "vector", "overrightarrow": "vector", "lvert": "vert", "rvert": "vert", "lVert": "Vert", "rVert": "Vert"}
SKIP_DIRS = {"build", "output", "archive", "Archive", "qa", "generated", "素材", ".git", "checks"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def uncomment(text):
    return re.sub(r"(?<!\\)%[^\n]*", lambda m: " " * len(m.group()), text)


def group(text, pos, opening="{", closing="}"):
    while pos < len(text) and text[pos].isspace():
        pos += 1
    if pos >= len(text) or text[pos] != opening:
        return None, pos
    start, depth, braces = pos + 1, 1, 0
    pos += 1
    while pos < len(text):
        if text[pos] == "\\":
            pos += 2
            continue
        if opening == "[":
            if text[pos] == "{":
                braces += 1
            elif text[pos] == "}":
                braces -= 1
        if not braces:
            if text[pos] == opening:
                depth += 1
            elif text[pos] == closing:
                depth -= 1
                if not depth:
                    return text[start:pos], pos + 1
        pos += 1
    raise ValueError(f"unclosed {opening} argument")


def one_arg(text, pos):
    value, end = group(text, pos)
    if value is not None:
        return value, end
    while pos < len(text) and text[pos].isspace():
        pos += 1
    match = COMMAND.match(text, pos)
    if match:
        return match.group(), match.end()
    return text[pos:pos+1], min(pos+1, len(text))


def source_badge(text):
    for name in ["ExamSource", "frrProblemSource"]:
        match = re.search(r"\\"+name+r"(?![A-Za-z@])", text)
        if match:
            first, pos = one_arg(text, match.end())
            second, _ = group(text, pos)
            return second if first.startswith("frr") and second is not None else first
    for match in re.finditer(r"\\(?:bs|st|mi|di|im)(?![A-Za-z@])", text):
        value, _ = group(text, match.end(), "[", "]")
        if value and re.search(r"(?:19|20)\d{2}.*T\d+", value):
            return value
    return None


def source_key(label):
    if not label or not re.search(r"(?:19|20)\d{2}.*T\d+", label):
        return None
    text = unicodedata.normalize("NFKC", label)
    text = re.sub(r"[\s·・—:：]|年|区(?=一模|二模)", "", text)
    text = text.replace("新高考I卷", "新高考一卷").replace("新高考II卷", "新高考二卷")
    # A reused subquestion still occupies the original exam's whole T slot.
    # Keep the full badge above for review, but match the owning question here.
    return re.search(r"((?:19|20)\d{2}.*?T\d+)", text).group(1)


def statement_prefix_end(text, start, end):
    """Skip only item/layout/source preamble, never the actual student stem."""
    pos = start
    match = ITEM.match(text, pos)
    if match:
        pos = match.end()
        _, pos = group(text, pos, "[", "]")
    while pos < end:
        while pos < end and text[pos].isspace():
            pos += 1
        match = COMMAND.match(text, pos)
        if not match:
            break
        name = match.group(1)
        if name in {"bs", "st", "mi", "di", "im", "QuestionStart", "QuestionLabel", "noindent"}:
            pos = match.end()
            _, pos = group(text, pos, "[", "]")
        elif name in {"ExamSource", "frrProblemSource"}:
            first, pos = one_arg(text, match.end())
            if name == "frrProblemSource" and first.startswith("frr"):
                _, pos = one_arg(text, pos)
        else:
            break
    return pos


def without_diagram_implementation(text):
    """A second similarity view; exact comparison retains all diagram data."""
    text = student_text(uncomment(text))
    stack, ranges = [], []
    for match in ENV.finditer(text):
        if match.group(1) == "begin":
            stack.append((match.group(2), match.start()))
        elif stack and stack[-1][0] == match.group(2):
            name, start = stack.pop()
            if name in {"tikzpicture", "axis", "pspicture"}:
                ranges.append((start, match.end()))
    # Only outer ranges are replaced, so nested axis/tikz blocks cannot shift
    # the remaining offsets while the text is being replaced.
    outer = [(a,b) for a,b in ranges if not any(c <= a and b <= d and (c,d)!=(a,b) for c,d in ranges)]
    for start, end in sorted(outer, reverse=True):
        text = text[:start]+" <diagram-omitted> "+text[end:]
    return text


def student_text(text):
    """Erase complete answer environments, retaining offsets for source evidence."""
    stack, ranges = [], []
    for match in ENV.finditer(text):
        if match.group(1) == "begin":
            stack.append((match.group(2), match.start()))
        elif stack and stack[-1][0] == match.group(2):
            name, start = stack.pop()
            if name in ANSWER_ENVS:
                ranges.append((start, match.end()))
    for start, end in sorted(ranges, reverse=True):
        text = text[:start] + " " * (end-start) + text[end:]
    return text


class Canonicalizer:
    def __init__(self, blank_has_answer, figures=None, omit_diagram_code=False):
        self.blank_has_answer = blank_has_answer
        self.figures = figures or {}
        self.omit_diagram_code = omit_diagram_code
        self.unresolved_figures = set()

    def tokens(self, text, depth=0):
        if depth > 15:
            raise ValueError("macro expansion exceeds 15 levels")
        out, pos = [], 0
        text = student_text(uncomment(text))
        while pos < len(text):
            char = text[pos]
            if char.isspace() or char in "$~":
                pos += 1
                continue
            if char in "^_":
                value, pos = one_arg(text, pos+1)
                out.extend([char, "{", *self.tokens(value, depth+1), "}"])
                continue
            if char == "{":
                value, pos = group(text, pos)
                # TeX grouping alone is layout; semantic argument grouping is
                # explicitly restored by frac/sqrt/exponent/vector handlers.
                out.extend(self.tokens(value, depth+1))
                continue
            match = COMMAND.match(text, pos)
            if match:
                name, pos = match.group(1), match.end()
                if name in DROP_ARGS:
                    _, end = group(text, pos, "[", "]")
                    pos = end
                    for _ in range(DROP_ARGS[name]):
                        _, pos = one_arg(text, pos)
                    continue
                if name == "frrProblemSource":
                    _, pos = one_arg(text, pos)
                    # FRR uses two arguments, legacy Homework uses one.
                    if not self.blank_has_answer:
                        _, pos = one_arg(text, pos)
                    continue
                if name == "StudentOnly":
                    value, pos = one_arg(text, pos)
                    out.extend(self.tokens(value, depth+1))
                    continue
                if name in {"LessonStudentDiagrams", "LessonStudentDiagram", "LessonExampleFigures"}:
                    arity = {"LessonStudentDiagrams": 1, "LessonStudentDiagram": 2, "LessonExampleFigures": 5}[name]
                    values = []
                    for _ in range(arity):
                        value, pos = one_arg(text, pos)
                        values.append(value)
                    visible = values[{"LessonStudentDiagrams": 0, "LessonStudentDiagram": 1, "LessonExampleFigures": 2}[name]]
                    out.extend(self.tokens(visible, depth+1))
                    continue
                if name == "LessonFill":
                    _, pos = one_arg(text, pos)
                    _, pos = one_arg(text, pos)
                    out.append("□")
                    continue
                if name == "AnswerBlank":
                    out.append("□")
                    continue
                if name in {"blank", "underlines", "underline"}:
                    _, pos = group(text, pos, "[", "]")
                    if name == "underline" or (name == "blank" and self.blank_has_answer):
                        value, pos = one_arg(text, pos)
                        if name == "underline" and re.sub(r"\\(?:quad|qquad|hspace)(?:\{[^}]*\})?|\s", "", value):
                            out.extend(self.tokens(value, depth+1))
                            continue
                    out.append("□")
                    continue
                if name in IGNORE or name in {",", ";", ":", "!", " ", "\\"}:
                    if name in {"bs", "st", "mi", "di", "im"}:
                        _, pos = group(text, pos, "[", "]")
                    continue
                if name in WRAPPERS:
                    value, pos = one_arg(text, pos)
                    out.extend(self.tokens(value, depth+1))
                    continue
                if name in {"textcolor", "colorbox"}:
                    _, pos = one_arg(text, pos)
                    value, pos = one_arg(text, pos)
                    out.extend(self.tokens(value, depth+1))
                    continue
                if name in {"item", "task"}:
                    label, pos = group(text, pos, "[", "]")
                    out.append("<choice>" if name == "task" else "<part>")
                    if label and not re.fullmatch(r"[\s（）()\d一二三四五六七八九十.、]+", label):
                        out.extend(self.tokens(label, depth+1))
                    continue
                if name in {"begin", "end"}:
                    env, pos = one_arg(text, pos)
                    if name == "begin":
                        _, pos = group(text, pos, "[", "]")
                        if env in {"tabular", "tabular*", "array"}:
                            _, pos = one_arg(text, pos)
                        if env in {"tasks", "choices"}:
                            cols = re.match(r"\s*\(\d+\)", text[pos:])
                            if cols:
                                pos += cols.end()
                    if env in {"tikzpicture", "axis"}:
                        out.extend(["<diagram>", name])
                    continue
                if name in {"frac", "dfrac", "tfrac", "binom", "dbinom", "tbinom"}:
                    first, pos = one_arg(text, pos)
                    second, pos = one_arg(text, pos)
                    cmd = "binom" if name.endswith("binom") else "frac"
                    out.extend(["\\"+cmd, "{", *self.tokens(first, depth+1), "}", "{", *self.tokens(second, depth+1), "}"])
                    continue
                if name == "sqrt":
                    index, pos = group(text, pos, "[", "]")
                    value, pos = one_arg(text, pos)
                    out.append("\\sqrt")
                    if index is not None:
                        out.extend(["[", *self.tokens(index, depth+1), "]"])
                    out.extend(["{", *self.tokens(value, depth+1), "}"])
                    continue
                if name in {"vec", "overrightarrow", "vector"}:
                    value, pos = one_arg(text, pos)
                    out.extend(["\\vector", "{", *self.tokens(value, depth+1), "}"])
                    continue
                if name in {"R", "N", "Z", "Q", "C"}:
                    out.extend(["\\mathbb", "{", name, "}"])
                    continue
                if name in {"mathbb", "mathcal", "mathfrak", "boldsymbol", "mathbf", "symbf", "overline"}:
                    value, pos = one_arg(text, pos)
                    out.extend(["\\"+name, "{", *self.tokens(value, depth+1), "}"])
                    continue
                if name.startswith("Fig") or name.startswith("HO"):
                    if self.omit_diagram_code:
                        out.append("<diagram-omitted>")
                    elif name in self.figures:
                        out.extend(["<diagram>", *self.tokens(self.figures[name], depth+1), "</diagram>"])
                    else:
                        self.unresolved_figures.add(name)
                        out.append("<unresolved-diagram:"+name+">")
                    continue
                if name in {"includegraphics", "input"}:
                    _, pos = group(text, pos, "[", "]")
                    value, pos = one_arg(text, pos)
                    self.unresolved_figures.add(name+":"+value)
                    out.append("<diagram-omitted>" if self.omit_diagram_code else "<unresolved-diagram:"+value+">")
                    continue
                out.append("\\"+ALIASES.get(name, name))
                continue
            # Normalize typography, without erasing decimal points, signs,
            # quantifiers, endpoints or mathematical punctuation.
            char = {"（": "(", "）": ")", "，": ",", "、": ",", "；": ";", "：": ":", "．": "。", "−": "-", "＝": "=", "“": '"', "”": '"'}.get(char, char)
            if char not in "。！？“”\"":
                out.append(char)
            pos += 1
        return out


def read_inputs(paths):
    result = {}
    for path in sorted(set(paths)):
        data = path.read_bytes()
        result[path] = {"text": data.decode("utf-8"), "sha256": sha(data), "bytes": len(data)}
    return result


def figure_definitions(inputs, source):
    defs = {}
    # Definitions belong to the question's directory, not to another lesson
    # that happens to reuse a macro name. Included subdirectories are retained.
    for path, info in inputs.items():
        if path == source or (path.parent == source.parent and re.search(r"figure|diagram", path.name, re.I)):
            text = uncomment(info["text"])
            for match in re.finditer(r"\\(?:newcommand|renewcommand|providecommand)\s*\{\\((?:Fig|HO)[A-Za-z@]+)\}\s*", text):
                try:
                    value, _ = group(text, match.end())
                    if value is not None:
                        defs[match.group(1)] = value
                except ValueError:
                    pass
    return defs


def extract(path, info, family, checker, helpers, all_inputs):
    raw, clean = info["text"], uncomment(info["text"])
    nodes = checker.environments(clean, str(path))
    targets = []
    for node in nodes:
        if node.name not in {"example", "exercise", "questionbody"}:
            continue
        ancestor = node.parent
        if any(parent.name in ANSWER_ENVS for parent in ancestors(node)):
            continue
        if node.name == "questionbody" and any(parent.name == "example" for parent in ancestors(node)):
            continue
        start, end = node.body_start, node.body_end
        text = clean[start:end]
        badge = source_badge(text)
        if node.name in {"example", "exercise"}:
            # (2026-12-06: the unified mms exercise block has the same three optional arguments as example.)
            # Source badge and requested writing height are not the stem.
            # A third optional argument is an actual question diagram.
            opts, cursor = [], 0
            while len(opts) < 3:
                value, next_pos = group(text, cursor, "[", "]")
                if value is None:
                    break
                opts.append(value)
                cursor = next_pos
            text = text[cursor:] + ("\n"+opts[2] if len(opts) == 3 and not opts[2].lstrip().startswith("\\aux") else "")
            badge = badge or (opts[0] if opts else None)
        targets.append((node.start, end, node.name, text, badge))
    if family != "MMS2":
        for parent in nodes:
            if parent.name not in {"problem", "problems"} or any(a.name in ANSWER_ENVS for a in ancestors(parent)):
                continue
            for index, (start, body) in enumerate(helpers["split_items"](clean, nodes, parent), 1):
                end = start + len(body) + len(ITEM.match(clean, start).group())
                if any(start <= node.start < end and node.name in {"questionbody", "example", "exercise"} for node in nodes):
                    continue
                targets.append((start, end, "problem-item", body, source_badge(body)))
    if family == "CANDIDATE" and not targets:
        # A prescreen file may be just one proposed student-visible question,
        # with optional source comment, choices and a solution environment.
        targets.append((0, len(clean), "candidate-snippet", clean, source_badge(clean)))
    targets.sort()
    records, claimed_source_positions = [], set()
    figures = figure_definitions(all_inputs, path)
    for ordinal, (start, end, kind, text, badge) in enumerate(targets, 1):
        preceding = [m for m in SOURCE_ID.finditer(raw, 0, start)
                     if m.start() not in claimed_source_positions]
        prefix_end = statement_prefix_end(clean, start, end) if kind in {"problem-item", "candidate-snippet"} else start
        interior = list(SOURCE_ID.finditer(raw, start, prefix_end))
        # split_items ends at the next \item, so its trailing comments may
        # already describe the NEXT question. Never use all interior comments.
        marker = interior[0] if interior else (preceding[-1] if preceding else None)
        source_id = marker.group(1) if marker else None
        if marker:
            claimed_source_positions.add(marker.start())
        normalizer = Canonicalizer(blank_has_answer=(family != "FRR"), figures=figures)
        tokens = normalizer.tokens(text)
        normalized = " ".join(tokens)
        similarity = " ".join(Canonicalizer(blank_has_answer=(family != "FRR"), figures=figures,
                                            omit_diagram_code=True).tokens(without_diagram_implementation(text)))
        records.append({"record_id": f"{path}:{raw.count(chr(10), 0, start)+1}:{start}", "path": str(path), "line": raw.count("\n", 0, start)+1,
                        "family": family, "source_id": source_id, "ordinal": ordinal, "kind": kind,
                        "source_badge": badge, "source_key": source_key(badge),
                        "added": bool(source_id and re.fullmatch(r"EVII-M2-\d{2}-P(?:0[7-9]|[1-9]\d)", source_id)),
                        "source_sha256": info["sha256"], "stem_tex_sha256": sha(text.encode()), "normalized_sha256": sha(normalized.encode()),
                        "normalized": normalized, "similarity_normalized": similarity,
                        "similarity_normalized_sha256": sha(similarity.encode()),
                        "token_count": len(tokens), "unresolved_diagrams": sorted(normalizer.unresolved_figures)})
    expected_ids = [m.group(1) for m in SOURCE_ID.finditer(raw)]
    assigned_ids = [r["source_id"] for r in records if r["source_id"]]
    coverage = {"path": str(path), "source_sha256": info["sha256"], "extracted_stems": len(records),
                "expected_comment_ids": expected_ids, "assigned_ids": assigned_ids,
                "unassigned_comment_ids": sorted(set(expected_ids)-set(assigned_ids)),
                "multiply_assigned_ids": sorted(k for k,v in Counter(assigned_ids).items() if v>1),
                "items_without_source_id": [r["line"] for r in records if not r["source_id"]],
                "question_containers": dict(Counter(n.name for n in nodes if n.name in {"example", "exercise", "questionbody", "problem", "problems"})),
                "scope_note": "Expected IDs are provenance comments, not an independent proof that every possible TeX question syntax was recognized."}
    return records, coverage


def ancestors(node):
    parent = node.parent
    while parent is not None:
        yield parent
        parent = parent.parent


def corpus_paths(lecture_roots, frr_root):
    paths = {}
    for root in lecture_roots:
        for path in root.glob("Lessons/**/*.tex"):
            if not set(path.relative_to(root).parts) & SKIP_DIRS:
                paths[path.resolve()] = root.name
    for path in frr_root.glob("Volume*/Chapter*/**/*.tex"):
        if not set(path.relative_to(frr_root).parts) & SKIP_DIRS:
            paths[path.resolve()] = "FRR"
    # The separate top-level Review/ReviewTopic sources are active material,
    # too; wrappers with no question environment simply yield no stem.
    for path in frr_root.glob("*.tex"):
        paths[path.resolve()] = "FRR"
    return paths


def ref(record):
    return {key: record[key] for key in ["record_id", "path", "line", "family", "source_id", "source_badge", "ordinal", "added", "source_sha256", "normalized_sha256", "unresolved_diagrams"]}


def grams(value):
    return {value[i:i+3] for i in range(max(1, len(value)-2))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--lecture-root", type=Path, action="append")
    parser.add_argument("--frr-root", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--candidate-file", type=Path, action="append", default=[],
                        help="prescreen a proposed TeX stem before editing the book; repeat for several files")
    parser.add_argument("--replace-source-id", action="append", default=[],
                        help="in candidate mode, exclude the existing book slot that this candidate would replace")
    parser.add_argument("--draft", action="store_true")
    parser.add_argument("--top-per-task", type=int, default=3)
    parser.add_argument("--min-similarity", type=float, default=.72)
    parser.add_argument("--report", type=Path, default=ROOT / "output/qa/Book/mms2-stem-duplicates.json")
    args = parser.parse_args()
    if not 0 <= args.min_similarity <= 1 or args.top_per_task < 0:
        parser.error("similarity must be in [0,1] and top-per-task nonnegative")
    if args.replace_source_id and not args.candidate_file:
        parser.error("--replace-source-id is only valid with --candidate-file")
    root = args.root.resolve()
    lectures = [p.resolve() for p in (args.lecture_root or [root.parent/"2026Fall", root.parent/"2027Winter"])]
    frr = (args.frr_root or root.parent.parent/"课程LaTeX/FirstRoundReview").resolve()
    manifest_path = (args.manifest or root/"book/mms2-task-order.json").resolve()
    errors, warnings = [], []
    for path in [*lectures, frr, manifest_path, *args.candidate_file]:
        if not path.exists():
            errors.append(f"missing required corpus/manifest: {path}")
    helpers = runpy.run_path(str(root/"scripts/check_workbook.py"), run_name="_stem_parser")
    checker = helpers["Checker"](root)
    paths = corpus_paths(lectures, frr)
    own_paths = sorted((root/"Exercises-MMS2").glob("Exercise[0-9][0-9]/content.tex"))
    if len(own_paths) != 20:
        errors.append(f"expected 20 MMS2 content files, found {len(own_paths)}")
    paths.update({p.resolve(): "MMS2" for p in own_paths})
    for path in args.candidate_file:
        path = path.resolve()
        if path in paths:
            errors.append(f"candidate must be a separate draft file, not an existing corpus input: {path}")
        else:
            paths[path] = "CANDIDATE"
    paths = {path: family for path, family in paths.items() if path.is_file()}
    # Figure definition inputs are bound even when they contain no tasks.
    for path in list(paths):
        for extra in path.parent.glob("*.tex"):
            if re.search(r"figure|diagram", extra.name, re.I):
                paths.setdefault(extra.resolve(), paths[path])
    inputs = read_inputs(paths)
    records, homework_coverage = [], []
    for path, info in inputs.items():
        try:
            extracted, coverage = extract(path, info, paths[path], checker, helpers, inputs)
            records.extend(extracted)
            if any(part.lower() == "homework" for part in path.parts) and paths[path] not in {"MMS2", "CANDIDATE"}:
                homework_coverage.append(coverage)
                if coverage["unassigned_comment_ids"] or coverage["multiply_assigned_ids"] or coverage["items_without_source_id"]:
                    errors.append(f"{path}: Homework provenance coverage is incomplete or ambiguous")
        except (ValueError, TypeError) as exc:
            errors.append(f"{path}: stem extraction failed ({exc})")
    errors.extend(checker.errors)
    own = [r for r in records if r["family"] == "MMS2"]
    queries = ([r for r in records if r["family"] == "CANDIDATE"] if args.candidate_file else own)
    missing_replacements = set(args.replace_source_id)-{r["source_id"] for r in own}
    if missing_replacements:
        errors.append(f"replacement slots do not exist in the current book: {sorted(missing_replacements)}")
    if args.candidate_file and not queries:
        errors.append("candidate files yielded no student-visible stems")
    manifest_data = manifest_path.read_bytes() if manifest_path.exists() else b"{}"
    try:
        manifest = json.loads(manifest_data)
        expected = [sid for entry in manifest["units"].values() for sid in entry["task_order"]]
        actual = [r["source_id"] for r in own]
        if actual != expected:
            message = f"live source order/count differs from manifest: actual={len(actual)}, manifest={len(expected)}"
            (warnings if args.draft else errors).append(message)
        ordinals = {sid: i for entry in manifest["units"].values() for i, sid in enumerate(entry["task_order"], 1)}
        for record in own:
            record["manifest_ordinal"] = ordinals.get(record["source_id"])
    except (ValueError, KeyError, TypeError) as exc:
        errors.append(f"invalid manifest: {exc}")
    if any(not r["source_id"] or not r["token_count"] for r in own):
        errors.append("every MMS2 task must have a stable source ID and a nonempty student-visible stem")
    duplicates = defaultdict(list)
    comparison_records = [r for r in records if not (r["family"] == "MMS2" and r["source_id"] in args.replace_source_id)]
    query_ids = {r["record_id"] for r in queries}
    for record in comparison_records:
        if record["token_count"] and not record["unresolved_diagrams"]:
            duplicates[record["normalized_sha256"]].append(record)
    exact = [{"normalized_sha256": key, "normalized": group[0]["normalized"], "members": [ref(r) for r in group]}
             for key, group in duplicates.items() if len(group) > 1 and any(r["record_id"] in query_ids for r in group)]
    by_source = defaultdict(list)
    for record in comparison_records:
        if record["source_key"]:
            by_source[record["source_key"]].append(record)
    source_reuse = [{"source_key": key, "members": [{**ref(r), "normalized": r["normalized"]} for r in group]}
                    for key, group in by_source.items() if len(group) > 1 and any(r["record_id"] in query_ids for r in group)]
    # Spaces are token boundaries for exact comparison. Similarity screens the
    # compact visible string, which is more tolerant of harmless TeX wrappers.
    compact = [r["similarity_normalized"].replace(" ", "") for r in comparison_records]
    gram_sets = [grams(value) for value in compact]
    index = {r["record_id"]: i for i, r in enumerate(comparison_records)}
    ranked = []
    for record in queries:
        i = index[record["record_id"]]
        candidates = []
        for j, other in enumerate(comparison_records):
            if i == j or record["normalized_sha256"] == other["normalized_sha256"]:
                continue
            a, b = compact[i], compact[j]
            if min(len(a), len(b)) / max(len(a), len(b), 1) < .42:
                continue
            intersection = len(gram_sets[i] & gram_sets[j])
            dice = 2*intersection/max(len(gram_sets[i])+len(gram_sets[j]), 1)
            if dice < max(.18, args.min_similarity-.35):
                continue
            sequence = SequenceMatcher(None, a, b, autojunk=False).ratio()
            score = max(sequence, dice)
            if score >= args.min_similarity:
                candidates.append({"similarity": round(score, 6), "sequence_ratio": round(sequence, 6), "trigram_dice": round(dice, 6), "other": ref(other), "other_normalized": other["normalized"], "other_similarity_normalized": other["similarity_normalized"]})
        candidates.sort(key=lambda x: (-x["similarity"], x["other"]["record_id"]))
        if candidates[:args.top_per_task]:
            ranked.append({"task": ref(record), "normalized": record["normalized"], "similarity_normalized": record["similarity_normalized"], "candidates": candidates[:args.top_per_task]})
    changed = []
    for path, info in inputs.items():
        try:
            same = sha(path.read_bytes()) == info["sha256"]
        except OSError:
            same = False
        if not same:
            changed.append(str(path))
    if changed:
        (warnings if args.draft else errors).append(f"{len(changed)} source inputs changed during scan; rerun on frozen sources")
    report = {"schema_version": 1, "generated_at": datetime.now(timezone.utc).isoformat(), "draft": args.draft,
              "tool": {"path": str(Path(__file__).resolve()), "sha256": sha(Path(__file__).read_bytes())},
              "status": "FAIL" if errors or exact or source_reuse else ("DRAFT" if args.draft else "PASS"), "errors": errors, "warnings": warnings,
              "scope": {"mms2_root": str(root), "lecture_roots": list(map(str, lectures)), "frr_root": str(frr), "manifest": str(manifest_path), "manifest_sha256": sha(manifest_data), "mode": "prescreen" if args.candidate_file else "full-book", "candidate_files": [str(p.resolve()) for p in args.candidate_file], "excluded_replacement_slots": args.replace_source_id},
              "counts": {"inputs": len(inputs), "all_stems": len(records), "mms2_tasks": len(own), "added_tasks": sum(r["added"] for r in own), "query_stems": len(queries), "homework_files": len(homework_coverage), "homework_stems": sum(x["extracted_stems"] for x in homework_coverage), "by_family": dict(Counter(r["family"] for r in records)), "exact_duplicate_groups": len(exact), "source_reuse_candidate_groups": len(source_reuse), "tasks_with_similar_candidates": len(ranked)},
              "policy": {"exact": "hard failure only for complete normalized student stems with resolved diagram data", "source_reuse": "hard failure for exact normalized owning exam T-slot identity, including reused subquestions; the dedicated source-register gate remains required", "similarity": "human review required; a score is not evidence of duplication; a second view omits diagram implementation while exact fingerprints retain it", "min_similarity": args.min_similarity, "top_per_task": args.top_per_task, "answers": "TeacherOnly, solution/answer/analysis/approach/remark/proof and blank answer arguments excluded", "graphics": "local zero-argument Fig/HO definitions expanded; unknown figures retained and excluded from exact hard decisions", "limitations": "No algebraic equivalence, OCR, macro expansion engine or paraphrase inference. Diagram formatting differences can prevent exact matching. Source-register identity checks remain required. Homework coverage lists per-file active course sources and provenance ownership; a total stem count alone is not a coverage claim."},
              "inputs": [{"path": str(p), "sha256": v["sha256"], "bytes": v["bytes"]} for p, v in inputs.items()], "inputs_changed_during_scan": changed,
              "homework_coverage": homework_coverage,
              "exact_duplicates": exact, "source_reuse_candidates": source_reuse, "similarity_candidates": ranked, "records": records}
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], **report["counts"], "errors": len(errors), "warnings": len(warnings), "report": str(args.report.resolve())}, ensure_ascii=False))
    return 1 if errors or exact or source_reuse else 0


if __name__ == "__main__":
    sys.exit(main())
