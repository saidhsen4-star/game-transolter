"""Minimal Assassin's Creed Origins .forge reader (port of Blacksmith's Forge.cs)."""
import struct, sys, os

class Forge:
    def __init__(self, path):
        self.path = path
        self.entries = []  # list of dicts
        self._read()

    def _read(self):
        with open(self.path, 'rb') as f:
            hdr = f.read(21)
            magic = hdr[0:8]
            assert magic == b'scimitar', magic
            ver = struct.unpack_from('<i', hdr, 9)[0]
            off_dh = struct.unpack_from('<Q', hdr, 13)[0]
            self.version = ver
            self.off_dh = off_dh
            f.seek(off_dh)
            dh1 = f.read(44)
            num_entries = struct.unpack_from('<i', dh1, 0)[0]
            off_data = struct.unpack_from('<q', dh1, 36)[0]
            self.off_data = off_data
            f.seek(off_data)
            dh2 = f.read(48)
            (index_count, unk1, off_idx, off_next, istart, iend, off_names, unk2) = struct.unpack_from('<iiqqiiqq', dh2, 0)
            self.dh2 = dict(index_count=index_count, unk1=unk1, off_idx=off_idx, off_next=off_next,
                            istart=istart, iend=iend, off_names=off_names, unk2=unk2)
            f.seek(off_idx)
            raw_idx = f.read(index_count * 20)
            f.seek(off_names)
            raw_names = f.read(index_count * 192)
        idx = []
        for i in range(index_count):
            o, fid, size = struct.unpack_from('<qqi', raw_idx, i*20)
            idx.append((o, fid, size))
        names = []
        for i in range(index_count):
            p = i * 192
            (rawsize, fid, unk1, resid, u2a, u2b, nextc, prevc, unk3, ts) = struct.unpack_from('<iqiiiiiiii', raw_names, p)
            nm = raw_names[p+44:p+44+128].split(b'\x00')[0]
            nm = nm.decode('ascii', 'replace')
            names.append((rawsize, fid, unk1, resid, nextc, prevc, unk3, ts, nm))
        self.index_count = index_count
        self.entries = []
        for i in range(index_count):
            o, fid, size = idx[i]
            rawsize, nfid, unk1, resid, nextc, prevc, unk3, ts, nm = names[i]
            self.entries.append(dict(offset=o, fid=fid, size=size, resid=resid, nextc=nextc, prevc=prevc, name=nm))

    def read_entry(self, e):
        with open(self.path, 'rb') as f:
            f.seek(e['offset'])
            return f.read(e['size'])

    def read_at(self, offset, size):
        with open(self.path, 'rb') as f:
            f.seek(offset)
            return f.read(size)

if __name__ == '__main__':
    fg = Forge(sys.argv[1])
    print('version', fg.version, 'entries', fg.index_count, 'dh2', fg.dh2)
    pat = sys.argv[2].lower() if len(sys.argv) > 2 else None
    for e in fg.entries:
        if pat is None or pat in e['name'].lower():
            print(f"{e['offset']:>12} {e['size']:>10} {e['resid']:>10} {e['fid']:>20} {e['name']}")
