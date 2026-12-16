import sys, os, struct, shutil

try:
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
except Exception:
    pass

SRC = r"C:\Users\parja\AppData\Local\Temp\opencode\extracted\ProjectPBZ\Content\Paks\~mods\zzz_Arabic_P"
DST = r"C:\Users\parja\AppData\Local\Temp\opencode\build_kurdish"
FONT = r"C:\Windows\Fonts\Rabar_C.ttf"

ttf = open(FONT, 'rb').read()
print("font:", FONT, len(ttf), "bytes")
blob = struct.pack('<i', len(ttf)) + ttf + b'\x00' * 4
print("ufont blob:", len(blob))

if os.path.exists(DST):
    shutil.rmtree(DST)
shutil.copytree(SRC, DST)

n = 0
for dirpath, _, files in os.walk(DST):
    for fn in files:
        if fn.lower().endswith('.ufont'):
            p = os.path.join(dirpath, fn)
            open(p, 'wb').write(blob)
            n += 1
print("replaced ufonts:", n)

# sanity: list total
tot = 0
cnt = 0
for dirpath, _, files in os.walk(DST):
    for fn in files:
        tot += os.path.getsize(os.path.join(dirpath, fn))
        cnt += 1
print("files:", cnt, "bytes:", tot)
