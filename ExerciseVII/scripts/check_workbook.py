#!/usr/bin/env python3
"""Check the Exercise source contract, not mathematical or PDF acceptance.

(2026-12-06: ported to the unified mms markup. Units are written with \\unit,
example / exercise / hint / solution / proof / remark blocks, \\difficulty, parts,
\\answerspace and \\answertable; theory with definition / axiom / theorem /
corollary and theoremproof; roles with \\theoryrole; proofs with \\registerproofs;
figures with figurerow / \\rowfigure / \\centerfigure. The old FRR checks of
EVExerciseHeading, QuestionStart, TeacherOnly and the FRR template manifest are gone.)

--root and --report allow isolated regression fixtures without changing the book.
No mathematical topic, property name, fixed blank count, or proof wording is pinned.
"""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ENVIRONMENT = re.compile(r"\\(begin|end)\s*\{([A-Za-z*]+)\}")
ITEM = re.compile(r"\\item(?![A-Za-z@])(?:\s*\[[^\]]*\])?")
MATH = re.compile(r"\$\$(.*?)\$\$|(?<![\\$])\$(?!\$)(.*?)(?<![\\$])\$(?!\$)", re.S)
QUOTES = re.compile(r"[“”‘’「」『』]")
THEORY_TYPES = {"definition": "def:", "axiom": "ax:", "theorem": "thm:", "corollary": "cor:"}
FOUNDATION_SOURCE = "Chapters/Chapter00/content.tex"
FOUNDATION_TITLE = "基础符号、定义与公理"
FOUNDATION_SECTIONS = [f"sec:foundation:{name}" for name in
                       ("proof", "algebra", "functions", "sequences", "vectors", "analytic-geometry", "geometry")]
BOOK_CHAPTERS = [
    ("1", "计数、概率与统计", 1, 4),
    ("2", "命题与证明方法", 5, 9),
    ("3", "极限、连续与导数", 10, 15),
    ("4", "向量、解析几何与空间", 16, 20),
]
LAST_EXERCISE = 20
UNITS_SOURCE = "book/units-MMS1.tex"
# Pure markup that must no longer occur anywhere in the project sources.
OLD_MARKUP = re.compile(
    r"\\(?:TeacherOnly|StudentOnly|ProofComment|QuestionStart|QuestionLabel|AnswerSpace|ProofBlank|"
    r"ExamSource|EVChallenge|EVTask[A-Za-z]*|EVPart[A-Za-z]*|EVSideFigure|EVExerciseHeading|EVExercisesBegin|"
    r"EVIncludeExercise|EVIncludeFoundations|EVDeclare[A-Za-z]*|EVRegisterTheoryProofs|EVDiagramCell|"
    r"FRRDiagram[A-Za-z]*|FRRMainMatter|subansweritem|bs|st|mi|di)(?![A-Za-z@])|"
    r"\\(?:begin|end)\{(?:problem|proofstage|learningnote|questionbody|subproblem|subanswer|numproblem|"
    r"numproblemblock|numanswer|evproof|evdefinition|evaxiom|evtheorem|evcorollary|evdiagramrow|"
    r"evdefinitiongroup)\}|\bfrr[A-Z][A-Za-z]*|frr/")
MANUAL_CHECKS = [
    "Mathematical correctness and complete proofs, including each blank's actual value",
    "D/A/B/K/T/C identities, theorem premises, proof order and absence of circular references",
    "Related subquestions, substantive proof load, concise explanations and sparse emphasis",
    "External source authenticity and comparison with FirstRoundReview source registers",
    "Compilation, full-page visual inspection and actual PDF navigation",
]
BLOCK_ORDER = ["hint", "approach", "thinkmap", "analysis", "solution", "proof", "remark"]


# The lines with which a unit file compiles by itself (styles/mmsunit.cls):
# blanked before a unit is checked, so that offsets and lines are kept.
UNIT_ALONE = re.compile(r"^(?:\\documentclass\[[^\]\n]*\]\{mmsunit\}[^\n]*|\\begin\{document\}|\\end\{document\})[ \t]*$", re.M)


def without_unit_alone(text):
    return UNIT_ALONE.sub(lambda m: " " * len(m.group()), text)


def uncomment(text):
    # Preserve offsets and lines for ownership and adjacent provenance checks.
    return re.sub(r"(?<!\\)%[^\n]*", lambda m: " " * len(m.group()), text)


def braced(text, start):
    """Read a balanced TeX argument; escaped braces do not change its depth."""
    if start >= len(text) or text[start] != "{":
        raise ValueError("expected a braced argument")
    depth, index = 1, start + 1
    while index < len(text):
        if text[index] == "\\":
            index += 2
            continue
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if not depth:
                return text[start + 1:index], index + 1
        index += 1
    raise ValueError("unbalanced braced argument")


def arguments(text, command):
    values = []
    for match in re.finditer(r"\\" + re.escape(command) + r"(?![A-Za-z@])\s*", text):
        value, end = braced(text, match.end())
        values.append((value, match.start(), end))
    return values


def command_records(text, command, arity):
    records = []
    for match in re.finditer(r"\\" + re.escape(command) + r"(?![A-Za-z@])\s*", text):
        cursor, values = match.end(), []
        for _ in range(arity):
            while cursor < len(text) and text[cursor].isspace():
                cursor += 1
            value, cursor = braced(text, cursor)
            values.append(value)
        records.append((values, match.start(), cursor))
    return records


def erase(text, ranges):
    for start, end in sorted(ranges, reverse=True):
        text = text[:start] + " " * (end - start) + text[end:]
    return text


