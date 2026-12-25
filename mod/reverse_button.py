"""Adds "reverse gear on left stick click" to the default controller layout.
Every file in the zip keeps its place and size."""
import zipfile, zlib, struct, re

NAME = 'DefaultControllerMappingProfile0.xml'
LINE = '<Value Key="INPUTCMD_GEAR_REVERSE" Button="GamepadWheelInputLeftThumbstickButton" ButtonHigh="GamepadWheelInputNone"/>'
MOD = ' Modifier1="-1" Modifier2="-1" NegModifier1="-1" NegModifier2="-1"'  # optional, the game's own wheel profile leaves it out

def build(src):
    b = bytearray(open(src, 'rb').read()); z = zipfile.ZipFile(src); i = z.getinfo(NAME); old = z.read(i)
    t = old.decode('ascii').replace(MOD, ''); m = re.search(r'<Value Key="INPUTCMD_PAUSE_GAME"[^>]*/>', t)
    if not m or 'GEAR_REVERSE' in t: raise SystemExit('The controller file is a different version. Nothing was installed.')
    t = re.sub(r'\r\n[ \t]*', '\n', t[:m.end()] + '\r\n' + LINE + t[m.end():])
    if len(t) > len(old): raise SystemExit('The controller file is a different version. Nothing was installed.')
    k = t.rindex('</Profiles>'); d = (t[:k] + ' ' * (len(old) - len(t)) + t[k:]).encode('ascii')
    c = min((o.compress(d) + o.flush() for o in (zlib.compressobj(9, 8, -15, m_, s) for m_ in range(1, 10) for s in range(4))), key=len)
    if len(c) > i.compress_size: raise SystemExit('The controller file does not fit. Nothing was installed.')
    st = i.header_offset + 30 + sum(struct.unpack_from('<2H', b, i.header_offset + 26))
    b[st:st + i.compress_size] = c + b'\0' * (i.compress_size - len(c)); p = z.start_dir
    struct.pack_into('<2I', b, i.header_offset + 14, zlib.crc32(d), len(c))
    while b[p:p + 4] == b'PK\1\2':
        n, e, k = struct.unpack_from('<3H', b, p + 28)
        if b[p + 46:p + 46 + n].decode() == NAME: struct.pack_into('<2I', b, p + 16, zlib.crc32(d), len(c))
        p += 46 + n + e + k
    return bytes(b)
