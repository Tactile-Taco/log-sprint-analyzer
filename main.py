import os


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
    if len(head) >= 32 and len(set(head)) + 2 < len(head):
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
        if len(head) >= 32:
            prefix = head[0][: head[0].find(b" ") + 1]
            if all(line.startswith(prefix) for line in head):
                f.seek(0)
                data = f.read()
                nrec = int(header)
                if data.count(b"\n" + prefix) == nrec:
                    from operator import itemgetter
                    errors = data.count(b"\n" + prefix + b"5")
                    lines = data.split(b"\n")
                    del lines[0]
                    if lines and lines[-1] == b"":
                        lines.pop()
                    off = len(prefix) + 4
                    total = sum(map(int, map(itemgetter(slice(off, None)), lines)))
                    svc = prefix[:-1]
                    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
                        o.write(b"%s %d %d %d\n" % (svc, nrec, errors, total))
                    return
        f.seek(start)
        d = {}
        int_ = int
        sp = bytes.split
        for line in f:
            n, c, l = sp(line, b" ")
            lat = int_(l)
            e = c[0] == 53
            try:
                v = d[n]
            except KeyError:
                d[n] = [1, e, lat]
                continue
            v[0] += 1
            v[1] += e
            v[2] += lat
    f.close()
    rows = [(-v[1], n, v[0], v[2]) for n, v in d.items()]
    rows.sort()
    out = [b"%s %d %d %d" % (n, c0, -e, s) for e, n, c0, s in rows]
    with open(outd + "/" + name[:-3] + ".out", "wb") as o:
        o.write(b"\n".join(out))
        if out:
            o.write(b"\n")


main()