class Environment:
    def __init__(self, name, start, body_start, parent):
        self.name, self.start, self.body_start = name, start, body_start
        self.parent = parent
        self.body_end = self.end = None

    def body(self, text):
        return text[self.body_start:self.body_end]


class Checker:
    def __init__(self, root):
        self.root = root
        self.errors, self.checks = [], []

    def require(self, condition, message):
        (self.checks if condition else self.errors).append(message)

    def read(self, relative):
        try:
            text = (self.root / relative).read_text(encoding="utf-8")
            return without_unit_alone(text) if str(relative).endswith("content.tex") else text
        except (OSError, UnicodeError) as exc:
            self.errors.append(f"{relative}: cannot read source ({exc})")
            return ""

    def environments(self, text, label):
        stack, nodes = [], []
        for match in ENVIRONMENT.finditer(text):
            kind, name = match.groups()
            if kind == "begin":
                node = Environment(name, match.start(), match.end(), stack[-1] if stack else None)
                stack.append(node)
                nodes.append(node)
            elif not stack or stack[-1].name != name:
                self.errors.append(f"{label}: unmatched or misnested end of {name}")
            else:
                node = stack.pop()
                node.body_end, node.end = match.start(), match.end()
        self.errors.extend(f"{label}: unclosed environment {node.name}" for node in stack)
        return [node for node in nodes if node.end is not None]

    def math_style(self, label, text):
        plain = uncomment(text)
        self.require(not re.search(r"\\(?:vec|mathbf|boldsymbol|symbf)\b", plain),
                     f"{label}: vectors use overrightarrow, including the zero vector and AB")
        self.require(not re.search(r"\\(?:frac|tfrac)(?![A-Za-z@])", plain), f"{label}: fractions use dfrac")
        self.require(not re.search(r"\\[\[\]()]", plain), f"{label}: dollar math delimiters")
        covered = []
        for match in MATH.finditer(plain):
            covered.append(match.span())
            formula = match.group(1) if match.group(1) is not None else match.group(2)
            line = plain[:match.start()].count("\n") + 1
            where = f"{label}:{line}"
            # Prose in text arguments does not use mathematical delimiters.
            prose = arguments(formula, "text")
            formula = erase(formula, [(start, end) for _, start, end in prose])
            # The optional root index is a TeX argument, not a pair of brackets.
            formula = re.sub(r"(\\sqrt)\s*\[([^\]]*)\]", r"\1 \2 ", formula)
            depth, paired = 0, True
            for delimiter in re.finditer(r"\\(left|right)\b", formula):
                depth += 1 if delimiter.group(1) == "left" else -1
                paired = paired and depth >= 0
            self.require(paired and depth == 0, f"{where}: paired left/right delimiters")
            for delimiter in re.finditer(r"[()\[\]|]|\\[{}|]|\\(?:lvert|rvert|lVert|rVert|vert|Vert)\b", formula):
                self.require(bool(re.search(r"\\(?:left|right)\s*$", formula[:delimiter.start()])),
                             f"{where}: sized math delimiter {delimiter.group()}")
            for op in re.finditer(r"\\(?:sum|prod|int|iint|iiint|oint|bigcup|bigcap)(?![A-Za-z@])", formula):
                self.require(bool(re.search(r"\\displaystyle\s*$", formula[:op.start()])),
                             f"{where}: explicit displaystyle before {op.group()}")
        self.require(not re.search(r"(?<!\\)\$", erase(plain, covered)), f"{label}: matched dollar math delimiters")

    def prose_style(self, label, text):
        self.require(not QUOTES.search(text), f"{label}: no quotation marks in student-facing text")
        self.require("本册不证" not in text, f"{label}: no obsolete unproved-theorem labels")
        for pattern, description in [
            (r"作答说明|使用说明|学习目标|作答指南|导航介绍|概念详解|\\begin\{frontnote\}", "no introductory or concept-review blocks"),
            (r"\\begin\{chapterconcepts\}|\\conceptentry\b", "no forced chapter concept register"),
            (r"\\(?:vspace|smallskip|medskip|bigskip|newpage|clearpage|pagebreak)\b", "no local spacing/page commands"),
            (r"\\(?:sectionrecap|recapitem)\b|章节回看|节末回看", "no recap blocks"),
            (r"核验|不是.{0,40}而是|显然|易知|不难看出", "no prohibited prose shortcuts"),
            (r"\\(?:underline|hrulefill|dotfill|bfseries)\b", "no ruled writing areas or unscoped bold"),
            (r"改编自|整理自|题源ID[：:]|精确路径[：:]", "no visible provenance/editorial labels"),
        ]:
            self.require(not re.search(pattern, text), f"{label}: {description}")
        bold = arguments(text, "textbf")
        for value, start, end in bold:
            self.require(not re.fullmatch(r"\s*(?:定义|公理|定理|推论)(?:\s*\d+)?(?:[（(].*[）)])?\s*", value),
                         f"{label}: theory headings use formal environments, not manual textbf")
            self.require(bool(value.strip()) and not re.search(r"\n\s*\n|\\(?:par|begin|end)\b", value),
                         f"{label}: textbf marks a local keyword/condition, not a paragraph")
            left = text.rfind("\n\n", 0, start) + 2
            right = text.find("\n\n", end)
            right = len(text) if right < 0 else right
            paragraph = text[left:right]
            outside = erase(paragraph, [(a-left, b-left) for _, a, b in bold if left <= a and b <= right])
            outside = re.sub(r"\\(?:AnswerSpace|ProofBlank|label)\s*\{[^{}]*\}", "", outside)
            outside = re.sub(r"\\(?:begin|end)\s*\{[^{}]*\}(?:\s*\{[^{}]*\})?", "", outside)
            outside = re.sub(r"\\[A-Za-z@]+", "", outside)
            self.require(bool(re.search(r"[\w\u3400-\u9fff]", outside)),
                         f"{label}: no entire paragraph/question is wrapped in textbf")
        return len(bold)


