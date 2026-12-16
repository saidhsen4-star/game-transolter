import sys, os, glob, struct

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ROOT = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\parja\AppData\Local\Temp\opencode\extracted\ProjectPBZ\Content\Paks\~mods\zzz_Arabic_P"

KURDISH = {
    0x0621:'ء',0x0627:'ا',0x0628:'ب',0x062A:'ت',0x062C:'ج',0x062D:'ح',0x062E:'خ',
    0x062F:'د',0x0631:'ر',0x0632:'ز',0x0633:'س',0x0634:'ش',0x0635:'ص',0x0636:'ض',
    0x0637:'ط',0x0639:'ع',0x063A:'غ',0x0641:'ف',0x0642:'ق',0x0643:'ك',0x0644:'ل',
    0x0645:'م',0x0646:'ن',0x0647:'ه',0x0648:'و',0x0649:'ى',0x064A:'ي',
    0x06D5:'ە',0x06CE:'ێ',0x06C6:'ۆ',0x0695:'ڕ',0x06B5:'ڵ',0x06A4:'ڤ',0x0698:'ژ',
    0x0686:'چ',0x06AF:'گ',0x067E:'پ',0x06BE:'ھ',0x06CC:'ی',0x06A9:'ک',0x06C0:'ۀ',
    0x06D0:'ې',0x06C7:'ۇ',0x06C8:'ۈ',0x06CB:'ۋ',0x06C5:'ۅ',0x0640:'ـ',
}

def tables(ttf):
    try:
        num = struct.unpack('>H', ttf[4:6])[0]
    except Exception:
        return {}
    res = {}
    off = 12
    for _ in range(num):
        if off + 16 > len(ttf): break
        tag = ttf[off:off+4].decode('latin-1')
        chk, ofs, ln = struct.unpack('>III', ttf[off+4:off+16])
        res[tag] = (ofs, ln)
        off += 16
    return res

def font_name(ttf, t):
    if 'name' not in t: return '?'
    ofs, ln = t['name']
    try:
        fmt, count, strOff = struct.unpack('>HHH', ttf[ofs:ofs+6])
    except Exception:
        return '?'
    names = {}
    for i in range(count):
        p = ofs + 6 + i*12
        pid, eid, lid, nid, l, o = struct.unpack('>HHHHHH', ttf[p:p+12])
        raw = ttf[ofs+strOff+o: ofs+strOff+o+l]
        try:
            if pid == 3 and eid in (1, 10):
                s = raw.decode('utf-16-be', 'replace')
            elif pid == 1 and eid == 0:
                s = raw.decode('mac-roman', 'replace')
            else:
                s = raw.decode('utf-16-be' if pid == 0 else 'latin-1', 'replace')
        except Exception:
            continue
        names.setdefault(nid, s)
    return names.get(6) or names.get(4) or names.get(1) or '?'

def cmap_supported(ttf, t, codepoints):
    """Return set of supported codepoints using format 4/12 subtables."""
    if 'cmap' not in t: return set(), 0
    ofs, ln = t['cmap']
    try:
        ver, n = struct.unpack('>HH', ttf[ofs:ofs+4])
    except Exception:
        return set(), 0
    best = None
    for i in range(n):
        p = ofs + 4 + i*8
        pid, eid, sub = struct.unpack('>HHI', ttf[p:p+8])
        fmt = struct.unpack('>H', ttf[ofs+sub:ofs+sub+2])[0]
        score = 0
        if fmt == 12: score = 3
        elif fmt == 4: score = 2
        if best is None or score > best[0]:
            best = (score, ofs+sub, fmt)
    if not best: return set(), 0
    _, so, fmt = best
    got = set()
    if fmt == 4:
        segX2 = struct.unpack('>H', ttf[so+6:so+8])[0]
        seg = segX2 // 2
        endo = so + 14
        starto = endo + segX2 + 2
        deltao = starto + segX2
        rangeo = deltao + segX2
        for s in range(seg):
            end = struct.unpack('>H', ttf[endo+s*2:endo+s*2+2])[0]
            start = struct.unpack('>H', ttf[starto+s*2:starto+s*2+2])[0]
            delta = struct.unpack('>h', ttf[deltao+s*2:deltao+s*2+2])[0]
            ro = struct.unpack('>H', ttf[rangeo+s*2:rangeo+s*2+2])[0]
            for cp in codepoints:
                if start <= cp <= end:
                    if ro == 0:
                        got.add(cp)
                    else:
                        gi_addr = rangeo + s*2 + ro + (cp - start)*2
                        if gi_addr + 2 <= len(ttf):
                            gi = struct.unpack('>H', ttf[gi_addr:gi_addr+2])[0]
                            if gi != 0: got.add(cp)
    elif fmt == 12:
        ngroups = struct.unpack('>I', ttf[so+12:so+16])[0]
        groups = so + 16
        for g in range(ngroups):
            p = groups + g*12
            sc, ec, sg = struct.unpack('>III', ttf[p:p+12])
            for cp in codepoints:
                if sc <= cp <= ec:
                    got.add(cp)
    return got, fmt

fonts = sorted(glob.glob(ROOT + r"\**\*.ufont", recursive=True))
print("ufont count:", len(fonts))
print()
for f in fonts:
    b = open(f, 'rb').read()
    i = b.find(b'\x00\x01\x00\x00')
    if i < 0:
        print(os.path.basename(f), "NO TTF")
        continue
    ttf = b[i:]
    t = tables(ttf)
    nm = font_name(ttf, t)
    got, fmt = cmap_supported(ttf, t, KURDISH.keys())
    missing = [KURDISH[cp] for cp in KURDISH if cp not in got]
    rel = os.path.relpath(f, ROOT)
    print(f"{rel}\n    ttf_off={i} ttf_len={len(ttf)} ver={ttf[0:4].hex()} tables={len(t)} fmt={fmt}")
    print(f"    name={nm!r}  kurdish={len(got)}/{len(KURDISH)} missing={''.join(missing)!r}")
