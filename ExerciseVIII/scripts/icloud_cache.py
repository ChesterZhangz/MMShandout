#!/usr/bin/env python3
"""Copy iCloud-evicted source files into a local cache as soon as they are
downloaded (macOS evicts them again within minutes while the disk is full).

    python3 icloud_cache.py LIST CACHE [MINUTES]

LIST holds one absolute path per line.  Every 10 s: each listed file that is
materialised and not yet cached is read and written to CACHE/<sha1 of path>;
every 2 min the downloads of the uncached files are requested again.  Stops
when all are cached or after MINUTES (default 90).  Progress goes to stdout.
"""
import hashlib, os, subprocess, sys, time

SF_DATALESS = 0x40000000
lst, cache = sys.argv[1], sys.argv[2]
minutes = float(sys.argv[3]) if len(sys.argv) > 3 else 90
os.makedirs(cache, exist_ok=True)
paths = [l.rstrip('\n') for l in open(lst, encoding='utf-8') if l.strip()]


def key(p):
    return os.path.join(cache, hashlib.sha1(p.encode('utf-8')).hexdigest())


def request(ps):
    for i in range(0, len(ps), 50):
        subprocess.run(['brctl', 'download', *ps[i:i + 50]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


start = time.time(); last_req = 0
while True:
    todo = [p for p in paths if not os.path.exists(key(p))]
    for p in todo:
        try:
            if os.stat(p).st_flags & SF_DATALESS:
                continue
            data = open(p, 'rb').read()
        except OSError:
            continue
        open(key(p), 'wb').write(data)
    todo = [p for p in paths if not os.path.exists(key(p))]
    print(time.strftime('%H:%M:%S'), f'cached {len(paths) - len(todo)}/{len(paths)}', flush=True)
    if not todo or time.time() - start > minutes * 60:
        break
    if time.time() - last_req > 120:
        request(todo); last_req = time.time()
    time.sleep(10)