def contained(nodes, owner, name, direct=False):
    return [node for node in nodes if node.name == name and owner.body_start <= node.start < node.end <= owner.body_end
            and (not direct or node.parent is owner)]


def owner_at(nodes, position):
    matches = [node for node in nodes if node.body_start <= position < node.body_end]
    return max(matches, key=lambda node: node.start, default=None)


def split_items(text, nodes, owner):
    markers = [match for match in ITEM.finditer(text, owner.body_start, owner.body_end)
               if owner_at(nodes, match.start()) is owner]
    return [(match.start(), text[match.end():markers[index+1].start() if index+1 < len(markers) else owner.body_end])
            for index, match in enumerate(markers)]


def blank_answer_count(answer):
    """Count explicit blank answers, shielding commas inside TeX mathematics."""
    masked = MATH.sub(lambda match: "MATHVALUE", answer)
    collective = r"(?:填空|[一二三四五六七八九十两\d]+空|各空)\s*(?:依次)?\s*(?:为|是|填(?:入)?)|依次\s*(?:为|填(?:入)?)|(?:^|[。．\n])\s*填(?:入)?\s*(?=MATHVALUE)"
    lengths = []
    for match in re.finditer(collective, masked):
        clause = re.split(r"[。．]|\\par\b|\n\s*\n", masked[match.end():], maxsplit=1)[0]
        lengths.append(sum(bool(re.search(r"MATHVALUE|[\u3400-\u9fff]|[A-Za-z0-9]", part))
                           for part in re.split(r"[、，,；;]", clause)))
    numbered = set(re.findall(r"第([一二三四五六七八九十两\d]+)空\s*(?:为|是|填(?:入)?)", masked))
    return max(lengths + [len(numbered), 0])


def optional_argument(text, start):
    """Read a theorem's optional title without confusing nested TeX braces."""
    while start < len(text) and text[start].isspace():
        start += 1
    if start >= len(text) or text[start] != "[":
        return "", start
    index, braces, brackets = start + 1, 0, 1
    while index < len(text):
        char = text[index]
        if char == "\\":
            index += 2
            continue
        if char == "{":
            braces += 1
        elif char == "}":
            braces -= 1
        elif not braces and char in "[]":
            brackets += 1 if char == "[" else -1
            if not brackets:
                return text[start + 1:index], index + 1
        index += 1
    raise ValueError("unbalanced optional theory title")


def references(text):
    found = []
    for match in re.finditer(r"\\(?:ref|eqref|autoref|nameref|pageref|cref|Cref)\*?\s*\{", text):
        value, _ = braced(text, match.end() - 1)
        found.extend((part.strip(), match.start()) for part in value.split(","))
    return found


def registry_units(checker, source, cls):
    """(number, title, relative path) of every \\includeunit, titles from \\declareunit."""
    clean = uncomment(checker.read(source))
    structure = uncomment(checker.read(f"book/structure-{cls}.tex"))
    titles = {n: (c, t) for (n, c, t), _, _ in command_records(structure, "declareunit", 3)}
    units = [(n, titles.get(n, ("", ""))[1], rel + ".tex") for (n, rel), _, _ in
             command_records(clean, "includeunit", 2)]
    return units, titles


def register_rows(text, checker):
    headers, rows = None, {}
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if cells and cells[0] == "题目 ID":
            headers = cells
        elif cells and cells[0].startswith("EVII-"):
            checker.require(headers is not None and len(cells) == len(headers), "source register has complete table rows")
            if headers is None or len(cells) != len(headers):
                continue
            checker.require(cells[0] not in rows, f"{cells[0]}: unique source-register identity")
            rows[cells[0]] = dict(zip(headers, cells))
    checker.require(bool(rows), "source register has active provenance records")
    return rows


def split_blocks(clean, nodes, start, end):
    """Top-level environments in clean[start:end] (parent None) as (name, node) in order."""
    return [(n.name, n) for n in nodes if n.parent is None and start <= n.start < n.end <= end]


def check_blocks(checker, where, names, solutionlike_required=True, allow_hint=True):
    """names: block names following one exercise, in order."""
    order = [BLOCK_ORDER.index(x) for x in names if x in BLOCK_ORDER]
    checker.require(order == sorted(order) and len(set(order)) == len(order),
                    f"{where}: blocks follow hint, approach, thinkmap, analysis, solution/proof, remark")
    checker.require(sum(x in {"solution", "proof"} for x in names) == 1, f"{where}: exactly one solution or proof")
    checker.require(allow_hint or "hint" not in names, f"{where}: no hint in this class")
    checker.require(all(x in BLOCK_ORDER for x in names), f"{where}: only known blocks follow an exercise")


