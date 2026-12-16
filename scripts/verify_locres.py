import sys, struct

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass


def read_fstring(b, p):
    n = struct.unpack('<i', b[p:p + 4])[0]
    p += 4
    if n == 0:
        return '', p
    if n > 0:
        s = b[p:p + n - 1].decode('latin-1', 'replace')
        return s, p + n
    n = -n
    s = b[p:p + n * 2 - 2].decode('utf-16-le', 'replace')
    return s, p + n * 2


def parse(path):
    b = open(path, 'rb').read()
    pos = 16
    ver = b[pos]; pos += 1
    lut_off = struct.unpack('<q', b[pos:pos + 8])[0]; pos += 8
    entries_count = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4
    ns_count = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4

    # string LUT
    lut = []
    q = lut_off
    lut_n = struct.unpack('<i', b[q:q + 4])[0]; q += 4
    for _ in range(lut_n):
        s, q = read_fstring(b, q)
        _ref = struct.unpack('<i', b[q:q + 4])[0]; q += 4
        lut.append(s)

    out = []
    for _ in range(ns_count):
        _nsh = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4
        ns, pos = read_fstring(b, pos)
        kc = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4
        for _ in range(kc):
            _kh = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4
            key, pos = read_fstring(b, pos)
            _sh = struct.unpack('<I', b[pos:pos + 4])[0]; pos += 4
            li = struct.unpack('<i', b[pos:pos + 4])[0]; pos += 4
            out.append((ns, key, lut[li]))
    return ver, entries_count, ns_count, out


if __name__ == '__main__':
    a = parse(sys.argv[1])
    b = parse(sys.argv[2])
    print("A: ver", a[0], "entries", a[1], "ns", a[2], "parsed", len(a[3]))
    print("B: ver", b[0], "entries", b[1], "ns", b[2], "parsed", len(b[3]))
    da = {(ns, k): v for ns, k, v in a[3]}
    db = {(ns, k): v for ns, k, v in b[3]}
    print("keys equal:", set(da) == set(db), "A", len(da), "B", len(db))
    diff = [k for k in da if da[k] != db.get(k)]
    print("value diffs:", len(diff))
    for k in diff[:10]:
        print("  ", k, repr(da[k])[:80], "!=", repr(db.get(k))[:80])
