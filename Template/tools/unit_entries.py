#!/usr/bin/env python3
r"""Make every unit of the exercise books (ExerciseVI, ExerciseVII,
ExerciseVIII) compile by itself, so that on Overleaf a unit is opened and
recompiled alone:

- its content.tex begins \documentclass[teacher]{mmsunit} \begin{document}
  (after its leading comments) and ends \end{document}; the book passes over
  these lines (mmsunit.cls, \inputunit in mms-book.sty), and an edition set
  to student there is kept;
- a teacher.tex and a student.tex in its folder compile it in either edition
  (build.sh unit uses them).

The numbers of labels outside the unit come from book/labels-*.tex, which
build.sh writes after each build of the whole book.

    python3 Template/tools/unit_entries.py          (from the MMSHandout folder)

Run it again after a unit is added to a book.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# project: [(class or None, units file, {edition: book entry})]
BOOKS = {
    'ExerciseVI': [(None, 'book/main.tex', {'teacher': 'Teacher.tex', 'student': 'Student.tex'})],
    'ExerciseVII': [
        ('MMS1', 'book/units-MMS1.tex', {'teacher': 'MMS1-Teacher.tex', 'student': 'MMS1-Student.tex'}),
        ('MMS2', 'book/units-MMS2.tex', {'teacher': 'MMS2-Teacher.tex', 'student': 'MMS2-Student.tex'}),
    ],
    'ExerciseVIII': [(None, 'book/main.tex', {'teacher': 'Teacher.tex', 'student': 'Student.tex'})],
}
EDITION = {'teacher': '教师版', 'student': '学生版'}

UNIT = re.compile(r'^\s*\\includeunit\{([^}]*)\}\{([^}]*)\}', re.M)
CHAPTER = re.compile(r'^\s*\\input(?:unit)?\{([^}]*/content)\}', re.M)
CLASS_LINE = re.compile(r'\\documentclass\[([^\]]*)\]\{mmsunit\}')
NOTE = '% 单独编译本单元；改 teacher 为 student 即学生版'
BEGIN = r'\begin{document}'
END = r'\end{document}'


def preamble(entry: pathlib.Path) -> str:
    r"""The lines of a book entry from \documentclass to \begin{document}."""
    text = entry.read_text(encoding='utf-8')
    start = text.index('\\documentclass')
    end = text.index(BEGIN)
    return text[start:end].rstrip('\n')


def wrap(path: pathlib.Path, cls) -> bool:
    r"""Give a unit file its \documentclass line and \begin{document} after its
    leading comments, and \end{document} at its end; True if it changed."""
    text = path.read_text(encoding='utf-8')
    lines = text.split('\n')
    edition = 'teacher'
    for i, line in enumerate(lines):
        m = CLASS_LINE.match(line)
        if m:
            if 'student' in m.group(1).split(','):
                edition = 'student'
            del lines[i]
            if i < len(lines) and lines[i].strip() == BEGIN:
                del lines[i]
            break
    while lines and not lines[-1].strip():
        lines.pop()
    if lines and lines[-1].strip() == END:
        lines.pop()
    while lines and not lines[-1].strip():
        lines.pop()
    k = 0
    while k < len(lines) and lines[k].startswith('%'):
        k += 1
    options = f'{edition},{cls}' if cls else edition
    lines[k:k] = [f'\\documentclass[{options}]{{mmsunit}}{NOTE}', BEGIN]
    lines.append(END)
    new = '\n'.join(lines) + '\n'
    if new == text:
        return False
    path.write_text(new, encoding='utf-8')
    return True


def main() -> int:
    written = wrapped = 0
    seen = {}
    for project, books in BOOKS.items():
        base = ROOT / project
        for cls, units_file, entries in books:
            units_text = (base / units_file).read_text(encoding='utf-8')
            body = [(m.group(2), f'\\includeunit{{{m.group(1)}}}{{{m.group(2)}}}')
                    for m in UNIT.finditer(units_text)]
            body += [(m.group(1), f'\\inputunit{{{m.group(1)}}}') for m in CHAPTER.finditer(units_text)]
            for path, _ in body:
                wrapped += wrap(base / f'{path}.tex', cls)
            for edition, entry in entries.items():
                head = preamble(base / entry)
                labels = f'book/labels-{cls}-{edition}' if cls else f'book/labels-{edition}'
                for path, command in body:
                    folder = base / pathlib.Path(path).parent
                    target = folder / f'{edition}.tex'
                    if target in seen and seen[target] != cls:
                        print(f'{target} belongs to two books', file=sys.stderr)
                        return 1
                    seen[target] = cls
                    name = folder.name
                    book = f'{project} {cls}' if cls else project
                    target.write_text(
                        '% !TeX program = xelatex\n'
                        f'% {name} by itself ({book}, {EDITION[edition]}). Written by\n'
                        '% Template/tools/unit_entries.py; on Overleaf, Recompile in content.tex\n'
                        '% shows the unit as well.\n'
                        f'{head}\n'
                        f'\\booklabels{{{labels}}}\n'
                        f'{BEGIN}\n'
                        f'{command}\n'
                        f'{END}\n',
                        encoding='utf-8')
                    written += 1
    print(f'{written} entries written, {wrapped} unit files given their own \\documentclass')
    return 0


if __name__ == '__main__':
    sys.exit(main())
