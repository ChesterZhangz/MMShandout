#!/usr/bin/env python3
"""Write a teacher.tex and a student.tex into the folder of every unit of the
exercise books (ExerciseVI, ExerciseVII, ExerciseVIII): each compiles that one
unit by itself, with the preamble of its book, so that on Overleaf a unit is
opened and recompiled alone. The numbers of labels outside the unit come from
book/labels-*.tex, which build.sh writes after each build of the whole book.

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
CHAPTER = re.compile(r'^\s*\\input\{([^}]*/content)\}', re.M)


def preamble(entry: pathlib.Path) -> str:
    """The lines of a book entry from \\documentclass to \\begin{document}."""
    text = entry.read_text(encoding='utf-8')
    start = text.index('\\documentclass')
    end = text.index('\\begin{document}')
    return text[start:end].rstrip('\n')


def main() -> int:
    written = 0
    seen = {}
    for project, books in BOOKS.items():
        base = ROOT / project
        for cls, units_file, entries in books:
            units_text = (base / units_file).read_text(encoding='utf-8')
            body = [(m.group(2), f'\\includeunit{{{m.group(1)}}}{{{m.group(2)}}}')
                    for m in UNIT.finditer(units_text)]
            body += [(m.group(1), f'\\input{{{m.group(1)}}}') for m in CHAPTER.finditer(units_text)]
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
                        f'% {name} by itself ({book}, {EDITION[edition]}): open this file on\n'
                        '% Overleaf and press Recompile. Written by Template/tools/unit_entries.py.\n'
                        f'{head}\n'
                        f'\\booklabels{{{labels}}}\n'
                        '\\begin{document}\n'
                        f'{command}\n'
                        '\\end{document}\n',
                        encoding='utf-8')
                    written += 1
    print(f'{written} entries written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
