# 루미에르 효과음 2판 (1214-13): 여러 겹으로 쌓아 만든 합성음 (외부 음원 없음)
import numpy as np, subprocess, sys, os, json, wave
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
TAU = 2*np.pi; S = 32000
R = np.random.default_rng(7)
def tt(d): return np.arange(int(S*d))/S
def nz(d, seed): return np.random.default_rng(seed).standard_normal(int(S*d))
def sf(x, fn):
    N = len(x); P = 1 << int(np.ceil(np.log2(N*2))); X = np.fft.rfft(x, P); f = np.fft.rfftfreq(P, 1/S); return np.fft.irfft(X*fn(f), P)[:N]
def lp(x, fc, o=2): return sf(x, lambda f: 1/np.sqrt(1+(f/fc)**(2*o)))
def hp(x, fc, o=2): return sf(x, lambda f: 1-1/np.sqrt(1+(np.maximum(f,1e-9)/fc)**(2*o)))
def bp(x, lo, hi, o=2): return hp(lp(x, hi, o), lo, o)
def res(x, fc, q):  # 공진 (가우스 봉우리)
    return sf(x, lambda f: np.exp(-((f-fc)/(fc/q))**2))
def tvf(x, fc_of_t, kind='lp', seg=24):   # 시간에 따라 바뀌는 필터 (조각 겹치기)
    N = len(x); y = np.zeros(N); L = N//seg + 1; win = np.hanning(2*L)
    for i in range(seg+1):
        c = i*L; a, b = max(0, c-L), min(N, c+L)
        if a >= b: continue
        fc = fc_of_t(c/S); part = (lp(x, fc) if kind == 'lp' else res(x, fc, 2.5))[a:b]
        w = win[(a-(c-L)):(b-(c-L))]; y[a:b] += part*w
    return y
def env(t, a, d): return np.minimum(1, t/max(a,1e-4))*np.exp(-t/d)
def osc(f, t): return np.sin(TAU*np.cumsum(f*np.ones_like(t))/S)
def metal(t, f0, ratios, amps, decs):
    return sum(a*np.sin(TAU*f0*r*t + i)*np.exp(-t/dd) for i, (r, a, dd) in enumerate(zip(ratios, amps, decs)))
def bell(t, f, dec):
    return sum(a*np.sin(TAU*f*r*t)*np.exp(-t/(dec*d)) for r, a, d in [(1,1,1),(2.0,.5,.7),(2.76,.35,.5),(5.4,.2,.3),(8.93,.1,.18)])*np.minimum(1, t/0.002)
def ir(secs, tone=5000, seed=1, pre=0.01):
    r = np.random.default_rng(seed); L = int(S*secs); t = np.arange(L)/S
    h = r.standard_normal(L)*np.exp(-t*6.9/secs); h = lp(h, tone); h[:int(S*pre)] = 0
    return h/np.sqrt(np.sum(h**2))
def verb(x, secs, mix, tone=5000, seed=1):
    N = len(x); y = np.fft.irfft(np.fft.rfft(x, N*2)*np.fft.rfft(ir(secs, tone, seed), N*2), N*2)[:N]
    return x + y*mix*np.max(np.abs(x))/(np.max(np.abs(y))+1e-9)
def pad(x, d): return np.concatenate([x, np.zeros(max(0, int(S*d)-len(x)))])[:int(S*d)]
def at(out, sig, sec):
    i = int(sec*S); e = min(len(out), i+len(sig)); out[i:e] += sig[:e-i]; return out
def sat(x, k=1.5): return np.tanh(x*k)/np.tanh(k)
def nrm(x): return x/(np.max(np.abs(x))+1e-9)
def mid(m): return 440*2**((m-69)/12)

def whoosh(d, f0, f1, seed, q=2.2):
    t = tt(d); x = nz(d, seed); peak = 0.55
    fcs = lambda s: f0*(f1/f0)**np.clip(s/d, 0, 1)
    y = tvf(x, fcs, 'res'); e = np.where(t < d*peak, (t/(d*peak))**2, np.exp(-(t-d*peak)/(d*0.16)))
    return nrm(y*e)

