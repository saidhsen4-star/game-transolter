import ctypes, sys
off = int(sys.argv[1], 16)
rawlen = int(sys.argv[2], 16)
path = sys.argv[3] if len(sys.argv) > 3 else 'eng_pkg.bin'
dll = ctypes.CDLL(r'C:\Program Files (x86)\DODI-Repacks\Assassins Creed Origins\oo2core_4_win64.dll')
dec = dll.OodleLZ_Decompress
dec.restype = ctypes.c_longlong
dec.argtypes = [ctypes.c_char_p, ctypes.c_longlong, ctypes.c_char_p, ctypes.c_longlong,
               ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
               ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int]
d = open(path, 'rb').read()
src = d[off:]
out = ctypes.create_string_buffer(rawlen + 4096)
r = dec(src, len(src), out, rawlen, 0, 0, 0, 0, None, None, None, None, None, 3)
if r > 0:
    print('OK', r, out.raw[:48].hex(' '))
    open('oodle_out.bin', 'wb').write(out.raw[:r])
else:
    print('FAIL', r)
