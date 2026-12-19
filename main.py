import os


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(ind)[0]
    f = open(ind + "/" + name, "rb", buffering=1 << 23)
    f.readline()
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
