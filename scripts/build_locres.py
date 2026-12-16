import json, sys, struct, os

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

ENTRIES = sys.argv[1]
OUT = sys.argv[2]
ORIG = sys.argv[3] if len(sys.argv) > 3 else None
USE_KEY = sys.argv[4] if len(sys.argv) > 4 else "value"   # "value" or "value_ckb"

entries = json.load(open(ENTRIES, encoding='utf-8'))

magic = bytes.fromhex("0e147475674a03fc4a15909dc3377f1b")
if ORIG:
    ob = open(ORIG, 'rb').read(16)
    if len(ob) == 16:
        magic = ob

def wfstring(s):
    if s is None:
        s = ""
    is_ansi = all(ord(c) < 0x80 for c in s)
    if is_ansi:
        data = s.encode('latin-1') + b'\x00'
        return struct.pack('<i', len(data)) + data
    else:
        data = s.encode('utf-16-le') + b'\x00\x00'
        return struct.pack('<i', -(len(data) // 2)) + data

# group by namespace preserving order of first appearance
ns_order = []
ns_map = {}
for e in entries:
    ns = e.get('namespace', 'Default')
    if ns not in ns_map:
        ns_map[ns] = []
        ns_order.append(ns)
    ns_map[ns].append(e)

# Assign sequential LUT index per key (in file order)
lut = []
for e in entries:
    v = e.get(USE_KEY, e.get('value', ''))
    lut.append(v if v is not None else '')

# Build namespace table
ns_table = b''
for ns in ns_order:
    keys = ns_map[ns]
    ns_table += struct.pack('<I', keys[0].get('namespace_hash', 0) & 0xFFFFFFFF)
    ns_table += wfstring(ns)
    ns_table += struct.pack('<I', len(keys))
    idx = 0
    for e in keys:
        # need the global index of this entry
        pass

# We need global index for each entry object; build id->index
id_index = {id(e): i for i, e in enumerate(entries)}

ns_table = b''
for ns in ns_order:
    keys = ns_map[ns]
    ns_table += struct.pack('<I', keys[0].get('namespace_hash', 0) & 0xFFFFFFFF)
    ns_table += wfstring(ns)
    ns_table += struct.pack('<I', len(keys))
    for e in keys:
        ns_table += struct.pack('<I', e.get('key_hash', 0) & 0xFFFFFFFF)
        ns_table += wfstring(e.get('key', ''))
        ns_table += struct.pack('<I', e.get('source_hash', 0) & 0xFFFFFFFF)
        ns_table += struct.pack('<i', id_index[id(e)])

# Header: magic(16) + version(1) + lut_offset(8) + entries_count(4) + namespace_count(4)
header_len = 16 + 1 + 8 + 4 + 4
lut_offset = header_len + len(ns_table)

# Build LUT
lut_bytes = struct.pack('<i', len(lut))
for v in lut:
    lut_bytes += wfstring(v)
    lut_bytes += struct.pack('<i', 1)  # refcount

out = bytearray()
out += magic
out += struct.pack('<B', 3)            # version Optimized_CityHash64_UTF16
out += struct.pack('<q', lut_offset)   # localized string array offset
out += struct.pack('<I', len(entries)) # entries count
out += struct.pack('<I', len(ns_order))# namespace count
assert len(out) == header_len, (len(out), header_len)
out += ns_table
assert len(out) == lut_offset, (len(out), lut_offset)
out += lut_bytes

with open(OUT, 'wb') as f:
    f.write(out)
print("entries:", len(entries), "namespaces:", len(ns_order), "lut:", len(lut))
print("wrote", OUT, len(out), "bytes; lut_offset", lut_offset)
