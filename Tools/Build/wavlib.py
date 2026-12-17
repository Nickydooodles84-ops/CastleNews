# Minimal WAV reader/writer for the build scripts (no numpy, no ffmpeg): PCM 16/24/32-bit and 32-bit float, any channel count.
import struct, array, math
def read(path):
    b = open(path, 'rb').read(); assert b[:4] == b'RIFF' and b[8:12] == b'WAVE', 'not a WAV: ' + path
    i = 12; fmt = data = None
    while i + 8 <= len(b):
        cid, n = b[i:i+4], struct.unpack('<I', b[i+4:i+8])[0]; body = b[i+8:i+8+n]
        if cid == b'fmt ': fmt = body
        elif cid == b'data': data = body
        i += 8 + n + (n & 1)
    tag, ch, rate, _, _, bits = struct.unpack('<HHIIHH', fmt[:16])
    if tag == 0xFFFE: tag = struct.unpack('<H', fmt[24:26])[0]
    if tag == 3 and bits == 32: s = array.array('f', data[:len(data)//4*4]).tolist()
    elif bits == 16: s = [v / 32768.0 for v in array.array('h', data[:len(data)//2*2])]
    elif bits == 24:
        n = len(data) // 3; s = [0.0] * n
        for k in range(n):
            v = data[3*k] | (data[3*k+1] << 8) | (data[3*k+2] << 16)
            s[k] = (v - (1 << 24) if v & 0x800000 else v) / 8388608.0
    elif bits == 32: s = [v / 2147483648.0 for v in array.array('i', data[:len(data)//4*4])]
    else: raise ValueError('unsupported %d-bit (tag %d) in %s' % (bits, tag, path))
    return dict(ch=ch, rate=rate, bits=bits, tag=tag, s=s, frames=len(s) // ch)
def write(path, w, start=0, end=None, fade=0.01, gain=1.0):
    """16-bit PCM of frames [start, end) with short fades at both ends."""
    ch = w['ch']; s = w['s']; end = w['frames'] if end is None else end; n = end - start; f = max(1, int(fade * w['rate']))
    out = array.array('h', [0] * (n * ch))
    for k in range(n):
        g = gain * min(1.0, k / f, (n - 1 - k) / f)
        for c in range(ch):
            out[k*ch+c] = max(-32767, min(32767, int(s[(start+k)*ch+c] * g * 32767)))
    raw = out.tobytes()
    open(path, 'wb').write(b'RIFF' + struct.pack('<I', 36 + len(raw)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, ch, w['rate'], w['rate']*ch*2, ch*2, 16) + b'data' + struct.pack('<I', len(raw)) + raw)
def save(path, ch, rate, s):
    """16-bit PCM from interleaved float samples"""
    raw = array.array('h', [max(-32767, min(32767, int(v * 32767))) for v in s]).tobytes()
    open(path, 'wb').write(b'RIFF' + struct.pack('<I', 36 + len(raw)) + b'WAVEfmt ' + struct.pack('<IHHIIHH', 16, 1, ch, rate, rate*ch*2, ch*2, 16) + b'data' + struct.pack('<I', len(raw)) + raw)
def to_ch(w, ch):
    """copy of w with ch channels (mono <-> stereo)"""
    if w['ch'] == ch: return w
    s = w['s']
    if w['ch'] == 1: t = [v for v in s for _ in range(ch)]
    else: t = [sum(s[k*w['ch']:(k+1)*w['ch']]) / w['ch'] for k in range(w['frames'])]
    return dict(w, ch=ch, s=t)
def cut(w, a, b, fin=0.01, fout=0.01, gain=1.0):
    """samples of seconds [a, b) with fades (s) at both ends"""
    ch = w['ch']; r = w['rate']; i0 = int(a * r); i1 = min(w['frames'], int(b * r)); n = i1 - i0; fi = max(1, int(fin * r)); fo = max(1, int(fout * r)); s = w['s']; out = [0.0] * (n * ch)
    for k in range(n):
        g = gain * min(1.0, k / fi, (n - 1 - k) / fo)
        base = (i0 + k) * ch
        for c in range(ch): out[k*ch+c] = s[base+c] * g
    return out
def loop(w, a, b, xf=2.0, gain=1.0):
    """seamless loop of seconds [a, b): the last xf seconds crossfade into the start"""
    ch = w['ch']; r = w['rate']; i0 = int(a * r); i1 = min(w['frames'], int(b * r)); x = int(xf * r); L = i1 - i0 - x; s = w['s']; out = [0.0] * (L * ch)
    for i in range(L):
        src = (i0 + x + i) * ch
        if i < L - x:
            for c in range(ch): out[i*ch+c] = s[src+c] * gain
        else:
            j = i - (L - x); t = j / x; head = (i0 + j) * ch
            for c in range(ch): out[i*ch+c] = (s[src+c] * math.sqrt(1 - t) + s[head+c] * math.sqrt(t)) * gain
    return out
def rms(s):
    return math.sqrt(sum(v * v for v in s) / max(1, len(s)))
def env(w, win=0.05):
    """peak level per window (all channels), in dBFS"""
    ch = w['ch']; s = w['s']; n = max(1, int(win * w['rate'])); out = []
    for k in range(0, w['frames'], n):
        seg = s[k*ch:(k+n)*ch]; p = max((abs(v) for v in seg), default=0.0); out.append(20 * math.log10(p) if p > 1e-6 else -120.0)
    return out
def segments(w, thresh=-40.0, gap=0.35, minlen=0.3, win=0.05):
    """(start s, end s) of sounds separated by at least `gap` s below `thresh` dB relative to the file's peak"""
    e = env(w, win); top = max(e); on = [v > top + thresh for v in e]; segs = []; k = 0
    while k < len(on):
        if on[k]:
            j = k; quiet = 0
            while j < len(on) and quiet * win < gap:
                quiet = 0 if on[j] else quiet + 1; j += 1
            end = j - quiet
            if (end - k) * win >= minlen: segs.append((k * win, end * win))
            k = j
        else: k += 1
    return segs