def check_unit(checker, number, title, relative, register, cls="MMS1"):
    text = checker.read(relative)
    clean = uncomment(text)
    label = relative
    checker.require("% !FRR editorial-standard: 2026-07" in text, f"{label}: editorial marker")
    nodes = checker.environments(clean, label)
    checker.require(not OLD_MARKUP.search(clean), f"{label}: no pre-unification markup")
    checker.require([v for v, _, _ in arguments(clean, "unit")] == [number], f"{label}: one unit heading with its number")
    prefix = "m2:ex:" if cls == "MMS2" else "ex:"
    checker.require(bool(re.search(r"\\unit\{" + number + r"\}\s*\\label\{" + prefix + number + r"\}", clean)),
                    f"{label}: stable unit label directly follows the heading")
    checker.require(title != "", f"{label}: declared in structure with a title")
    checker.require(not arguments(clean, "chapter") and not arguments(clean, "section"),
                    f"{label}: unit heading comes from \\unit, not manual chapter/section")
    checker.require(clean.rstrip().endswith(r"\answertable"), f"{label}: ends with the answer table")
    checker.require(not re.search(r"\\(?:newpage|clearpage|pagebreak|vspace|smallskip|medskip|bigskip|input|include)\b", clean),
                    f"{label}: no local paging/spacing or hidden input")
    # The prose and math style rules were only ever applied to MMS1 (the MMS2 sources keep their own wording).
    bold_count = checker.prose_style(label, clean) if cls == "MMS1" else 0
    if cls == "MMS1":
        checker.math_style(label, text)
    checker.require(not re.search(r"自编|原创", clean), f"{label}: no printed original-problem label")
    top = split_blocks(clean, nodes, 0, len(clean))
    examples = [n for name, n in top if name == "example"]
    exercises = [n for name, n in top if name == "exercise"]
    checker.require(all(n.parent is None for n in nodes if n.name in {"example", "exercise"}),
                    f"{label}: examples and exercises are top-level blocks")
    if cls == "MMS1":
        checker.require(len(examples) in (2, 3), f"{label}: two or three worked examples (found {len(examples)})")
    else:
        checker.require(not examples, f"{label}: homework unit has no worked examples")
    checker.require(len(exercises) >= 2, f"{label}: at least two exercises (found {len(exercises)})")
    # Walk the top-level blocks: each example / exercise owns the blocks until the next one.
    sequence = [(name, n) for name, n in top if name in {"example", "exercise"} or name in BLOCK_ORDER]
    groups, current = [], None
    for name, n in sequence:
        if name in {"example", "exercise"}:
            current = (name, n, [])
            groups.append(current)
        elif current is not None:
            current[2].append(name)
        else:
            checker.errors.append(f"{label}: block {name} before any example or exercise")
    difficulty_marks = [(int(v), pos) for v, pos, _ in arguments(clean, "difficulty")]
    checker.require(len(difficulty_marks) == len(exercises), f"{label}: one difficulty mark per exercise")
    checker.require(all(v in (1, 2, 3) for v, _ in difficulty_marks), f"{label}: difficulty is 1, 2 or 3")
    part_counts, mark_index = [], 0
    for index, (name, node, names) in enumerate(groups, 1):
        where = f"{label} {name} {index}"
        if name == "example":
            checker.require(names[:1] == ["analysis"] and sum(x in {"solution", "proof"} for x in names) == 1 and
                            set(names) <= {"analysis", "solution", "proof", "remark"},
                            f"{where}: example has analysis and one solution/proof")
            continue
        check_blocks(checker, where, names, allow_hint=(cls == "MMS1"))
        diff = [(v, pos) for v, pos in difficulty_marks if pos < node.start]
        gap = clean[diff[-1][1]:node.start] if diff else "x"
        checker.require(bool(diff) and bool(re.fullmatch(r"\\difficulty\{[123]\}\s*", gap)),
                        f"{where}: \\difficulty immediately precedes the exercise")
        stem = clean[node.body_start:node.body_end]
        parts = contained(nodes, node, "parts", direct=True)
        items = split_items(clean, nodes, parts[0]) if parts else []
        part_counts.append(len(items) or 1)
        spaces = arguments(stem, "answerspace")
        short = bool(re.search(r"\\blank\b|\\choice\b|\\begin\{choices\}", stem)) or bool(re.search(r"\\blank\b", stem))
        checker.require(all(re.fullmatch(r"[1-9]\d*", v.strip()) for v, _, _ in spaces), f"{where}: positive writing space")
        if not short:
            checker.require(bool(spaces) or bool(re.search(r"\\answerspace", stem)),
                            f"{where}: a task without short answer has writing space")
        if parts:
            loose = [m for m in ITEM.finditer(clean, node.body_start, node.body_end) if owner_at(nodes, m.start()) is node]
            checker.require(not loose, f"{where}: parts are inside one parts list")
        checker.require(not QUOTES.search(stem), f"{where}: no quotation marks in the stem")
        for sol_name in ("solution", "proof"):
            for blk in [x for x in nodes if x.name == sol_name and x.parent is None and node.end <= x.start]:
                body = blk.body(clean)
                if blk.start != min((y.start for y in nodes if y.name in {"solution", "proof"} and y.parent is None
                                     and y.start > node.end), default=-1):
                    continue
                checker.require(bool(MATH.search(body)), f"{where}: the answer contains mathematics")
                checker.require(not re.search(r"TODO|TBD|待补|证明略|答案略|解略|留给读者|自行证明", body, re.I),
                                f"{where}: no answer placeholders")
                if parts and len(items) > 1:
                    plist = [x for x in nodes if x.name == "parts" and blk.body_start <= x.start < x.end <= blk.body_end]
                    n_items = max((len(split_items(clean, nodes, x)) for x in plist), default=0)
                    checker.require(n_items == len(items) or n_items == 0 or bool(re.search(r"（[1-9]）", body)),
                                    f"{where}: every part has its answer")
    checker.require(len(exercises) == len(part_counts), f"{label}: parts counted for every exercise")
    # Provenance comments.
    ids = []
    for match in re.finditer(r"(?m)^\s*%\s*题源ID：([^\n]+)", text):
        fields = dict(re.findall(r"([^；：]+)：([^；]+)", "题源ID：" + match.group(1)))
        fields = {key.strip(): value.strip() for key, value in fields.items()}
        identity = fields.get("题源ID", "")
        ids.append(identity)
        checker.require(all(fields.get(key) for key in ["题源ID", "类别", "精确路径", "题号", "范围"]),
                        f"{label}: complete adjacent provenance metadata")
        # Only \needlines and the theory statements of the task may stand between the comment and its
        # \difficulty (an exercise) or \begin{example}.
        tail = clean[match.end():]
        target = re.search(r"\\difficulty\{[123]\}|\\begin\{example\}", tail)
        between = tail[:target.start()] if target else "x"
        for node in nodes:
            if node.name in THEORY_TYPES and match.end() <= node.start < node.end <= match.end() + len(between):
                between = between[:node.start - match.end()] + " " * (node.end - node.start) + between[node.end - match.end():]
        between = re.sub(r"\\needlines\{\d+\}", "", between)
        checker.require(target is not None and not between.strip(),
                        f"{identity}: provenance immediately precedes its exercise/example")
        stem_id = f"EVII-M2-{number}-" if cls == "MMS2" else f"EVII-{number}-"
        checker.require(identity.startswith(stem_id), f"{identity}: source identity belongs to Exercise {number}")
        if cls == "MMS1":
            row = register.get(identity)
            checker.require(row is not None, f"{identity}: source-register entry exists")
            if row:
                for key in ["类别", "精确路径", "题号"]:
                    checker.require(row.get(key) == fields.get(key), f"{identity}: source comment/register agree on {key}")
    checker.require(len(ids) == len(exercises) + len(examples), f"{label}: one provenance unit per exercise/example")
    return {"exercise": number, "title": title, "tasks": len(exercises), "examples": len(examples),
            "question_parts_per_task": part_counts, "keyword_emphasis_count": bold_count}, ids


