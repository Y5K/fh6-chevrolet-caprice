"""Installs the Chevrolet Caprice over the 2014 HSV GEN-F GTS in Forza Horizon 6 (Steam).

  python install.py "D:\\SteamLibrary\\steamapps\\common\\ForzaHorizon6"
  python install.py "<game folder>" --reverse-button    also puts reverse gear on the left stick click (experimental)
  python install.py "<game folder>" --remove            takes the mod out again

Needs Python 3.8 or newer, nothing else. The original game files are only read, never changed:
the mod goes into the game's separate "mediapc" folder.
"""
import sys, os, struct, zlib, lzma, zipfile, hashlib, json, subprocess, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
CAR, PAD = 'HOL_HSVGTS_14.zip', 'inputmappingprofiles.zip'
sha = lambda b: hashlib.sha256(b).hexdigest()

def forza_open():
    if os.name != 'nt': return False
    return 'forzahorizon6' in subprocess.run(['tasklist'], capture_output=True, text=True, errors='replace').stdout.lower()

def rebuild(old, ops, lit):
    out, p = bytearray(), 0
    for i in range(0, len(ops), 8):
        k, n = struct.unpack_from('<2I', ops, i)
        if k == 0xFFFFFFFF: out += lit[p:p + n]; p += n
        else: out += old[k:k + n]
    return bytes(out)

def replace(src, new):
    # swaps files inside the zip without moving anything: the game expects every file at its old place and size
    raw = bytearray(open(src, 'rb').read()); z = zipfile.ZipFile(src)
    I = sorted(z.infolist(), key=lambda i: i.header_offset); ends = [i.header_offset for i in I[1:]] + [z.start_dir]
    cen, p = {}, z.start_dir
    while raw[p:p + 4] == b'PK\1\2':
        n, e, c = struct.unpack_from('<3H', raw, p + 28); cen[raw[p + 46:p + 46 + n].decode()] = p; p += 46 + n + e + c
    for i, e in zip(I, ends):
        if i.filename not in new: continue
        d = new[i.filename]; assert len(d) == i.file_size
        st = i.header_offset + 30 + sum(struct.unpack_from('<2H', raw, i.header_offset + 26))
        c = min(((lambda o: o.compress(d) + o.flush())(zlib.compressobj(l, 8, -15, m, s)) for l, m, s in
                 ((9, 9, 0), (9, 8, 0), (9, 7, 0), (9, 9, 1), (9, 8, 1), (8, 8, 0), (6, 8, 0), (7, 9, 0))), key=len)
        if len(c) > e - st: sys.exit(f'{i.filename} does not fit. Try another Python version. Nothing was installed.')
        raw[st:e] = c + b'\0' * (e - st - len(c))
        for q in (i.header_offset + 14, cen[i.filename] + 16): struct.pack_into('<2I', raw, q, zlib.crc32(d), len(c))
    return bytes(raw)

def build_car(src):
    b = lzma.decompress(open(os.path.join(HERE, 'mod', 'caprice.patch'), 'rb').read()[8:])
    n = struct.unpack_from('<I', b)[0]; head = json.loads(b[4:4 + n]); p = 4 + n
    if sha(open(src, 'rb').read()) != head['original']:
        sys.exit('Your copy of the car file is a different game version from the one this mod was made for. Nothing was installed.')
    z, new = zipfile.ZipFile(src), {}
    for name, nops, nlit, want in head['files']:
        d = rebuild(z.read(name), b[p:p + nops * 8], b[p + nops * 8:p + nops * 8 + nlit]); p += nops * 8 + nlit
        if sha(d) != want: sys.exit(f'{name} did not come out right. Nothing was installed.')
        new[name] = d
    return replace(src, new)

def put(data, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and open(dst, 'rb').read() != data:
        k = dst + '.before-caprice'
        if not os.path.exists(k): shutil.copyfile(dst, k); print('Your earlier mod file was kept as', k)
    open(dst + '.tmp', 'wb').write(data); os.replace(dst + '.tmp', dst)
    assert open(dst, 'rb').read() == data; print('Installed', dst)

def main():
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; opt = {x for x in sys.argv[1:] if x.startswith('--')}
    if len(a) != 1 or opt - {'--reverse-button', '--remove'}: sys.exit(__doc__)
    g = a[0]; src = os.path.join(g, 'media', 'Cars', CAR); pad = os.path.join(g, 'media', PAD)
    dc, dp = os.path.join(g, 'mediapc', 'cars', CAR), os.path.join(g, 'mediapc', PAD)
    if not os.path.exists(src): sys.exit('Could not find media\\Cars\\' + CAR + ' in ' + g)
    if forza_open(): sys.exit('Close Forza first, then run this again.')
    if '--remove' in opt:
        for d in (dc, dp):
            if os.path.exists(d):
                os.remove(d); print('Removed', d)
                if os.path.exists(d + '.before-caprice'): os.replace(d + '.before-caprice', d); print('Put your earlier mod file back')
        return
    car = build_car(src)
    if '--reverse-button' in opt:
        sys.path.insert(0, os.path.join(HERE, 'mod')); from reverse_button import build; button = build(pad)
    put(car, dc)
    if '--reverse-button' in opt: put(button, dp)
    print('Done. The Caprice takes the place of the 2014 HSV GEN-F GTS.')

if __name__ == '__main__': main()