def s_hit():   # 둔탁하게 '퍽': 짧은 딸깍 + 몸통 쿵 + 살 부딪는 소리 + 작은 방울림
    d = 0.2; t = tt(d)
    click = hp(nz(d, 2), 3000)*np.exp(-t/0.0025)
    thump = osc(70+160*np.exp(-t/0.012), t)*env(t, 0.001, 0.045)
    smack = res(nz(d, 3), 900, 1.6)*env(t, 0.001, 0.028)
    crunch = bp(nz(d, 4), 1800, 4500)*env(t, 0.0015, 0.014)
    x = click*0.35 + thump*1.0 + nrm(smack)*0.85 + nrm(crunch)*0.4
    return verb(sat(nrm(x), 2.0), 0.25, 0.12, 3500, 11)
def s_crit():  # 묵직한 타격 + 칼날 쨍 + 바닥 울림
    d = 0.6; t = tt(d)
    hit = pad(s_hit(), d)*1.1
    sub = osc(38+120*np.exp(-t/0.03), t)*env(t, 0.001, 0.16)
    shing = metal(t, 1240, [1, 2.71, 4.13, 5.62, 7.9], [1, .7, .5, .35, .2], [.22, .16, .11, .08, .05])
    shimmer = hp(nz(d, 21), 6000)*env(t, 0.004, 0.09)
    x = hit + sub*0.9 + shing*0.28 + shimmer*0.18
    return verb(sat(nrm(x), 1.8), 0.6, 0.22, 4500, 12)
def s_swing():  # 칼바람 '휙'
    d = 0.24; x = whoosh(d, 450, 2400, 5)
    t = tt(d); air = hp(nz(d, 6), 5000)*np.sin(np.pi*np.clip(t/d, 0, 1))**2*0.12
    return x + air
def s_coin():   # 동전 두 개가 '짤랑'
    d = 0.42; t = tt(d); out = np.zeros(len(t))
    for k, (f, s) in enumerate([(2450, 0), (2890, 0.055), (2620, 0.11)]):
        tk = tt(d - s); c = metal(tk, f, [1, 1.52, 2.35, 3.1], [1, .6, .45, .25], [.09, .07, .05, .035]) + hp(nz(d-s, 30+k), 4000)*np.exp(-tk/0.003)*0.6
        at(out, c*(1 - k*0.22), s)
    return verb(out, 0.3, 0.15, 7000, 13)
def s_pick():   # 가볍게 '톡' 하고 주머니에 넣는 소리
    d = 0.18; t = tt(d)
    pop = osc(420*(1+1.4*t/d), t)*env(t, 0.002, 0.035)
    clink = metal(t, 1900, [1, 2.4], [1, .4], [.05, .03])*0.35
    rustle = bp(nz(d, 31), 1500, 6000)*env(t, 0.01, 0.04)*0.25
    return pop + clink + rustle
def chime(notes, step, d, dec, vol=0.5, sparkle=0.0, seed=40):
    out = np.zeros(int(S*d))
    for i, m in enumerate(notes):
        tk = tt(d - i*step); at(out, (bell(tk, mid(m), dec) + 0.35*bell(tk, mid(m)*2.003, dec*0.6))*vol, i*step)
    if sparkle:
        t = tt(d); sp = hp(nz(d, seed), 7000)*np.exp(-t/(d*0.4))
        tw = (np.random.default_rng(seed).random(len(t)) < 0.0012).astype(float); tw = res(tw, 9000, 3)*4
        out += (sp*0.5 + tw)*sparkle
    return out
def s_drop1(): return verb(chime([76, 83], 0.06, 0.5, 0.22, sparkle=0.05), 0.4, 0.15, 6000, 14)
def s_drop2(): return verb(chime([76, 81, 88], 0.06, 0.75, 0.32, sparkle=0.08), 0.6, 0.2, 6000, 15)
def s_drop3():  # 전설: 쿵 + 반짝이는 올림 화음
    d = 1.6; t = tt(d); out = chime([72, 76, 79, 84, 88, 91], 0.065, d, 0.65, 0.42, 0.12)
    out += osc(42+70*np.exp(-t/0.06), t)*env(t, 0.002, 0.35)*0.9
    swell = lp(nz(d, 16), 2500)*np.exp(-((t-0.25)/0.18)**2)*0.15
    return verb(out + swell, 1.3, 0.35, 6000, 16)