def structure_contract(checker, completed, cls="MMS1"):
    raw = checker.read(f"book/structure-{cls}.tex")
    clean = uncomment(raw)
    chapter_records = command_records(clean, "declarechapter", 4)
    unit_records = command_records(clean, "declareunit", 3)
    chapters = [(values[0], values[1]) for values, _, _ in chapter_records]
    catalogue = [values for values, _, _ in unit_records]
    if cls == "MMS1":
        expected = [("0", FOUNDATION_TITLE)] + [(i, t) for i, t, _, _ in BOOK_CHAPTERS]
        checker.require(chapters == expected, "structure: chapters have the accepted IDs, titles and order")
        owners = {f"{n:02}": i for i, _, s, e in BOOK_CHAPTERS for n in range(s, e + 1)}
        for number, chapter, _ in catalogue:
            checker.require(owners.get(number) == chapter, f"structure: Exercise {number} belongs to its accepted chapter")
    checker.require([r[0] for r in catalogue] == [f"{n:02}" for n in range(1, LAST_EXERCISE + 1)],
                    "structure: every Exercise is declared once, in order")
    remaining = erase(clean, [(s, e) for _, s, e in chapter_records + unit_records])
    remaining = re.sub(r"\\(?:input|registerproofs|ifclass)\b\s*(?:\{[^{}]*\})*", "", remaining)
    for number, title, _ in completed:
        got = {n: t for n, _, t in catalogue}.get(number)
        checker.require(got is not None and (got == title or not title), f"Exercise {number}: source agrees with the catalogue")
    return {"source": f"book/structure-{cls}.tex", "sha256": hashlib.sha256(raw.encode("utf-8")).hexdigest(),
            "chapters": chapters, "units": [{"exercise": n, "chapter": c, "title": t} for n, c, t in catalogue]}


def theory_roles(checker):
    source = "book/theory-roles.tex"
    raw = checker.read(source)
    role_inputs = [value for value, _, _ in arguments(uncomment(raw), "input")]
    checker.require(role_inputs == [f"Exercises/Exercise{n:02}/roles.tex" for n in range(1, LAST_EXERCISE + 1)],
                    "theory roles: every Exercise roles file is input once, in order")
    raw = re.sub(r"\\input\{[^}]*\}", "", raw) + "".join(checker.read(value) for value in role_inputs)
    clean = uncomment(raw)
    records = command_records(clean, "theoryrole", 4)
    checker.require(bool(records), "theory roles: explicit K/T registry exists")
    checker.require(not erase(clean, [(s, e) for _, s, e in records]).strip(),
                    "theory roles: registry contains role declarations only")
    roles = {}
    for (label, kind, exercise, task), _, _ in records:
        checker.require(label not in roles, f"theory roles: unique role for {label}")
        checker.require(kind in {"K", "T"}, f"theory roles: K or T for {label}")
        checker.require(bool(re.fullmatch(r"(?:thm|cor):[A-Za-z0-9:._-]+", label)), f"theory roles: theorem/corollary label for {label}")
        checker.require(bool(re.fullmatch(r"\d{2}", exercise)) and 0 <= int(exercise) <= LAST_EXERCISE,
                        f"theory roles: valid Exercise owner for {label}")
        checker.require((kind == "K" and task == "0") or (kind == "T" and exercise != "00" and task.isdigit() and int(task) >= 1),
                        f"theory roles: K task0 or T owned by an actual task for {label}")
        roles.setdefault(label, {"theory_role": kind, "answer_exercise": exercise,
                                 "answer_task": int(task) if task.isdigit() else -1})
    return roles


