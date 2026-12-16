import struct, sys, json, io
try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

PATH = sys.argv[1]
OUT_JSON = sys.argv[2] if len(sys.argv) > 2 else None

data = open(PATH, 'rb').read()
pos = 0

def u8():
    global pos
    v = data[pos]; pos += 1; return v
def u32():
    global pos
    v = struct.unpack_from('<I', data, pos)[0]; pos += 4; return v
def i32():
    global pos
    v = struct.unpack_from('<i', data, pos)[0]; pos += 4; return v
def i64():
    global pos
    v = struct.unpack_from('<q', data, pos)[0]; pos += 8; return v

def fstring():
    global pos
    n = i32()
    if n == 0:
        return ""
    if n > 0:
        raw = data[pos:pos+n]; pos += n
        try:
            s = raw[:-1].decode('latin-1')
        except Exception:
            s = raw[:-1].decode('utf-8', 'replace')
        return s
    else:
        cnt = -n
        raw = data[pos:pos+cnt*2]; pos += cnt*2
        return raw[:-2].decode('utf-16-le', 'replace')

# magic 16 bytes
magic = data[0:16]
pos = 16
version = u8()
print("magic:", magic.hex(), "version:", version)

localized = []
if version >= 1:
    offset = i64()
    print("string LUT offset:", offset)
    if offset != -1:
        cur = pos
        pos = offset
        count = i32()
        print("LUT count:", count)
        for _ in range(count):
            s = fstring()
            ref = i32() if version >= 2 else -1
            localized.append(s)
        pos = cur
print("localized strings read:", len(localized))

if version >= 2:
    entries_count = u32()
    print("entries_count(field):", entries_count)
namespace_count = u32()
print("namespace_count:", namespace_count)

entries = []
total_keys = 0
for ni in range(namespace_count):
    ns_hash = u32() if version >= 2 else 0
    ns = fstring()
    key_count = u32()
    total_keys += key_count
    for ki in range(key_count):
        khash = u32() if version >= 2 else 0
        key = fstring()
        src_hash = u32()
        loc_index = i32()
        val = localized[loc_index] if 0 <= loc_index < len(localized) else ""
        entries.append({
            "namespace": ns,
            "key": key,
            "namespace_hash": ns_hash,
            "key_hash": khash,
            "source_hash": src_hash,
            "loc_index": loc_index,
            "value": val,
        })

print("TOTAL KEYS:", total_keys, "parsed:", len(entries))
print("=== first 15 entries ===")
for e in entries[:15]:
    print(json.dumps(e, ensure_ascii=False))

# some stats
nonempty = [e for e in entries if e['value'].strip()]
print("non-empty values:", len(nonempty))
print("=== 10 sample non-empty (middle) ===")
step = max(1, len(nonempty)//10)
for e in nonempty[::step][:10]:
    print(json.dumps(e, ensure_ascii=False))

if OUT_JSON:
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(entries, f, ensure_ascii=False, indent=1)
    print("wrote", OUT_JSON)
