#!/usr/bin/env python3
"""Write one zip per project for Overleaf, from the last commit (HEAD):

    output/overleaf/<project>.zip     e.g. 2026Fall.zip, ExerciseVII.zip

Each holds what a compile needs and nothing else: latexmkrc, the styles
(styles/*.sty, *.cls) and the project's TeX files, in the same folders as
here, with the project's build.sh, by which latexmkrc finds the project.
Notes, registers, scripts and checks stay out: Overleaf allows 7 MB of
editable text in a project, and all of MMSHandout holds more.

On Overleaf: New Project > Upload Project, then Menu > Compiler: XeLaTeX.

    python3 Template/tools/overleaf_zips.py      (from the MMSHandout folder)
"""
import io
import pathlib
import subprocess
import sys
import tarfile
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROJECTS = ['2026Fall', '2027Winter', 'ExerciseVI', 'ExerciseVII', 'ExerciseVIII']
TEX = ('.tex', '.sty', '.cls', '.bib', '.bst', '.png', '.jpg', '.jpeg', '.pdf', '.eps')
LIMIT = 7 * 1024 * 1024  # editable text in one Overleaf project


def wanted(name: str, project: str) -> bool:
    if name == 'latexmkrc':
        return True
    if name.startswith('styles/') and name.count('/') == 1:
        return name.endswith(('.sty', '.cls'))
    if not name.startswith(project + '/'):
        return False
    return name == f'{project}/build.sh' or name.endswith(TEX)


def main() -> int:
    archive = subprocess.run(['git', 'archive', '--format=tar', 'HEAD'], cwd=ROOT,
                             check=True, capture_output=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        members = [(m.name, tar.extractfile(m).read()) for m in tar.getmembers() if m.isfile()]
    out = ROOT / 'output' / 'overleaf'
    out.mkdir(parents=True, exist_ok=True)
    status = 0
    for project in PROJECTS:
        files = [(n, data) for n, data in members if wanted(n, project)]
        text = sum(len(data) for n, data in files if n.endswith(('.tex', '.sty', '.cls', '.bib')))
        target = out / f'{project}.zip'
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
            for name, data in sorted(files):
                z.writestr(name, data)
        flag = '' if text < LIMIT else '  OVER the 7 MB of editable text'
        if flag:
            status = 1
        print(f'{target.relative_to(ROOT)}: {len(files)} files, {text / 1048576:.2f} MB of text{flag}')
    return status


if __name__ == '__main__':
    sys.exit(main())