def theory_contract(checker, units):
    """Theory statements in print order, the K/T roles and the registered book-end proofs."""
    files = [FOUNDATION_SOURCE]
    visited, declarations, labels, proofs, refs = [], [], {}, [], []
    roles = theory_roles(checker)
    task_counts = {}
    registered = [v for v, _, _ in arguments(uncomment(checker.read("book/structure-MMS1.tex")), "registerproofs")]

    def walk(relative, role, exercise):
        if relative in visited:
            checker.require(False, f"{relative}: source is included once")
            return
        visited.append(relative)
        raw = checker.read(relative)
        clean = uncomment(raw)
        nodes = checker.environments(clean, relative)
        if role == "content":
            exs = [n for n in nodes if n.name == "exercise" and n.parent is None]
            task_counts[exercise] = len(exs)
        else:
            checker.require("% !FRR editorial-standard: 2026-07" in raw, f"{relative}: editorial marker")
            checker.prose_style(relative, clean)
            checker.math_style(relative, clean)
            checker.require(not re.search(r"\\begin\{(?:exercise|solution|example|parts|hint|analysis)\}", clean) or
                            role == "foundations" and False,
                            f"{relative}: reference theory is not an extra student task")
            checker.require(not OLD_MARKUP.search(clean), f"{relative}: no pre-unification markup")
        for value, pos, _ in arguments(clean, "label"):
            checker.require(bool(re.fullmatch(r"[A-Za-z][A-Za-z0-9:._-]*", value)), f"{relative}: stable label {value!r}")
            checker.require(value not in labels, f"{relative}: globally unique label {value}")
            labels.setdefault(value, {"source": relative, "line": clean[:pos].count("\n") + 1})
        for node in nodes:
            where = f"{relative}:{clean[:node.start].count(chr(10)) + 1}"
            if node.name == "theoremproof":
                checker.require(role == "author_proofs" and node.parent is None, f"{where}: author proof is at book end, outside the statement")
                cursor = node.body_start
                while cursor < node.body_end and clean[cursor].isspace():
                    cursor += 1
                target, tail = braced(clean, cursor)
                body = clean[tail:node.body_end]
                checker.require(bool(body.strip()) and bool(MATH.search(body)), f"{where}: substantive mathematical proof")
                checker.require(not re.search(r"TODO|TBD|待补|证明略|答案略|解略|留给读者|自行证明", body, re.I), f"{where}: complete proof has no placeholders")
                proofs.append({"target": target.strip(), "source": relative, "line": clean[:node.start].count("\n") + 1})
                continue
            if node.name not in THEORY_TYPES:
                continue
            checker.require(role != "author_proofs", f"{where}: proof appendix does not redeclare theory")
            checker.require(not any(a.name in {*THEORY_TYPES, "theoremproof", "solution", "proof"} and a.body_start <= node.start < node.end <= a.body_end
                                    for a in nodes), f"{where}: statement is not nested or deferred inside solutions")
            local = [v for v, pos, _ in arguments(clean, "label") if node.body_start <= pos < node.body_end and owner_at(nodes, pos) is node]
            checker.require(len(local) == 1, f"{where}: one label per declaration")
            identity = local[0] if local else ""
            checker.require(bool(re.fullmatch(re.escape(THEORY_TYPES[node.name]) + r"[A-Za-z0-9][A-Za-z0-9:._-]*", identity)),
                            f"{where}: correct theory namespace")
            title, payload_start = optional_argument(clean, node.body_start)
            payload = erase(clean[payload_start:node.body_end], [(a, b) for _, a, b in arguments(clean[payload_start:node.body_end], "label")])
            checker.require(bool(MATH.search(payload)) or bool(re.search(r"[\u3400-\u9fff]", payload)), f"{where}: nonempty statement")
            declaration = {"environment": node.name, "label": identity, "title": title, "source": relative,
                           "role": role, "exercise": exercise, "line": clean[:node.start].count("\n") + 1}
            if node.name in {"theorem", "corollary"}:
                checker.require(identity in roles, f"{where}: explicit K/T role")
                declaration.update(roles.get(identity, {}))
                checker.require(declaration.get("answer_exercise") == (exercise or "00"),
                                f"{where}: role registry agrees with declaration Exercise")
                if declaration.get("theory_role") == "T":
                    # A T statement is part of the stem of its registered task.
                    # (the statement stands directly before the task that uses it, or in its stem)
                    exs = [n for n in nodes if n.name == "exercise" and n.parent is None]
                    inside = [n for n in exs if n.body_start <= node.start < n.body_end]
                    task = exs.index(inside[0]) + 1 if inside else sum(1 for n in exs if n.start < node.start) + 1
                    checker.require(task == declaration.get("answer_task"),
                                    f"{where}: T statement belongs to its registered task")
            declarations.append(declaration)
        refs.extend({"target": t, "source": relative, "line": clean[:p].count("\n") + 1} for t, p in references(clean))
        if relative == FOUNDATION_SOURCE:
            for value, _, _ in arguments(clean, "input"):
                walk(value if value.endswith(".tex") else value + ".tex", "foundations", None)

    walk(FOUNDATION_SOURCE, "foundations", None)
    for number, _, relative in units:
        walk(relative, "content", number)
        extra = f"Exercises/Exercise{number}/example-figures.tex"
    for relative in registered:
        walk(relative if relative.endswith(".tex") else relative + ".tex", "author_proofs", None)
    chapter_text = uncomment(checker.read(FOUNDATION_SOURCE))
    sections = arguments(chapter_text, "section")
    checker.require(len(sections) == len(FOUNDATION_SECTIONS), f"{FOUNDATION_SOURCE}: seven foundations fields in book order")
    checker.require(len(re.findall(r"\\beginchapter\{0\}", chapter_text)) == 1 and not arguments(chapter_text, "chapter"),
                    f"{FOUNDATION_SOURCE}: one chapter 0 opened with \\beginchapter")
    for label in FOUNDATION_SECTIONS:
        checker.require(chapter_text.count("\\label{" + label + "}") == 1, f"{FOUNDATION_SOURCE}: {label} occurs once")
    counts = dict.fromkeys(THEORY_TYPES, 0)
    for item in declarations:
        counts[item["environment"]] += 1
        item["number"] = counts[item["environment"]]
    by_label = {i["label"]: i for i in declarations}
    proof_counts = {}
    for proof in proofs:
        target = by_label.get(proof["target"])
        checker.require(target is not None and target["environment"] in {"theorem", "corollary"},
                        f"{proof['source']}: proof targets an existing theorem/corollary")
        proof_counts[proof["target"]] = proof_counts.get(proof["target"], 0) + 1
    for item in declarations:
        if item["environment"] in {"theorem", "corollary"}:
            count = proof_counts.get(item["label"], 0)
            if item.get("theory_role") == "K":
                checker.require(count == 1, f"{item['source']}: K {item['label']} has exactly one complete book-end proof")
            elif item.get("theory_role") == "T":
                checker.require(count == 0, f"{item['source']}: T {item['label']} has no book-end proof")
                checker.require(1 <= item["answer_task"] <= task_counts.get(item["answer_exercise"], 0),
                                f"{item['source']}: T has an actual task")
    formal = {i["label"] for i in declarations if i["environment"] in {"theorem", "corollary"}}
    checker.require(set(roles) == formal, "theory roles: registry has no missing or stale theory")
    figure_labels = set()
    for path in sorted(checker.root.glob("Chapters/**/*.tex")) + sorted(checker.root.glob("Exercises*/**/figures*.tex")) + \
            sorted(checker.root.glob("Exercises*/**/example-figures*.tex")):
        figure_labels |= set(re.findall(r"\\(?:rowfigure|centerfigure)\[([^\]]+)\]", uncomment(path.read_text(encoding="utf-8"))))
    for ref in refs:
        checker.require(ref["target"] in labels or ref["target"] in figure_labels,
                        f"{ref['source']}:{ref['line']}: reference resolves: {ref['target']}")
    return {"counts": counts, "declarations": declarations, "proofs": proofs, "references": len(refs),
            "source_files": visited}


