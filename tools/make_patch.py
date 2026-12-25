"""Compare the original car file with the finished mod and store only the differences.
usage: python make_patch.py original.zip finished.zip caprice.patch"""
import sys, zipfile, struct, lzma, hashlib, json

def delta(old, new, B=16):
    # copy (from the original) / insert (new bytes) steps; everything in these files sits on 4-byte steps
    at = {}
    for i in range(0, len(old) - B + 1, 4):
        at.setdefault(old[i:i + B], i)
    ops, lit, j, start, expect = [], bytearray(), 0, 0, None
    def flush(end):
        if end > start:
            ops.append((0xFFFFFFFF, end - start)); lit.extend(new[start:end])
    while j < len(new):
        blk = new[j:j + B]
        k = j if len(blk) == B and old[j:j + B] == blk else at.get(blk) if len(blk) == B else None
        if k is None:
            j += 4; continue
        n = B
        while n < 1 << 28 and old[k + n:k + n + 256] == new[j + n:j + n + 256] and k + n + 256 <= len(old) and j + n + 256 <= len(new): n += 256
        while k + n < len(old) and j + n < len(new) and old[k + n] == new[j + n]: n += 1
        n = n if j + n == len(new) else n & ~3
        flush(j); ops.append((k, n)); j += n; start = j
    j = min(j, len(new)); flush(len(new))
    return ops, bytes(lit)

if __name__ == '__main__':
    src, dst, out = sys.argv[1:4]
    a, b = zipfile.ZipFile(src), zipfile.ZipFile(dst)
    sha = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
    head, body = {'original': sha(src), 'finished': sha(dst), 'files': []}, bytearray()
    for i in a.infolist():
        if b.getinfo(i.filename).CRC == i.CRC: continue
        old, new = a.read(i), b.read(i.filename)
        ops, lit = delta(old, new)
        o = b''.join(struct.pack('<2I', *x) for x in ops)
        head['files'].append([i.filename, len(ops), len(lit), hashlib.sha256(new).hexdigest()]); body += o + lit
        print(f'{i.filename.split("/")[-1]:42} size {len(new):8} new bytes {len(lit):8}')
    h = json.dumps(head).encode()
    open(out, 'wb').write(b'CAPRICE1' + lzma.compress(struct.pack('<I', len(h)) + h + bytes(body), preset=9))
