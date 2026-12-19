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
    f = open(ind + "/" + name, "rb", buffering=1 << 23)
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
    sp = bytes.split
    inc = INC
    if repeated:
        from collections import Counter
        bio.seek(start)
        d = {}
        for line, mult in Counter(bio).items():
            n, c, l = sp(line, b" ", 2)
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
        rows = None
        prefix = None
        if len(head) >= 32:
            cand = head[0][: head[0].find(b" ") + 1]
            if all(line.startswith(cand) for line in head):
                nrec = int_(header)
                if raw.count(b"\n" + cand) == nrec:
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
                    n, c, l = sp(line, b" ", 2)
                    v = int_(l) + inc[c[0]]
                    try:
                        old = d[n]
                    except KeyError:
                        d[n] = v
                    else:
                        d[n] = old + v
                    for line in bio:
                        n, c, l = sp(line, b" ", 2)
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
            rows = [(-((v >> LAT_BITS) & ERR_MASK), n, v >> COUNT_BITS, v & LAT_MASK) for n, v in d.items()]
            done = True
        if not done:
            bio.seek(start)
            d = {}
            it = iter(bio)
            for line in it:
                n, c, l = sp(line, b" ", 2)
                v = int_(l) + inc[c[0]]
                try:
                    old = d[n]
                except KeyError:
                    d[n] = v
                else:
                    d[n] = old + v
            rows = [(-((v >> LAT_BITS) & ERR_MASK), n, v >> COUNT_BITS, v & LAT_MASK) for n, v in d.items()]
    if repeated:
        rows = [(-v[1], n, v[0], v[2]) for n, v in d.items()]
    rows.sort()
    out = [b"%s %d %d %d" % (n, c0, -e, s) for e, n, c0, s in rows]
    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
        o.write(b"\n".join(out))
        if out:
            o.write(b"\n")
    os._exit(0)


main()