def figure_contract(checker):
    """Registered figure macros: one drawing command each, the registered column count, a source
    certificate bound to the final file, and exactly one call at the registered place."""
    registry = json.loads(checker.read("book/definition-figures.json"))
    assets, texts = [], {}
    for item in registry["assets"]:
        relative = item["source"]
        raw = checker.read(relative)
        certificate = json.loads(checker.read(item["geometry_certificate"]))
        digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        checker.require(certificate.get("source_sha256") == digest, f"{relative}: geometry certificate matches final drawing source")
        checker.require(not OLD_MARKUP.search(uncomment(raw)), f"{relative}: no pre-unification markup")
        checker.require(not re.search(r"\\begin\{(?:definition|axiom|theorem|exercise|solution)\}", raw),
                        f"{relative}: illustrations add no hidden theories or student tasks")
        checker.math_style(relative, raw)
        texts[relative] = uncomment(raw)
        assets.append({**item, "sha256": digest})
    count = 0
    for item in registry["groups"] + registry.get("unit_groups", []):
        macro, relative = item["macro"], item["source"]
        if item["asset"] not in texts:
            texts[item["asset"]] = uncomment(checker.read(item["asset"]))
        raw, drawing = uncomment(checker.read(relative)), texts[item["asset"]]
        checker.require(len(re.findall(r"\\" + macro + r"(?![A-Za-z])", raw)) == 1, f"{macro}: one call at its registered place")
        marker = "\\NewDocumentCommand{\\" + macro + "}"
        checker.require(drawing.count(marker) == 1, f"{macro}: one native drawing command")
        if marker not in drawing:
            continue
        block = drawing.split(marker, 1)[1].split(r"\NewDocumentCommand", 1)[0]
        columns = item["columns"]
        panels = len(re.findall(r"\\(?:rowfigure|centerfigure)\b", block))
        if item.get("placement") == "task":
            checker.require(columns == 1 and panels == 1 and block.count(r"\begin{tikzpicture}") == 1, f"{macro}: one native TikZ panel")
        else:
            rows = re.findall(r"\\begin\{figurerow\}\{(\d+)\}", block)
            checker.require(rows in ([str(columns)], []) and panels == columns and block.count(r"\begin{tikzpicture}") == columns,
                            f"{macro}: one native TikZ row has its registered column count")
        count += panels
    return {"groups": len(registry["groups"]) + len(registry.get("unit_groups", [])), "assets": assets, "panel_count": count}