def s_drop4():  # 신화 이상: 징 + 합창 같은 화음 + 긴 울림
    d = 2.2; t = tt(d)
    gong = metal(t, 62, [1, 1.47, 2.09, 2.56, 3.48, 4.9], [1, .7, .5, .4, .3, .2], [1.3, 1.0, .8, .6, .45, .3])*np.minimum(1, t/0.004)
    choir = sum(np.sin(TAU*mid(m)*k*t + k)*(0.5/k) for m in [55, 62, 67, 71, 74] for k in (1, 2, 3))*np.minimum(1, t/0.35)*np.exp(-np.maximum(0, t-0.6)/0.7)
    out = gong*0.55 + lp(choir, 2500)*0.06 + chime([67, 71, 74, 79, 83, 86, 91], 0.08, d, 0.8, 0.3, 0.15)
    return verb(sat(nrm(out), 1.3), 1.8, 0.45, 5000, 17)
def brass(t, f, dur, bright=1.0):
    e = np.minimum(1, t/0.03)*np.clip((dur - t)/0.12, 0, 1)
    raw = sum(np.sin(TAU*f*k*t + 0.3*k)/k for k in range(1, 18) if f*k < S/2.2)
    return tvf(raw*e, lambda s: 800 + 3200*bright*np.exp(-s/0.25), 'lp', 12)
def s_lvl():   # 레벨 업: 금관 팡파르 + 마지막 화음 + 반짝임
    d = 1.5; out = np.zeros(int(S*d))
    for i, m in enumerate([67, 72, 76]): at(out, brass(tt(0.16), mid(m), 0.16)*0.45, i*0.09)
    for m in [79, 72, 64]: at(out, brass(tt(0.9), mid(m), 0.9, 0.8)*0.32, 0.27)
    at(out, chime([84, 88, 91, 96], 0.05, 1.2, 0.5, 0.25, 0.14, 41), 0.27)
    t = tt(d); out += osc(55+40*np.exp(-t/0.05), t)*env(np.maximum(t-0.27, 0), 0.002, 0.2)*(t > 0.27)*0.5
    return verb(out, 1.2, 0.35, 6500, 18)
def s_flip():   # 종이/창 넘김 '착'
    d = 0.07; t = tt(d); return bp(nz(d, 19), 1500, 5000)*env(t, 0.002, 0.012) + osc(1100, t)*env(t, 0.001, 0.008)*0.3
def s_hurt():   # 내가 맞을 때: 둔하고 낮은 '윽' 느낌
    d = 0.24; t = tt(d)
    thud = osc(55+110*np.exp(-t/0.02), t)*env(t, 0.001, 0.07)
    f = 170*(1 - 0.35*t/d); vox = lp(sum(np.sin(TAU*k*np.cumsum(f)/S)/k for k in range(1, 10)), 1100)*env(t, 0.01, 0.06)
    grit = bp(nz(d, 22), 300, 1500)*env(t, 0.002, 0.03)
    return verb(sat(nrm(thud*1.0 + nrm(vox)*0.45 + nrm(grit)*0.6), 1.8), 0.2, 0.1, 3000, 19)
def s_magic():  # 마법 시전: 빨려드는 바람 + 오르는 반짝 화음 + 꼬리
    d = 0.6; t = tt(d)
    suck = whoosh(d*0.7, 700, 3200, 23)*0.5; suck = pad(suck, d)
    f = 520*2**(1.6*np.clip(t/0.3, 0, 1)); fm = np.sin(TAU*np.cumsum(f)/S + 1.8*np.sin(TAU*np.cumsum(f*1.5)/S))*env(t, 0.03, 0.18)
    sp = chime([84, 88, 91], 0.05, d, 0.18, 0.25, 0.25, 42)
    return verb(suck + fm*0.35 + sp*0.7, 0.8, 0.4, 7000, 20)
def s_boom():   # 폭발: 터지는 소리 + 낮은 울림 + 파편
    d = 1.0; t = tt(d)
    burst = tvf(nz(d, 24), lambda s: 200 + 5000*np.exp(-s/0.05), 'lp', 20)*env(t, 0.002, 0.22)
    sub = osc(32+110*np.exp(-t/0.05), t)*env(t, 0.002, 0.3)
    crack = hp(nz(d, 25), 2500)*np.exp(-t/0.01)*0.7
    deb = (np.random.default_rng(26).random(len(t)) < 0.0018)*np.exp(-t/0.35); deb = res(deb.astype(float), 2600, 1.2)*5
    return verb(sat(nrm(nrm(burst)*1.0 + sub*1.1 + crack*0.35 + deb*0.25), 2.2), 1.0, 0.3, 2500, 21)
