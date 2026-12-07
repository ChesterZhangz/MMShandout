#!/usr/bin/env python3
"""Near-duplicate stems: every item of ExerciseVIII against the problems the
students have already met (user, 2026-11-11: no repeats with earlier work).

    python3 scripts/check_stems.py [--sim 0.5] [NN ...]

Compared with: the fall, winter and spring handouts and the fall homework
(MMSHandout/20*/Lessons), ExerciseVII, the fall homework book VI
(课程LaTeX/MMS课程作业/2025MMS) and FirstRoundReview (Volume*/Chapter*,
Volume*/Lessons), and the other sets of this book.  Texts are normalised as
in Template/tools/check_cross_duplicates.py (TeX commands, digits and
punctuation removed) and compared by character 3-gram Jaccard similarity on
paragraph-sized chunks.  Every pair at or above the threshold is printed for
review; a hit is a duplicate only when the mathematics is the same.
"""
import collections, glob, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MMS = os.path.dirname(os.path.dirname(HERE))
SKIP = {'build', 'output', 'outputs', 'archive', 'Archive', '.git', '__pycache__'}


def norm(t):
    t = re.sub(r'(?m)%.*$', '', t)
    t = re.sub(r'\\begin\{(choices|tikzpicture)\}.*?\\end\{\1\}', '', t, flags=re.S)
    t = re.sub(r'\\[a-zA-Z]+', ' ', t)
    return re.sub(r'[0-9{}$\\\s_^()（）,，.．、;；:：\[\]=+\-<>|*/&~@#!?"“”\'‘’]', '', t)


def grams(t, n=3):
    return {t[i:i + n] for i in range(len(t) - n + 1)}


# Files that iCloud has evicted (macOS "Optimize Mac Storage") are dataless
# placeholders; reading one waits for the download and can hang.  They are
# skipped and counted, and both checks print the count, so a run with skipped
# files is known to be incomplete.
# A placeholder is read from a local copy when the environment variable
# EVIII_ICLOUD_CACHE names a folder of copies, each stored under the SHA-1 of
# its absolute path (made while the file was briefly downloaded).
SF_DATALESS = 0x40000000
SKIPPED = []
CACHE = os.environ.get('EVIII_ICLOUD_CACHE', '')


def cached(p):
    if not CACHE:
        return None
    import hashlib
    c = os.path.join(CACHE, hashlib.sha1(p.encode('utf-8')).hexdigest())
    return c if os.path.exists(c) else None


def dataless(p):
    try:
        return bool(os.stat(p).st_flags & SF_DATALESS)
    except (OSError, AttributeError):
        return False


def read_source(p):
    """Text of an earlier source file, from the local copy if it is a placeholder."""
    c = cached(p) if dataless(p) else None
    return open(c or p, encoding='utf-8').read()


def walk(root, pattern):
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if re.fullmatch(pattern, f):
                p = os.path.join(dp, f)
                if dataless(p) and not cached(p):
                    SKIPPED.append(p)
                    continue
                yield p


def report_skipped():
    if SKIPPED:
        print(f'WARN {len(SKIPPED)} earlier source file(s) are iCloud placeholders (not downloaded) and were not read; '
              f'first: {os.path.relpath(SKIPPED[0], MMS)}')


def old_sources():
    roots = [(os.path.join(MMS, 'MMSHandout', d), r'.*\.tex') for d in ('2026Fall', '2027Winter', '2027Spring')]
    roots += [(os.path.join(MMS, 'MMSHandout', 'ExerciseVII'), r'content\.tex')]
    roots += [(os.path.join(MMS, '课程LaTeX', 'MMS课程作业', '2025MMS'), r'.*\.tex')]
    for v in glob.glob(os.path.join(MMS, '课程LaTeX', 'FirstRoundReview', 'Volume*')):
        for sub in glob.glob(os.path.join(v, 'Chapter*')) + glob.glob(os.path.join(v, 'Lessons')):
            roots.append((sub, r'.*\.tex'))
    for root, pat in roots:
        for p in walk(root, pat):
            yield p


def chunks(text):
    # paragraphs, list items and environments of examples and problems
    parts = re.split(r'\n\s*\n|\\item\b|\\begin\{example\}|\\begin\{questionbody\}|\\QuestionStart', text)
    for p in parts:
        n = norm(p)
        if len(n) >= 25:
            yield n, p.strip()[:80].replace('\n', ' ')


def new_items(sets):
    out = []
    for nn in sets:
        path = os.path.join(HERE, 'Exercises', f'Set{nn}', 'content.tex')
        src = open(path, encoding='utf-8').read()
        numbers = list(range(1, 12)) + [13, 14, 15] + list(range(17, 21))
        for k, m in enumerate(re.finditer(r'\\begin\{exercise\}(.*?)\\end\{exercise\}', src, re.S)):
            stem = re.sub(r'\\(partmarks|answerspace)\{[^}]*\}', '', m.group(1))
            out.append((f'Set{nn}·T{numbers[k]}', norm(stem)))
    return out


def main(args):
    sim = 0.5
    if '--sim' in args:
        i = args.index('--sim'); sim = float(args[i + 1]); del args[i:i + 2]
    # Sets still being written (folder without content.tex) are skipped.
    allsets = sorted(os.path.basename(os.path.dirname(p))[3:]
                     for p in glob.glob(os.path.join(HERE, 'Exercises', 'Set[0-9][0-9]', 'content.tex')))
    sets = args or allsets
    items = [(lab, grams(n)) for lab, n in new_items(sets)]
    others = [(lab, grams(n)) for lab, n in new_items(allsets)]
    universe = set().union(*(g for _, g in items))
    # Old chunks keep only the 3-grams that occur in the new stems, so the
    # index stays small; their full size is kept for the Jaccard ratio.
    index = collections.defaultdict(list)
    store = []
    nfiles = 0
    def add(size, rel, where, preview):
        k = len(store); store.append((size, where, preview))
        for x in rel:
            index[x].append(k)
    for path in old_sources():
        try:
            text = read_source(path)
        except (UnicodeDecodeError, OSError):
            continue
        nfiles += 1
        for n, preview in chunks(text):
            g = grams(n)
            rel = g & universe
            if len(rel) >= 8:
                add(len(g), rel, os.path.relpath(path, MMS), preview)
    for lab, g in others:
        add(len(g), g & universe, lab, '')
    hits = 0
    for label, g in items:
        if not g:
            continue
        count = collections.Counter()
        for x in g:
            for k in index.get(x, ()):
                count[k] += 1
        for k, c in count.most_common(30):
            size, where, preview = store[k]
            if where == label:
                continue
            j = c / (len(g) + size - c)
            cover = c / max(size, 1)
            if j >= sim or (cover >= 0.85 and size >= 40):
                hits += 1
                print(f'{label}  ~ {where}  J={j:.2f} cover={cover:.2f}  {preview}')
    print(f'{nfiles} source files, {len(store)} chunks; {len(items)} item(s) checked, {hits} pair(s) to review')
    report_skipped()
    return 1 if hits else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
