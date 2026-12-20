import gc
gc.disable()
import os

LAT_BITS = 39
ERR_BITS = 19
COUNT_BITS = LAT_BITS + ERR_BITS
LAT_MASK = (1 << LAT_BITS) - 1
ERR_MASK = (1 << ERR_BITS) - 1
ERR_STEP = 1 << LAT_BITS
COUNT_STEP = 1 << COUNT_BITS
INC = [COUNT_STEP] * 256
INC[53] = COUNT_STEP + ERR_STEP


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(ind)[0]
    f = open(ind + "/" + name, "rb")
    raw = f.read()
    f.close()
    bio = __import__("io").BytesIO(raw)
    header = bio.readline()
    start = bio.tell()
    head = []
    readline = bio.readline
    for _ in range(512):
        line = readline()
        if not line:
            break
        head.append(line)
    repeated = len(head) >= 32 and len(set(head)) + 2 < len(head)
    int_ = int
    inc = INC
    if repeated:
        try:
            from _collections import _count_elements
            bio.seek(start)
            cnt = {}
            _count_elements(cnt, bio)
            items = cnt.items()
        except ImportError:
            from collections import Counter
            bio.seek(start)
            items = Counter(bio).items()
        d = {}
        for line, mult in items:
            n, c, l = line.split(b" ", 2)
            lat = int_(l) * mult
            e = (c[0] == 53) * mult
            v = d.get(n)
            if v is None:
                d[n] = [mult, e, lat]
            else:
                v[0] += mult
                v[1] += e
                v[2] += lat
    else:
        done = False
        prefix = None
        if len(head) >= 32:
            cand = head[0][: head[0].find(b" ") + 1]
            if all(line.startswith(cand) for line in head):
                nrec = int_(header)
                if raw.count(b"\n" + cand) == nrec:
                    try:
                        from _operator import itemgetter
                    except ImportError:
                        from operator import itemgetter
                    errors = raw.count(b"\n" + cand + b"5")
                    lines = raw.split(b"\n")
                    del lines[0]
                    if lines and lines[-1] == b"":
                        lines.pop()
                    off = len(cand) + 4
                    total = sum(map(int_, map(itemgetter(slice(off, None)), lines)))
                    svc = cand[:-1]
                    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
                        o.write(b"%s %d %d %d\n" % (svc, nrec, errors, total))
                    os._exit(0)
                prefix = cand
        if prefix is not None:
            bio.seek(start)
            plen = len(prefix)
            d = {}
            svc = prefix[:-1]
            run = 0
            err = 0
            tot = 0
            for line in bio:
                if line.startswith(prefix):
                    if line[plen] == 53:
                        err += 1
                    tot += int_(line[plen + 4:])
                    run += 1
                else:
                    d[svc] = tot + (err << LAT_BITS) + (run << COUNT_BITS)
                    n, c, l = line.split(b" ", 2)
                    v = int_(l) + inc[c[0]]
                    try:
                        old = d[n]
                    except KeyError:
                        d[n] = v
                    else:
                        d[n] = old + v
                    for line in bio:
                        n, c, l = line.split(b" ", 2)
                        v = int_(l) + inc[c[0]]
                        try:
                            old = d[n]
                        except KeyError:
                            d[n] = v
                        else:
                            d[n] = old + v
                    break
            else:
                d[svc] = tot + (err << LAT_BITS) + (run << COUNT_BITS)
            done = True
        if not done:
            bio.seek(start)
            d = {}
            it = iter(bio)
            for line in it:
                n, c, l = line.split(b" ", 2)
                v = int_(l) + inc[c[0]]
                try:
                    old = d[n]
                except KeyError:
                    d[n] = v
                else:
                    d[n] = old + v
    if repeated:
        rows = [(-v[1], n, v) for n, v in d.items()]
        rows.sort()
        out = [b"%s %d %d %d" % (n, v[0], -e, v[2]) for e, n, v in rows]
    else:
        sh = LAT_BITS
        em = ERR_MASK
        cb = COUNT_BITS
        lm = LAT_MASK
        buckets = {}
        for n, v in d.items():
            e = (v >> sh) & em
            try:
                buckets[e].append((n, v))
            except KeyError:
                buckets[e] = [(n, v)]
        out = []
        for e in sorted(buckets, reverse=True):
            g = buckets[e]
            g.sort()
            out.extend([b"%s %d %d %d" % (n, v >> cb, e, v & lm) for n, v in g])
    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
        o.write(b"\n".join(out))
        if out:
            o.write(b"\n")
    os._exit(0)


main()
