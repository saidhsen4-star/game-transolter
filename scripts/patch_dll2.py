import sys, struct
from capstone import *

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SRC = r"C:\Users\parja\AppData\Local\Temp\opencode\extracted\platform\steam\version.dll"
DST = r"C:\Users\parja\AppData\Local\Temp\opencode\version_kurdish.dll"

NAME = "\u200eکوردی (سۆرانی)"   # LRM + Kurdish (Sorani)

b = bytearray(open(SRC, "rb").read())

# PE info
pe = struct.unpack("<I", b[0x3C:0x40])[0]
nsec = struct.unpack("<H", b[pe + 6:pe + 8])[0]
optsz = struct.unpack("<H", b[pe + 20:pe + 22])[0]
opt = pe + 24
sec = opt + optsz

RD = None
for i in range(nsec):
    o = sec + i * 40
    nm = bytes(b[o:o + 8]).rstrip(b"\x00").decode()
    vsz, va, rsz, raw = struct.unpack("<IIII", b[o + 8:o + 24])
    if nm == ".rdata":
        RD = (o, va, vsz, raw, rsz)
print("rdata header off", hex(RD[0]), "va", hex(RD[1]), "vsz", hex(RD[2]), "raw", hex(RD[3]), "rsz", hex(RD[4]))

NEW_RVA = 0x1B900
new_off = RD[3] + (NEW_RVA - RD[1])
print("write new name at file", hex(new_off), "rva", hex(NEW_RVA))

enc = NAME.encode("utf-16-le") + b"\x00\x00"
assert len(enc) <= 0x40
assert all(x == 0 for x in b[new_off:new_off + 0x40]), "target area not empty"
b[new_off:new_off + len(enc)] = enc

# extend .rdata virtual size so bytes are definitely mapped
new_vsz = (NEW_RVA + len(enc) + 15) & ~15
new_vsz -= RD[1]
struct.pack_into("<I", b, RD[0] + 8, new_vsz)
print("rdata vsz", hex(RD[2]), "->", hex(new_vsz), "page end", hex((RD[1] + new_vsz + 0xFFF) & ~0xFFF))

# patch lea rdx, [rip+disp] at 0x124B
lea_off = 0x400 + (0x124B - 0x1000)
assert bytes(b[lea_off:lea_off + 3]) == b"\x48\x8d\x15", b[lea_off:lea_off + 3].hex()
old_disp = struct.unpack("<i", b[lea_off + 3:lea_off + 7])[0]
next_rva = 0x124B + 7
print("old target", hex(next_rva + old_disp), "disp", hex(old_disp))
new_disp = NEW_RVA - next_rva
struct.pack_into("<i", b, lea_off + 3, new_disp)
print("new disp", hex(new_disp & 0xffffffff), "-> target", hex(next_rva + new_disp))

open(DST, "wb").write(b)
print("written", DST, len(b))

# verify disasm
bb = bytes(b)
text = bb[0x400:0x400 + 0xF300]
md = Cs(CS_ARCH_X86, CS_MODE_64)
for ins in md.disasm(text[0x124B - 0x1000:0x124B - 0x1000 + 7], 0x180000000 + 0x124B):
    print("disasm:", ins.mnemonic, ins.op_str)
print("string:", bb[new_off:new_off + len(enc)].decode("utf-16-le"))
