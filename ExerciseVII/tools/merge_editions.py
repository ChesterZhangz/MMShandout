#!/usr/bin/env python3
"""Combine the two class books without colliding internal destination names.

Run with Python containing pypdf after ExerciseVII/build.sh all. Each edition
stays separate. Original class covers, pages, bookmarks and links are retained.
"""
from pathlib import Path
import argparse
import hashlib
import json
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, TextStringObject, ArrayObject, DictionaryObject, NumberObject


def namespace(reader, prefix):
    def rename_target(obj):
        dest = obj.get('/Dest')
        if isinstance(dest, str):
            obj[NameObject('/Dest')] = TextStringObject(prefix + dest)
        action = obj.get('/A')
        if action:
            action = action.get_object()
            if action.get('/S') == '/GoTo' and isinstance(action.get('/D'), str):
                action[NameObject('/D')] = TextStringObject(prefix + action['/D'])

    def names(tree):
        tree = tree.get_object()
        entries = tree.get('/Names', [])
        for i in range(0, len(entries), 2):
            entries[i] = TextStringObject(prefix + str(entries[i]))
        if '/Limits' in tree:
            limits = tree['/Limits']
            for i in range(len(limits)):
                limits[i] = TextStringObject(prefix + str(limits[i]))
        for child in tree.get('/Kids', []):
            names(child)

    def outlines(node):
        while node:
            node = node.get_object()
            rename_target(node)
            if node.get('/First'):
                outlines(node['/First'])
            node = node.get('/Next')

    root = reader.trailer['/Root']
    tree = root['/Names'].get('/Dests') if '/Names' in root else None
    if tree:
        names(tree)
    if '/Outlines' in root:
        outlines(root['/Outlines'].get('/First'))
    for page in reader.pages:
        for annotation in page.get('/Annots', []):
            rename_target(annotation.get_object())


def verify(path, expected_pages, expected_names, content_hashes, ranges):
    reader = PdfReader(path)
    if len(reader.pages) != expected_pages:
        raise ValueError('Combined page count changed')
    if set(reader.named_destinations) != expected_names:
        raise ValueError('Combined named destinations were lost or changed')
    page_indices = {page.indirect_reference.idnum: i for i, page in enumerate(reader.pages)}
    for name, dest in reader.named_destinations.items():
        index = reader.get_destination_page_number(dest)
        cls = name.split('::', 1)[0]
        low, high = ranges[cls]
        if index is None or not low <= index < high:
            raise ValueError(f'Destination left its class pages: {name}')
    local_links = 0
    for index, page in enumerate(reader.pages):
        cls = next(cls for cls, (low, high) in ranges.items() if low <= index < high)
        low, high = ranges[cls]
        stream = page.get_contents()
        digest = hashlib.sha256(stream.get_data() if stream else b'').hexdigest()
        if digest != content_hashes[index]:
            raise ValueError(f'Page contents changed: {index+1}')
        for annotation in page.get('/Annots', []):
            obj = annotation.get_object()
            dest = obj.get('/Dest')
            action = obj.get('/A', {})
            action = action.get_object() if hasattr(action, 'get_object') else action
            if action.get('/S') == '/GoTo':
                dest = action.get('/D')
            if isinstance(dest, str) and dest not in expected_names:
                raise ValueError(f'Broken target on page {index+1}: {dest}')
            if isinstance(dest, str):
                if not dest.startswith(cls+'::'):
                    raise ValueError(f'Link crossed into another class on page {index+1}: {dest}')
                local_links += 1
            if isinstance(dest, (list, ArrayObject)) and dest and hasattr(dest[0], 'idnum'):
                target_index = page_indices.get(dest[0].idnum, -1)
                if not low <= target_index < high:
                    raise ValueError(f'Page reference left its class on page {index+1}')
                local_links += 1
    return {'pages': expected_pages, 'named_destinations': len(expected_names),
            'local_links_verified': local_links,
            'internal_links_remain_within_class': True,
            'page_content_streams_unchanged': True,
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    output = args.root/'output/pdf'
    report = {}
    for edition in ['学生版', '教师版']:
        writer = PdfWriter()
        names, hashes = set(), []
        labels, ranges, sources = ArrayObject(), {}, {}
        for cls in ['MMS1', 'MMS2']:
            source = output/f'ExerciseVII-{cls}-课后作业-{edition}.pdf'
            reader = PdfReader(source)
            offset = len(hashes)
            ranges[cls] = (offset, offset + len(reader.pages))
            sources[cls] = {'path': str(source), 'pages': len(reader.pages),
                            'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                            'combined_pages': [offset + 1, offset + len(reader.pages)]}
            source_labels = reader.trailer['/Root'].get('/PageLabels', {}).get('/Nums', [0, DictionaryObject()])
            for i in range(0, len(source_labels), 2):
                label = DictionaryObject(dict(source_labels[i+1]))
                label[NameObject('/P')] = TextStringObject(cls+' · '+str(label.get('/P', '')))
                labels.extend([NumberObject(offset+int(source_labels[i])), label])
            namespace(reader, cls+'::')
            names.update(reader.named_destinations)
            for page in reader.pages:
                stream = page.get_contents()
                hashes.append(hashlib.sha256(stream.get_data() if stream else b'').hexdigest())
            writer.append(reader, outline_item=cls+' '+edition, import_outline=True)
        writer._root_object[NameObject('/PageLabels')] = DictionaryObject({NameObject('/Nums'): labels})
        writer._root_object[NameObject('/PageLayout')] = NameObject('/OneColumn')
        writer.add_metadata({'/Title': 'ExerciseVII 两班合览 '+edition, '/Author': 'Mareate'})
        target = output/f'ExerciseVII-两班合览-{edition}.pdf'
        temporary = target.with_suffix('.tmp.pdf')
        with temporary.open('wb') as stream:
            writer.write(stream)
        report[target.name] = verify(temporary, len(hashes), names, hashes, ranges)
        report[target.name]['sources'] = sources
        temporary.replace(target)
    qa = args.root/'output/qa/Book'
    qa.mkdir(parents=True, exist_ok=True)
    (qa/'combined-editions.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
