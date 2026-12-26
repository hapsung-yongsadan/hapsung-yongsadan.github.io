# 루미에르 온라인 배경음악·환경음·효과음을 코드로 직접 만듦 (외부 소리 파일 없음)
import numpy as np, subprocess, sys, os, json, wave

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
TAU = 2 * np.pi

def mid(m): return 440.0 * 2 ** ((m - 69) / 12)
NOTE = {'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def n(s):  # 'D3' -> midi
    name, octv = s[:-1], int(s[-1]); return 12 * (octv + 1) + NOTE[name]

# ---------- 필터 (주파수 영역, 원형 → 반복 이음새 없음) ----------
def spec_filter(x, sr, fn):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / sr); return np.fft.irfft(X * fn(f), len(x))
def lp(x, sr, fc, order=4): return spec_filter(x, sr, lambda f: 1 / np.sqrt(1 + (f / fc) ** (2 * order)))
def hp(x, sr, fc, order=2): return spec_filter(x, sr, lambda f: 1 - 1 / np.sqrt(1 + (np.maximum(f, 1e-9) / fc) ** (2 * order)))
def bp(x, sr, lo, hi): return hp(lp(x, sr, hi), sr, lo)

def reverb_ir(sr, secs, tone=4000, seed=1):
    r = np.random.default_rng(seed); L = int(sr * secs); t = np.arange(L) / sr
    ir = r.standard_normal(L) * np.exp(-t * 6.9 / secs); ir = lp(ir, sr, tone, 2); ir[:int(sr * 0.012)] *= np.linspace(0, 1, int(sr * 0.012))
    return ir / np.sqrt(np.sum(ir ** 2))
def conv_circ(x, ir):
    N = len(x); h = np.zeros(N); h[:min(N, len(ir))] = ir[:N]; return np.fft.irfft(np.fft.rfft(x) * np.fft.rfft(h), N)
def conv_lin(x, ir):
    N = len(x) + len(ir); return np.fft.irfft(np.fft.rfft(x, N) * np.fft.rfft(ir, N), N)

# ---------- 악기 ----------
def env_ad(t, a, d): return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def pluck(sr, f, dur, bright=1.6, decay=1.2, harm=14, inh=0.0004):
    t = np.arange(int(sr * dur)) / sr; y = np.zeros_like(t)
    for k in range(1, harm + 1):
        fk = f * k * np.sqrt(1 + inh * k * k)
        if fk > sr / 2.2: break
        y += np.sin(TAU * fk * t + k) / k ** bright * np.exp(-t * (1 / decay) * (1 + 0.35 * k))
    return y * np.minimum(1, t / 0.004)
def bell(sr, f, dur, decay=1.5):
    t = np.arange(int(sr * dur)) / sr; y = np.zeros_like(t)
    for r_, a_, d_ in [(1, 1, 1), (2.0, .45, .7), (2.76, .35, .5), (5.4, .22, .3), (8.93, .12, .18)]:
        if f * r_ < sr / 2.2: y += a_ * np.sin(TAU * f * r_ * t) * np.exp(-t / (decay * d_))
    return y * np.minimum(1, t / 0.002)
def saw_pad(sr, f, dur, att=1.2, rel=1.2, det=(-0.11, 0, 0.13), harm=16, seed=0):
    t = np.arange(int(sr * dur)) / sr; y = np.zeros_like(t); r = np.random.default_rng(seed)
    for d in det:
        fd = f * 2 ** (d / 12); ph = r.uniform(0, TAU)
        for k in range(1, harm + 1):
            if fd * k > sr / 2.2: break
            y += np.sin(TAU * fd * k * t + ph * k) / k
    e = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel).clip(0, 1)
    return y * e / len(det)
def flute(sr, f, dur, vib=5.2):
    t = np.arange(int(sr * dur)) / sr; ph = TAU * f * t + 0.012 * f / vib * np.sin(TAU * vib * t) * np.minimum(1, t / 0.4)
    y = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    e = np.minimum(1, t / 0.09) * np.minimum(1, (dur - t) / 0.15).clip(0, 1)
    br = np.random.default_rng(int(f)).standard_normal(len(t)) * 0.05
    return (y + br) * e
def kick(sr, dur=0.5, f0=110, f1=42):
    t = np.arange(int(sr * dur)) / sr; f = f1 + (f0 - f1) * np.exp(-t / 0.05); ph = TAU * np.cumsum(f) / sr
    return np.sin(ph) * np.exp(-t / 0.16) * np.minimum(1, t / 0.002)
