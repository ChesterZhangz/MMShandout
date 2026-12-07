#!/usr/bin/env python3
r"""Make every content file compile by itself, so that on Overleaf a lesson or
a unit is opened and recompiled alone:

- the content of a lesson (<semester>/Lessons/LessonNN/mms1-content.tex)
  begins \documentclass[mms1-teacher]{mmslesson} \begin{document} (after its
  leading comments) and ends \end{document}; the class reads the preamble of
  the entry it names (mmslesson.cls), and the entries read the content with
  \inputcontent (mms.sty), which passes over these lines;
- the content of a unit of an exercise book (ExerciseVI, ExerciseVII,
  ExerciseVIII) begins \documentclass[teacher]{mmsunit} \begin{document} and
  ends \end{document} (mmsunit.cls; the book passes over these lines), and a
  teacher.tex and a student.tex in its folder compile it in either edition
  (build.sh unit uses them). The numbers of labels outside the unit come from
  book/labels-*.tex, which build.sh writes after each build of the book.

An edition set to student in a \documentclass line is kept.

    python3 Template/tools/standalone.py          (from the MMSHandout folder)

Run it again after a lesson or a unit is added.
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
CHAPTER = re.compile(r'^\s*\\input(?:content)?\{([^}]*/content)\}', re.M)
CLASS_LINE = re.compile(r'\\documentclass\[([^\]]*)\]\{(mmsunit|mmslesson)\}')
LESSON_INPUT = re.compile(r'^\\input\{(Lessons/[^}]*-content(?:\.tex)?)\}', re.M)
BEGIN = r'\begin{document}'
END = r'\end{document}'


def preamble(entry: pathlib.Path) -> str:
    r"""The lines of a book entry from \documentclass to \begin{document}."""
    text = entry.read_text(encoding='utf-8')
    start = text.index('\\documentclass')
    end = text.index(BEGIN)
    return text[start:end].rstrip('\n')


def wrap(path: pathlib.Path, cls: str, options, note: str) -> bool:
    r"""Give a content file its \documentclass[...]{cls} line and
    \begin{document} after its leading comments, and \end{document} at its
    end. options(student) gives the options; student is True if the file
    already asks for the student edition. True if the file changed."""
    text = path.read_text(encoding='utf-8')
    lines = text.split('\n')
    student = False
    for i, line in enumerate(lines):
        m = CLASS_LINE.match(line)
        if m:
            student = any(o == 'student' or o.endswith('-student') for o in m.group(1).split(','))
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
    lines[k:k] = [f'\\documentclass[{options(student)}]{{{cls}}}{note}', BEGIN]
    lines.append(END)
    new = '\n'.join(lines) + '\n'
    if new == text:
        return False
    path.write_text(new, encoding='utf-8')
    return True


def lessons() -> tuple:
    r"""Wrap the content files of the lessons, and let their entries read them
    with \inputcontent. Returns (content files changed, entries changed)."""
    wrapped = entries = 0
    for content in sorted(ROOT.glob('*/Lessons/Lesson*/mms*-content.tex')):
        prefix = content.name[:-len('-content.tex')]
        if not (content.parent / f'{prefix}-teacher.tex').exists():
            print(f'{content}: no {prefix}-teacher.tex beside it', file=sys.stderr)
            continue
        wrapped += wrap(content, 'mmslesson',
                        lambda student: f'{prefix}-{"student" if student else "teacher"}',
                        '% 单独编译本课；改 teacher 为 student 即学生版')
        for edition in ('teacher', 'student'):
            entry = content.parent / f'{prefix}-{edition}.tex'
            if not entry.exists():
                continue
            text = entry.read_text(encoding='utf-8')
            new = LESSON_INPUT.sub(r'\\inputcontent{\1}', text)
            if new != text:
                entry.write_text(new, encoding='utf-8')
                entries += 1
    return wrapped, entries


def units() -> tuple:
    """Wrap the content files of the units and write their teacher.tex and
    student.tex. Returns (content files changed, entries written), or None."""
    written = wrapped = 0
    seen = {}
    for project, books in BOOKS.items():
        base = ROOT / project
        for cls, units_file, entries in books:
            units_text = (base / units_file).read_text(encoding='utf-8')
            body = [(m.group(2), f'\\includeunit{{{m.group(1)}}}{{{m.group(2)}}}')
                    for m in UNIT.finditer(units_text)]
            body += [(m.group(1), f'\\inputcontent{{{m.group(1)}}}') for m in CHAPTER.finditer(units_text)]
            for path, _ in body:
                wrapped += wrap(base / f'{path}.tex', 'mmsunit',
                                lambda student, cls=cls: ','.join(
                                    ['student' if student else 'teacher'] + ([cls] if cls else [])),
                                '% 单独编译本单元；改 teacher 为 student 即学生版')
            for edition, entry in entries.items():
                head = preamble(base / entry)
                labels = f'book/labels-{cls}-{edition}' if cls else f'book/labels-{edition}'
                for path, command in body:
                    folder = base / pathlib.Path(path).parent
                    target = folder / f'{edition}.tex'
                    if target in seen and seen[target] != cls:
                        print(f'{target} belongs to two books', file=sys.stderr)
                        return None
                    seen[target] = cls
                    name = folder.name
                    book = f'{project} {cls}' if cls else project
                    target.write_text(
                        '% !TeX program = xelatex\n'
                        f'% {name} by itself ({book}, {EDITION[edition]}). Written by\n'
                        '% Template/tools/standalone.py; on Overleaf, Recompile in content.tex\n'
                        '% shows the unit as well.\n'
                        f'{head}\n'
                        f'\\booklabels{{{labels}}}\n'
                        f'{BEGIN}\n'
                        f'{command}\n'
                        f'{END}\n',
                        encoding='utf-8')
                    written += 1
    return wrapped, written


def main() -> int:
    lesson_files, lesson_entries = lessons()
    print(f'lessons: {lesson_files} content files wrapped, {lesson_entries} entries switched to \\inputcontent')
    result = units()
    if result is None:
        return 1
    print(f'units: {result[0]} content files wrapped, {result[1]} entries written')
    return 0


if __name__ == '__main__':
    sys.exit(main())
