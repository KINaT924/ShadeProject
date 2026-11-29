"""8-bit chiptune SFX + 3 region BGM loops, pure stdlib (wave). 22050 Hz, mono, 16-bit.
Outputs out/audio/SFX_*.wav and out/audio/BGM_{Village,City,Capital}.wav (loop-exact length)."""
import os, math, random, struct, wave

SR = 22050
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "audio")
os.makedirs(DST, exist_ok=True)

def buf(sec): return [0.0] * int(SR * sec)

def osc(kind, ph, duty=0.5):
    ph %= 1.0
    if kind == "sq": return 1.0 if ph < duty else -1.0
    if kind == "tri": return 4 * ph - 1 if ph < 0.5 else 3 - 4 * ph
    return math.sin(2 * math.pi * ph)

def tone(b, t0, dur, f0, f1=None, kind="sq", vol=0.5, duty=0.5, atk=0.004, rel=None, vib=0.0, vibf=8.0):
    # one note/sweep added into buffer b: f0 -> f1 (exponential), linear attack, exponential-ish release
    f1 = f1 or f0; n = int(dur * SR); s0 = int(t0 * SR); ph = 0.0; rel = rel if rel is not None else dur
    for i in range(n):
        if s0 + i >= len(b): break
        t = i / SR; k = i / max(1, n - 1)
        f = f0 * (f1 / f0) ** k * (1 + vib * math.sin(2 * math.pi * vibf * t))
        ph += f / SR
        env = min(1.0, t / atk) if atk else 1.0
        tail = dur - t
        if tail < rel: env *= max(0.0, tail / rel) ** 1.5
        b[s0 + i] += osc(kind, ph, duty) * vol * env

def noise(b, t0, dur, vol=0.5, rate0=SR, rate1=None, seed=1, decay=1.0):
    # sample-and-hold noise; lower rate = darker ("lowpass"), rate sweeps rate0 -> rate1
    rnd = random.Random(seed); rate1 = rate1 or rate0; n = int(dur * SR); s0 = int(t0 * SR); v = 0.0; acc = 1.0
    for i in range(n):
        if s0 + i >= len(b): break
        k = i / max(1, n - 1); acc += (rate0 + (rate1 - rate0) * k) / SR
        if acc >= 1.0: acc -= 1.0; v = rnd.uniform(-1, 1)
        b[s0 + i] += v * vol * (1 - k) ** (1 + 2 * decay)

def save(name, b, peak=0.8):
    m = max(1e-9, max(abs(x) for x in b)); g = peak / m
    with wave.open(os.path.join(DST, name + ".wav"), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(max(-1, min(1, x * g)) * 32767)) for x in b))

N = lambda s: 440 * 2 ** ((s - 69) / 12)      # midi -> Hz

# ---------------- SFX ----------------
def sfx():
    b = buf(0.09); noise(b, 0, 0.06, 0.6, 9000, 2000, 1); tone(b, 0, 0.08, 180, 70, "sq", 0.5); save("SFX_Hit", b)
    b = buf(0.22); noise(b, 0, 0.08, 0.6, 11000, 3000, 2); tone(b, 0, 0.09, 200, 80, "sq", 0.5)
    tone(b, 0.04, 0.16, N(84), N(91), "sq", 0.35, 0.25); save("SFX_Crit", b)
    b = buf(0.4); noise(b, 0, 0.38, 0.7, 6000, 400, 3, 0.6); tone(b, 0, 0.15, 120, 45, "tri", 0.6); save("SFX_Break", b)
    b = buf(0.14); tone(b, 0, 0.05, N(88), kind="sq", vol=0.3, duty=0.25); tone(b, 0.05, 0.09, N(95), kind="sq", vol=0.3, duty=0.25); save("SFX_Soul", b, 0.6)
    b = buf(0.34)
    for i, s in enumerate((72, 76, 79, 84)): tone(b, i * 0.06, 0.1 if i < 3 else 0.16, N(s), kind="sq", vol=0.35, duty=0.25)
    save("SFX_Upgrade", b)
    b = buf(0.18); tone(b, 0, 0.07, N(55), kind="sq", vol=0.4); tone(b, 0.08, 0.1, N(49), kind="sq", vol=0.4); save("SFX_Denied", b, 0.6)
    b = buf(0.04); tone(b, 0, 0.035, 1200, 900, "sq", 0.4, 0.25); save("SFX_Click", b, 0.5)
    b = buf(0.7)
    for i, s in enumerate((67, 72, 76, 79)): tone(b, i * 0.09, 0.12 if i < 3 else 0.4, N(s), kind="sq", vol=0.35, duty=0.5, vib=0.01 if i == 3 else 0)
    for i, s in enumerate((48, 52, 55, 60)): tone(b, i * 0.09, 0.12 if i < 3 else 0.4, N(s), kind="tri", vol=0.4)
    save("SFX_StageClear", b)
    b = buf(1.4); tone(b, 0, 1.0, 150, 1200, "sq", 0.3, 0.5, vib=0.02, vibf=12)
    for i in range(10): tone(b, 0.4 + i * 0.08, 0.2, N(84 + (0, 4, 7, 12)[i % 4]), kind="sq", vol=0.2, duty=0.125)
    tone(b, 1.0, 0.4, N(96), kind="tri", vol=0.4); save("SFX_Rebirth", b)
    b = buf(0.35); tone(b, 0, 0.3, 300, 1300, "sq", 0.35, 0.25); noise(b, 0, 0.25, 0.25, 4000, 12000, 4); save("SFX_Skill", b)
    b = buf(0.7)
    for i, s in enumerate((60, 64, 67, 72, 76, 79, 84)): tone(b, i * 0.05, 0.08 if i < 6 else 0.35, N(s), kind="sq", vol=0.3, duty=0.25)
    for i in range(6): tone(b, 0.35 + i * 0.05, 0.05, N(96 + (i % 2) * 3), kind="tri", vol=0.2)
    save("SFX_Unlock", b)
    b = buf(0.17); tone(b, 0, 0.16, 520, 980, "tri", 0.5, vib=0.04, vibf=30); noise(b, 0, 0.1, 0.12, 8000, 3000, 5); save("SFX_Wisp", b, 0.55)
    b = buf(0.4); rnd = random.Random(9)
    for i in range(6):
        f = rnd.uniform(180, 320); tone(b, i * 0.055, 0.06, f, f * 1.8, "tri", 0.45)
    noise(b, 0, 0.35, 0.15, 1500, 600, 6); save("SFX_Poison", b, 0.6)
    b = buf(0.45); tone(b, 0, 0.42, 1800, 500, "sq", 0.3, 0.5, vib=0.05, vibf=40); tone(b, 0, 0.42, 900, 250, "tri", 0.35)
    noise(b, 0, 0.3, 0.15, 12000, 5000, 7); save("SFX_Moon", b, 0.6)