def tom(sr, f, dur=0.6):
    t = np.arange(int(sr * dur)) / sr; ff = f * (1 + 0.5 * np.exp(-t / 0.03)); ph = TAU * np.cumsum(ff) / sr
    return (np.sin(ph) + 0.3 * np.sin(1.5 * ph)) * np.exp(-t / 0.22) * np.minimum(1, t / 0.002)
def noise(sr, dur, seed=0): return np.random.default_rng(seed).standard_normal(int(sr * dur))

def place(buf, sig, start, circ=True):
    i0 = int(start); N = len(buf)
    if circ:
        idx = (np.arange(len(sig)) + i0) % N; np.add.at(buf, idx, sig)
    else:
        e = min(N, i0 + len(sig)); buf[i0:e] += sig[:e - i0]

def master(x, peak=0.89):
    x = x - np.mean(x); x = np.tanh(x / np.max(np.abs(x)) * 1.15) ; return x / np.max(np.abs(x)) * peak

def write_wav(path, x, sr):
    d = (np.clip(x, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(d.tobytes())
def to_mp3(x, sr, name, kbps=64):
    tmp = os.path.join(OUT, '_tmp.wav'); write_wav(tmp, x, sr)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-ac', '1', '-codec:a', 'libmp3lame', '-b:a', str(kbps) + 'k', os.path.join(OUT, name)], check=True); os.remove(tmp)

SR = 32000

# ================= 던전: 어둡고 느린 D단조 =================
def dungeon():
    bpm, bars = 60, 12; beat = 60 / bpm; N = int(SR * bars * 4 * beat); buf = np.zeros(N); pad = np.zeros(N); low = np.zeros(N)
    chords = [['D3','F3','A3','D2'], ['Bb2','D3','F3','Bb1'], ['G2','Bb2','D3','G1'], ['A2','C#3','E3','A1']]
    for i, ch in enumerate(chords):
        st = i * 3 * 4 * beat
        for j, s in enumerate(ch): place(pad, saw_pad(SR, mid(n(s)), 3 * 4 * beat + 2.5, att=2.2, rel=2.4, seed=i * 9 + j) * (0.5 if j == 3 else 0.32), st * SR)
    pad = lp(pad, SR, 700, 2)
    r = np.random.default_rng(7); scale = [n(x) for x in ['D4','E4','F4','G4','A4','Bb4','C#5','D5','E5','F5']]
    pos = 4
    for b in range(bars):
        for q in range(4):
            if r.random() < (0.55 if q in (0, 2) else 0.2):
                pos = int(np.clip(pos + r.choice([-2, -1, -1, 1, 1, 2]), 0, len(scale) - 1))
                v = bell(SR, mid(scale[pos]), 3.5, decay=1.6) * r.uniform(0.18, 0.28)
                place(buf, v, (b * 4 + q) * beat * SR)
    # 낮은 울림 (원형 변조로 반복 이음새 없음)
    t = np.arange(N) / SR; rum = lp(noise(SR, N / SR, 3), SR, 120, 3) * (0.6 + 0.4 * np.sin(TAU * t * 2 / (N / SR)))
    low = rum * 0.25
    dry = pad + buf + low; wet = conv_circ(dry, reverb_ir(SR, 4.5, 2500))
    return master(dry * 0.55 + wet * 0.75)

# ================= 성채: 따뜻한 류트와 피리 =================
def town():
    bpm, bars = 84, 16; beat = 60 / bpm; N = int(SR * bars * 4 * beat); arp = np.zeros(N); pad = np.zeros(N); mel = np.zeros(N)
    prog = [['A2','E3','A3','C4','E4'], ['F2','C3','F3','A3','C4'], ['C3','G3','C4','E4','G4'], ['G2','D3','G3','B3','D4']]
    pat = [0, 2, 3, 4, 3, 2, 1, 3]
    for b in range(bars):
        ch = prog[b % 4]
        for e in range(8):
            s = ch[pat[e]]; place(arp, pluck(SR, mid(n(s)), 1.6, bright=1.8, decay=0.9) * (0.32 if e == 0 else 0.22), (b * 4 + e * 0.5) * beat * SR)
        if b % 1 == 0:
            for j, s in enumerate(ch[:3]): place(pad, saw_pad(SR, mid(n(s)) * 2, 4 * beat + 1.2, att=0.8, rel=1.0, seed=b * 5 + j) * 0.1, b * 4 * beat * SR)
    pad = lp(pad, SR, 1200, 2)
    tune = [('E5',2),('D5',1),('C5',1),('A4',3),(None,1), ('C5',2),('D5',1),('E5',1),('C5',3),(None,1),
            ('G5',2),('E5',1),('D5',1),('C5',2),('D5',2), ('B4',3),(None,1),('D5',2),('G4',2),
            ('E5',2),('D5',1),('C5',1),('A4',3),(None,1), ('F5',2),('E5',1),('D5',1),('C5',2),('A4',2),
            ('G4',1),('C5',1),('E5',2),('D5',2),('B4',2), ('A4',6),(None,2)]
    pos = 4 * 4 * beat  # 2번째 4마디부터 선율
    t0 = pos
    for s, d in tune:
        if s: place(mel, flute(SR, mid(n(s)), d * beat * 0.95) * 0.2, t0 * SR)
        t0 += d * beat
    dry = arp + pad + lp(mel, SR, 4000, 2); wet = conv_circ(dry, reverb_ir(SR, 2.6, 4500, 2))
    return master(dry * 0.75 + wet * 0.45)

# ================= 보스: 빠른 북과 낮은 반복음 =================
def boss():
    bpm, bars = 132, 16; beat = 60 / bpm; N = int(SR * bars * 4 * beat); dr = np.zeros(N); bass = np.zeros(N); st = np.zeros(N); ch = np.zeros(N)
    roots = ['D2', 'D2', 'Bb1', 'C2', 'D2', 'D2', 'Bb1', 'A1']
    ost = [0, 0, 12, 0, 1, 0, 10, 0]
    for b in range(bars):
        R = n(roots[b % 8])
        for e in range(8):
            place(bass, pluck(SR, mid(R + ost[e]), 0.45, bright=1.1, decay=0.25, harm=20) * 0.42, (b * 4 + e * 0.5) * beat * SR)
        for q in range(4):
            if q in (0, 2) or (q == 3 and b % 2): place(dr, kick(SR) * 0.9, (b * 4 + q) * beat * SR)
            if q in (1, 3): sn = hp(noise(SR, 0.25, b * 4 + q), SR, 1200) * np.exp(-np.arange(int(SR * .25)) / SR / 0.06) * 0.35; place(dr, sn, (b * 4 + q) * beat * SR)
        if b % 4 == 3: [place(dr, tom(SR, f) * 0.6, (b * 4 + 2 + k * 0.5) * beat * SR) for k, f in enumerate([180, 140, 110, 85])]
        if b % 2 == 0:
            chord = {n('D2'): ['D3','F3','A3'], n('Bb1'): ['Bb2','D3','F3'], n('C2'): ['C3','E3','G3'], n('A1'): ['A2','C#3','E3']}.get(R, ['D3','F3','A3'])
            for j, s in enumerate(chord):
                place(st, saw_pad(SR, mid(n(s)), 2 * 4 * beat, att=0.03, rel=0.6, seed=b + j) * 0.22, b * 4 * beat * SR)
                place(ch, saw_pad(SR, mid(n(s)) * 2, 2 * 4 * beat + 1, att=0.9, rel=1.0, det=(-0.2, 0.18), seed=b + j + 50) * 0.08, b * 4 * beat * SR)
    bass = lp(bass, SR, 900, 2); st = lp(st, SR, 1800, 2) * (1 - 0.35 * (np.sin(TAU * np.arange(N) / SR * bpm / 60 * 2) > 0)); ch = lp(ch, SR, 2500, 2)
    dry = dr + bass + st + ch; wet = conv_circ(st + ch + dr * 0.3, reverb_ir(SR, 2.0, 3500, 3))
    return master(dry * 0.85 + wet * 0.35)

# ================= 던전 환경음: 물방울과 바람 =================
def ambience():
    L = 32.0; N = int(SR * L); t = np.arange(N) / SR
    w = bp(noise(SR, L, 11), SR, 180, 900); m = 0.45 + 0.3 * np.sin(TAU * t * 3 / L) + 0.2 * np.sin(TAU * t * 7 / L + 1)
    wind = w * m * 0.35
    drips = np.zeros(N); r = np.random.default_rng(5); p = 0.6
    while p < L - 0.2:
        f0 = r.uniform(900, 1800); d = 0.09; tt = np.arange(int(SR * d)) / SR; f = f0 * (1 + 0.9 * tt / d); ph = TAU * np.cumsum(f) / SR
        place(drips, np.sin(ph) * np.exp(-tt / 0.025) * r.uniform(0.25, 0.5), p * SR); p += r.uniform(1.6, 4.2)
    wet = conv_circ(drips, reverb_ir(SR, 3.0, 5000, 4))
    return master(wind + drips * 0.6 + wet * 0.9, 0.7)

to_mp3(dungeon(), SR, 'bgm_dungeon.mp3', 64)
to_mp3(town(), SR, 'bgm_town.mp3', 64)
to_mp3(boss(), SR, 'bgm_boss.mp3', 64)
to_mp3(ambience(), SR, 'amb_dungeon.mp3', 48)

# ================= 효과음 (한 파일에 이어 붙임) =================
S = 24000
def tt(d): return np.arange(int(S * d)) / S
def sweep_noise(d, f0, f1, q=0.5, seed=0):
    x = noise(S, d, seed); y = np.zeros_like(x); seg = 8
    for i in range(seg):
        fc = f0 * (f1 / f0) ** (i / (seg - 1)); band = bp(x, S, fc * (1 - q), fc * (1 + q)); w = np.exp(-((np.arange(len(x)) / len(x) - i / (seg - 1)) ** 2) / 0.02); y += band * w
    return y
def sfx_swing():
    d = 0.24; y = sweep_noise(d, 500, 2600, 0.6, 1); e = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 1.5; return y * e
def sfx_hit():
    d = 0.16; t = tt(d); f = 60 + 90 * np.exp(-t / 0.02); thud = np.sin(TAU * np.cumsum(f) / S) * np.exp(-t / 0.05)
    crack = hp(noise(S, d, 2), S, 2500) * np.exp(-t / 0.012); mid_ = bp(noise(S, d, 3), S, 500, 1400) * np.exp(-t / 0.03)
    return thud * 1.0 + crack * 0.5 + mid_ * 0.8
def sfx_crit():
    d = 0.42; t = tt(d); h = np.concatenate([sfx_hit(), np.zeros(len(t) - len(sfx_hit()))])
    ring = sum(a * np.sin(TAU * f * t) * np.exp(-t / dd) for f, a, dd in [(1380, .5, .2), (2310, .35, .14), (3720, .25, .09), (5100, .12, .06)])
    sub = np.sin(TAU * np.cumsum(45 + 80 * np.exp(-t / 0.04)) / S) * np.exp(-t / 0.12)
    return h * 1.1 + ring * 0.45 + sub * 0.7
def sfx_coin():
    d = 0.32; a = bell(S, mid(91), d, 0.12); b = bell(S, mid(96), d, 0.18); out = a * 0.6; place(out, b * 0.7, 0.06 * S, False); return out
def sfx_pick():
    d = 0.14; t = tt(d); f = 600 * (1 + 1.2 * t / d); return np.sin(TAU * np.cumsum(f) / S) * env_ad(t, 0.004, 0.045) + pluck(S, 880, d, 2, 0.06) * 0.3
def chime(notes, step, d, dec=0.5, vol=0.5):
    out = np.zeros(int(S * d))
    for i, m in enumerate(notes): place(out, bell(S, mid(m), d - i * step, dec) * vol, i * step * S, False)
    return out
def sfx_drop1(): return chime([76, 83], 0.07, 0.5, 0.25)
def sfx_drop2(): return chime([76, 81, 88], 0.07, 0.7, 0.35)
def sfx_drop3():
    d = 1.5; out = chime([72, 76, 79, 84, 88, 91], 0.07, d, 0.7, 0.4); t = tt(d)
    out += np.sin(TAU * np.cumsum(40 + 60 * np.exp(-t / 0.08)) / S) * np.exp(-t / 0.35) * 0.8
    sh = hp(noise(S, d, 9), S, 6000) * np.exp(-t / 0.5) * 0.08; return conv_lin(out + sh, reverb_ir(S, 1.2, 6000, 6))[:len(t)] * 0.8 + out * 0.5
def sfx_drop4():
    d = 2.0; t = tt(d); gong = sum(a * np.sin(TAU * f * t) * np.exp(-t / dd) for f, a, dd in [(65, 1, 1.2), (98, .6, .9), (147, .4, .7), (233, .25, .5), (371, .15, .35)])
    out = gong * 0.6 + chime([67, 70, 74, 79, 82, 86, 91], 0.09, d, 0.8, 0.32)
    return conv_lin(out, reverb_ir(S, 1.6, 5000, 7))[:len(t)] * 0.7 + out * 0.5
def sfx_lvl():
    d = 1.3; out = chime([67, 71, 74, 79, 83], 0.085, d, 0.6, 0.42); t = tt(d)
    for i, m in enumerate([67, 71, 74, 79]): place(out, flute(S, mid(m), 0.5) * 0.12, i * 0.085 * S, False)
    out += hp(noise(S, d, 12), S, 7000) * np.exp(-t / 0.4) * 0.05
    return conv_lin(out, reverb_ir(S, 1.0, 6000, 8))[:len(t)] * 0.6 + out * 0.6
def sfx_flip():
    d = 0.06; t = tt(d); return bp(noise(S, d, 13), S, 1500, 4000) * np.exp(-t / 0.008) + np.sin(TAU * 900 * t) * np.exp(-t / 0.01) * 0.5
def sfx_hurt():
    d = 0.2; t = tt(d); f = 130 * (1 - 0.4 * t / d); g = sum(np.sin(TAU * k * np.cumsum(f) / S) / k for k in range(1, 9))
    return lp(g, S, 900, 2) * env_ad(t, 0.005, 0.06) * 0.8 + sfx_hit()[:len(t)] * 0.5 if len(sfx_hit()) >= len(t) else lp(g, S, 900, 2) * env_ad(t, 0.005, 0.06)
def sfx_magic():
    d = 0.42; t = tt(d); f = 1500 * np.exp(-t / 0.2) + 400; fm = np.sin(TAU * np.cumsum(f) / S + 2 * np.sin(TAU * 7 * f * t / 1000)) * env_ad(t, 0.01, 0.15)
    sp = hp(noise(S, d, 14), S, 5000) * env_ad(t, 0.02, 0.12) * 0.3
    return conv_lin(fm * 0.5 + sp, reverb_ir(S, 0.6, 7000, 9))[:len(t)] * 0.6 + fm * 0.4
def sfx_boom():
    d = 0.8; t = tt(d); nz = lp(noise(S, d, 15), S, 600, 2) * env_ad(t, 0.004, 0.18)
    sub = np.sin(TAU * np.cumsum(38 + 90 * np.exp(-t / 0.06)) / S) * env_ad(t, 0.002, 0.25)
    return nz * 1.2 + sub * 1.0
def sfx_hatch(): return sfx_drop3() * 0.9
def sfx_fail():
    d = 0.55; out = np.zeros(int(S * d)); place(out, pluck(S, mid(57), 0.4, 1.2, 0.3) * 0.6, 0, False); place(out, pluck(S, mid(52), 0.4, 1.2, 0.35) * 0.6, 0.16 * S, False); return lp(out, S, 1500, 2)
def sfx_kill():
    d = 0.22; t = tt(d); return lp(noise(S, d, 16), S, 900, 2) * env_ad(t, 0.004, 0.05) * 0.9 + np.sin(TAU * np.cumsum(90 - 40 * t / d) / S) * env_ad(t, 0.003, 0.06) * 0.6
def sfx_land():
    d = 0.08; t = tt(d); return bp(noise(S, d, 17), S, 800, 3000) * np.exp(-t / 0.012) * 0.6
def sfx_bow():
    d = 0.2; t = tt(d); tw = sum(np.sin(TAU * 220 * k * t) * np.exp(-t / (0.05 / k)) / k for k in range(1, 6))
    return tw * 0.5 + sweep_noise(d, 2000, 900, 0.5, 18) * np.exp(-t / 0.08) * 0.6

SFX = [('hit', sfx_hit), ('crit', sfx_crit), ('swing', sfx_swing), ('coin', sfx_coin), ('pick', sfx_pick), ('drop1', sfx_drop1), ('drop2', sfx_drop2),
       ('drop3', sfx_drop3), ('drop4', sfx_drop4), ('lvl', sfx_lvl), ('flip', sfx_flip), ('hurt', sfx_hurt), ('magic', sfx_magic), ('boom', sfx_boom),
       ('hatch', sfx_hatch), ('fail', sfx_fail), ('kill', sfx_kill), ('land', sfx_land), ('bow', sfx_bow)]
parts, meta, pos = [], {}, 0
gap = np.zeros(int(S * 0.08))
for k, fn in SFX:
    x = fn(); x = x - np.mean(x); x = x / (np.max(np.abs(x)) + 1e-9) * 0.9
    fade = min(len(x), int(S * 0.01)); x[-fade:] *= np.linspace(1, 0, fade)
    meta[k] = [round(pos / S, 4), round(len(x) / S, 4)]; parts += [x, gap]; pos += len(x) + len(gap)
write_wav(os.path.join(OUT, 'sfx.wav'), np.concatenate(parts), S)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'sfx.wav'), '-ac', '1', '-codec:a', 'libmp3lame', '-b:a', '64k', os.path.join(OUT, 'sfx.mp3')], check=True); os.remove(os.path.join(OUT, 'sfx.wav'))   # 게임은 sfx.mp3를 씀
json.dump(meta, open(os.path.join(OUT, '_sfx_meta.json'), 'w'))
print(json.dumps(meta))