def s_hatch():  # 알 깨짐: 껍질 '딱' 두 번 + 탄생 화음
    d = 1.7; out = np.zeros(int(S*d))
    for s, f in [(0, 1700), (0.18, 2100)]:
        tk = tt(0.08); at(out, (bp(nz(0.08, 27+int(s*10)), 1200, 6000)*np.exp(-tk/0.006) + metal(tk, f, [1, 2.3], [1, .4], [.02, .015])*0.4)*0.8, s)
    at(out, chime([72, 76, 79, 84, 88, 91, 96], 0.07, 1.35, 0.7, 0.38, 0.15, 43), 0.34)
    return verb(out, 1.3, 0.35, 6000, 22)
def s_fail():   # 실패: 처지는 두 음 + 탁한 끝
    d = 0.6; out = np.zeros(int(S*d))
    for i, m in enumerate([57, 52]):
        tk = tt(0.42); f = mid(m)*(1 - 0.03*tk/0.42); x = lp(sum(np.sin(TAU*k*np.cumsum(f)/S)/k**1.3 for k in range(1, 8)), 1400)*env(tk, 0.005, 0.16)
        at(out, x*0.6, i*0.17)
    return verb(out, 0.4, 0.15, 3000, 23)
def s_kill():   # 몹 쓰러짐: 털썩 + 짧은 뼈 덜그럭
    d = 0.32; t = tt(d)
    flop = lp(nz(d, 28), 700)*env(t, 0.004, 0.06)
    low = osc(80-35*t/d, t)*env(t, 0.003, 0.08)
    rat = np.zeros(len(t))
    for k, s in enumerate([0.05, 0.09, 0.125, 0.15]):
        tk = tt(0.03); at(rat, metal(tk, 900+k*230, [1, 2.2, 3.7], [1, .5, .3], [.012, .008, .005])*(0.7 - k*0.12), s)
    return nrm(flop)*0.9 + low*0.6 + rat*0.45
def s_land():   # 발밑 착지 '탁'
    d = 0.09; t = tt(d); return bp(nz(d, 29), 600, 2500)*np.exp(-t/0.014)*0.7 + osc(110, t)*env(t, 0.001, 0.02)*0.4
def s_bow():    # 활: 시위 '팅' + 화살 '슉'
    d = 0.32; t = tt(d)
    f = 196*(1 + 0.08*np.exp(-t/0.02)); tw = sum(np.sin(TAU*k*np.cumsum(f)/S)/k for k in range(1, 7))*env(t, 0.001, 0.06)
    snap = hp(nz(d, 33), 2500)*np.exp(-t/0.004)
    whiz = pad(np.zeros(int(S*0.04)), 0); wz = whoosh(0.22, 3200, 1400, 34)*0.55; out = tw*0.55 + snap*0.4; at(out, wz, 0.03)
    return out

SFX = [('hit', s_hit), ('crit', s_crit), ('swing', s_swing), ('coin', s_coin), ('pick', s_pick), ('drop1', s_drop1), ('drop2', s_drop2),
       ('drop3', s_drop3), ('drop4', s_drop4), ('lvl', s_lvl), ('flip', s_flip), ('hurt', s_hurt), ('magic', s_magic), ('boom', s_boom),
       ('hatch', s_hatch), ('fail', s_fail), ('kill', s_kill), ('land', s_land), ('bow', s_bow)]
def write_wav(path, x):
    d = (np.clip(x, -1, 1)*32767).astype('<i2')
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(S); w.writeframes(d.tobytes())
parts, meta, pos = [], {}, 0; gap = np.zeros(int(S*0.08))
for k, fn in SFX:
    x = fn(); x = x - np.mean(x); x = nrm(x)*0.92
    nzt = np.where(np.abs(x) > 0.002)[0]; x = x[:nzt[-1]+1] if len(nzt) else x
    fade = min(len(x), int(S*0.012)); x[-fade:] *= np.linspace(1, 0, fade); x[:16] *= np.linspace(0, 1, 16)
    meta[k] = [round(pos/S, 4), round(len(x)/S, 4)]; parts += [x, gap]; pos += len(x)+len(gap)
    write_wav(os.path.join(OUT, '_one_' + k + '.wav'), x)
write_wav(os.path.join(OUT, 'sfx.wav'), np.concatenate(parts))
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(OUT, 'sfx.wav'), '-ac', '1', '-codec:a', 'libmp3lame', '-b:a', '96k', os.path.join(OUT, 'sfx.mp3')], check=True)
json.dump(meta, open(os.path.join(OUT, '_sfx_meta.json'), 'w')); print(json.dumps(meta))
