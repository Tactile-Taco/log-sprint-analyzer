import os

LAT_BITS = 39
ERR_BITS = 19
LAT_MASK = (1 << LAT_BITS) - 1
ERR_MASK = (1 << ERR_BITS) - 1
ERR_STEP = 1 << LAT_BITS
CNT_STEP = 1 << (LAT_BITS + ERR_BITS)


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(ind)[0]
    f = open(ind + "/" + name, "rb", buffering=1 << 23)
    header = f.readline()
    start = f.tell()
    head = []
    for _ in range(512):
        line = f.readline()
        if not line:
            break
        head.append(line)
    repeated = len(head) >= 32 and len(set(head)) + 2 < len(head)
    if repeated:
        from collections import Counter
        f.seek(start)
        d = {}
        int_ = int
        sp = bytes.split
        for line, mult in Counter(f).items():
            n, c, l = sp(line, b" ")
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
        data = None
        if len(head) >= 32:
            cand = head[0][: head[0].find(b" ") + 1]
            if all(line.startswith(cand) for line in head):
                f.seek(0)
                data = f.read()
                nrec = int(header)
                if data.count(b"\n" + cand) == nrec:
                    from operator import itemgetter
                    errors = data.count(b"\n" + cand + b"5")
                    lines = data.split(b"\n")
                    del lines[0]
                    if lines and lines[-1] == b"":
                        lines.pop()
                    off = len(cand) + 4
                    total = sum(map(int, map(itemgetter(slice(off, None)), lines)))
                    svc = cand[:-1]
                    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
                        o.write(b"%s %d %d %d\n" % (svc, nrec, errors, total))
                    f.close()
                    return
                prefix = cand
        if prefix is not None:
            from io import BytesIO
            bio = BytesIO(data)
            bio.readline()
            plen = len(prefix)
            int_ = int
            sp = bytes.split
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
                    d[svc] = tot + (err << LAT_BITS) + (run << (LAT_BITS + ERR_BITS))
                    n, c, l = sp(line, b" ")
                    v = int_(l) + CNT_STEP
                    if c[0] == 53:
                        v += ERR_STEP
                    try:
                        old = d[n]
                    except KeyError:
                        d[n] = v
                    else:
                        d[n] = old + v
                    for line in bio:
                        n, c, l = sp(line, b" ")
                        v = int_(l) + CNT_STEP
                        if c[0] == 53:
                            v += ERR_STEP
                        try:
                            old = d[n]
                        except KeyError:
                            d[n] = v
                        else:
                            d[n] = old + v
                    break
            else:
                d[svc] = tot + (err << LAT_BITS) + (run << (LAT_BITS + ERR_BITS))
            rows = [(-((v >> LAT_BITS) & ERR_MASK), n, v >> (LAT_BITS + ERR_BITS), v & LAT_MASK) for n, v in d.items()]
            done = True
        if not done:
            f.seek(start)
            d = {}
            int_ = int
            sp = bytes.split
            for line in f:
                n, c, l = sp(line, b" ")
                v = int_(l) + CNT_STEP
                if c[0] == 53:
                    v += ERR_STEP
                try:
                    old = d[n]
                except KeyError:
                    d[n] = v
                else:
                    d[n] = old + v
            rows = [(-((v >> LAT_BITS) & ERR_MASK), n, v >> (LAT_BITS + ERR_BITS), v & LAT_MASK) for n, v in d.items()]
    f.close()
    if repeated:
        rows = [(-v[1], n, v[0], v[2]) for n, v in d.items()]
    rows.sort()
    out = [b"%s %d %d %d" % (n, c0, -e, s) for e, n, c0, s in rows]
    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
        o.write(b"\n".join(out))
        if out:
            o.write(b"\n")


main()