# ---------------- BGM ----------------
def bgm(name, bpm, root, scale, prog, seed, lead_duty=0.25):
    # 16 bars of 4/4: prog (4 chords, 2 bars each) played twice; lead melody from chord tones, 2nd half varied
    beat = 60 / bpm; bars = 16; total = bars * 4 * beat; b = buf(total); rnd = random.Random(seed)
    def deg(d, octv=0):   # scale degree -> midi
        return root + scale[d % 7] + 12 * (d // 7 + octv)
    motif = [[rnd.choice((0, 2, 4, 4, 7, -1)) for _ in range(8)] for _ in range(4)]   # 8 eighths per chord-bar pair (per chord), -1 = rest
    for bar in range(bars):
        ci = (bar // 2) % 4; chord = prog[ci]; t_bar = bar * 4 * beat
        # bass: root on 1 and 3, fifth on 2 and 4 (triangle)
        for q in range(4):
            note = deg(chord + (4 if q % 2 else 0), -2)
            tone(b, t_bar + q * beat, beat * 0.9, N(note), kind="tri", vol=0.45, rel=beat * 0.3)
        # arpeggio: 16ths of chord tones, thin pulse
        for s in range(16):
            note = deg(chord + (0, 2, 4, 7)[s % 4], 0)
            tone(b, t_bar + s * beat / 4, beat / 4 * 0.8, N(note), kind="sq", vol=0.07, duty=0.125, rel=beat / 8)
        # lead: eighths from motif of this chord, transposed onto chord; second time through moves up a third
        m = motif[ci]; half = bar >= 8
        for e in range(8):
            if bar % 2 == 1 and e >= 6: continue                # breathe at the end of each 2-bar phrase
            d = m[(e + (bar % 2) * 3) % 8]
            if d < 0: continue
            note = deg(chord + d + (2 if half and e % 4 == 0 else 0), 1)
            ln = beat / 2 * (2 if e % 4 == 3 and rnd.random() < 0.4 else 0.85)
            tone(b, t_bar + e * beat / 2, ln, N(note), kind="sq", vol=0.13, duty=lead_duty, rel=ln * 0.5, vib=0.006, vibf=6)
        # drums: kick on 1/3, snare (noise) on 2/4, hats on eighths
        for q in range(4):
            t = t_bar + q * beat
            if q % 2 == 0: tone(b, t, 0.12, 140, 45, "sin", 0.5)
            else: noise(b, t, 0.12, 0.18, 7000, 3000, seed + bar * 4 + q)
            noise(b, t + beat / 2, 0.03, 0.06, 16000, 16000, seed + 99 + bar * 4 + q, 2)
    save(name, b, 0.55)

if __name__ == "__main__":
    sfx()
    MINOR = [0, 2, 3, 5, 7, 8, 10]; DORIAN = [0, 2, 3, 5, 7, 9, 10]; HARM = [0, 2, 3, 5, 7, 8, 11]
    bgm("BGM_Village", 92, 57, MINOR, [0, 5, 2, 6], 1)            # A minor: Am F C G, calm
    bgm("BGM_City", 112, 62, DORIAN, [0, 6, 3, 4], 2, 0.5)        # D dorian: Dm C G Am, busier
    bgm("BGM_Capital", 80, 64, HARM, [0, 5, 3, 4], 3)             # E harmonic minor: Em C Am B, stately
    files = sorted(os.listdir(DST))
    for f in files:
        with wave.open(os.path.join(DST, f)) as w: assert w.getframerate() == SR and w.getnframes() > 0, f
    print("audio ok", len(files), "files")