def check_class(checker, cls, register):
    source = f"book/units-{cls}.tex"
    units, _ = registry_units(checker, source, cls)
    checker.require(bool(units), f"{cls}: completed units are registered")
    numbers = [u[0] for u in units]
    checker.require(numbers == [f"{n:02}" for n in range(1, LAST_EXERCISE + 1)], f"{cls}: registry contains 01-20 in order")
    summaries, identities = [], []
    for number, title, relative in units:
        try:
            summary, ids = check_unit(checker, number, title, relative, register, cls)
            summaries.append(summary)
            identities.extend(ids)
        except (ValueError, OSError) as exc:
            checker.errors.append(f"{relative}: source parsing failed ({exc})")
    return units, summaries, identities


def check_book(root=ROOT):
    checker = Checker(Path(root).resolve())
    r = checker.root
    # Entries and book files; nothing loads the old styles; no project-local style files.
    for cls in ("MMS1", "MMS2"):
        for edition in ("Teacher", "Student"):
            entry = checker.read(f"{cls}-{edition}.tex")
            checker.require(("[" + edition.lower() + "]{mms}") in entry and "book/main" in entry,
                            f"{cls}-{edition}.tex: unified mms entry")
    for relative in ("book/config.tex", "book/main.tex", "book/structure.tex", "book/cover-emblem.tex"):
        checker.require((r / relative).is_file(), f"{relative}: exists")
    checker.require(not [p for p in r.rglob("*.sty") if p.relative_to(r).parts[0] not in {"styles", "output", "_backup"}],
                    "no project-local .sty files")
    entries_text = "".join(checker.read(f) for f in ("MMS1-Teacher.tex", "MMS1-Student.tex", "MMS2-Teacher.tex", "MMS2-Student.tex")) + \
        checker.read("book/config.tex") + checker.read("book/main.tex") + checker.read("book/structure.tex") + checker.read(".latexmkrc")
    checker.require(not re.search(r"styles/(?:exercise-workbook|proof-learning|exercise-cover|frr)", uncomment(entries_text)),
                    "nothing loads the retired FRR/EV styles")
    register = register_rows(checker.read("SOURCE_REGISTER.md"), checker)
    units1, summaries, identities = check_class(checker, "MMS1", register)
    units2, summaries2, ids2 = check_class(checker, "MMS2", {})
    theory, structure, figures = {}, {}, {}
    try:
        structure = structure_contract(checker, units1, "MMS1")
        structure2 = structure_contract(checker, units2, "MMS2")
        theory = theory_contract(checker, units1)
        figures = figure_contract(checker)
    except (ValueError, OSError, UnicodeError) as exc:
        checker.errors.append(f"Formal theory contract failed: {exc}")
    checker.require(len(identities) == len(set(identities)), "source IDs are unique across the MMS1 book")
    checker.require(set(identities) == set(register), "active source register has no missing or stale task records")
    external = [(row.get("精确路径"), row.get("题号")) for row in register.values() if row.get("类别") != "原创"]
    checker.require(len(external) == len(set(external)), "external source slots are not reused within the book")
    for relative in ("book/config.tex", "book/structure.tex", "book/structure-MMS1.tex", "book/structure-MMS2.tex",
                     "book/units-MMS1.tex", "book/units-MMS2.tex", "book/main.tex", "book/figures.tex"):
        checker.require(not OLD_MARKUP.search(uncomment(checker.read(relative))), f"{relative}: no pre-unification markup")
    try:
        scope = json.loads(checker.read("book/foundations-scope.json"))
        allowed = scope["definitions"]
        allowed_labels = [item["label"] for item in allowed]
        actual_labels = [item["label"] for item in theory.get("declarations", []) if item["environment"] == "definition"]
        checker.require(len(allowed_labels) == len(set(allowed_labels)), "foundations scope: unique retained definition labels")
        checker.require(actual_labels == allowed_labels, "foundations scope: actual definitions exactly match the book-specific ledger")
        checker.require({"def:analytic:ellipse", "def:analytic:hyperbola", "def:analytic:parabola"}.issubset(actual_labels),
                        "foundations scope: retain all three user-required high-school conic definitions")
        checker.require([item["label"] for item in scope["foundation_sections"]] == FOUNDATION_SECTIONS,
                        "foundations scope: section metadata agrees with the seven fields")
        for item in allowed:
            checker.require(bool(item.get("reason", "").strip()) and bool(item.get("used_by")),
                            f"foundations scope: {item['label']} has a concrete Exercise need")
        checker.require(not set(allowed_labels).intersection(scope["excluded_definition_labels"]),
                        "foundations scope: excluded definitions are absent")
    except (ValueError, OSError, KeyError, TypeError) as exc:
        checker.errors.append(f"Book-specific foundations scope failed: {exc}")
    return {"status": "PASS" if not checker.errors else "FAIL",
            "scope": "Static source contract only; no mathematical, theory-dependency or PDF acceptance",
            "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "checks_passed": len(checker.checks), "units": summaries, "units_mms2": summaries2,
            "errors": checker.errors, "structure_contract": structure,
            "theory_contract": theory, "figure_contract": figures, "manual_checks_required": MANUAL_CHECKS}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="Project root; defaults to this script's project")
    parser.add_argument("--report", type=Path, help="JSON destination; defaults to output/qa/Book/source-check.json")
    args = parser.parse_args(argv)
    report = check_book(args.root)
    destination = args.report or args.root / "output/qa/Book/source-check.json"
    destination = destination.expanduser().resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("status", "checks_passed", "errors")}, ensure_ascii=False, indent=2))
    return int(bool(report["errors"]))


if __name__ == "__main__":
    sys.exit(main())
