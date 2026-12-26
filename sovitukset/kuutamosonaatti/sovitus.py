#!/usr/bin/env python3
"""Beethoven: Kuutamosonaatti op. 27 nro 2 (sonata14-N.krn, Craig Sapp) -> MIDI midisidiouksen flyygelille.

    sovitus.py KERN-KANSIO ULOSKANSIO"""
import os, random, re, struct, sys
from bisect import bisect_right
from fractions import Fraction as Fr

PPQ = 960
STEP = dict(c=0, d=2, e=4, f=5, g=7, a=9, b=11)


def dur(tok):
    m = re.search(r"(\d+)(?:%(\d+))?(\.*)", tok)
    n = int(m[1])
    d = Fr(4 * int(m[2] or 1), n) if n else Fr(8)
    return d * (2 - Fr(1, 2 ** len(m[3])))


def pitch(tok):
    m = re.search(r"([a-g]+|[A-G]+)([#\-]*)", tok)
    s = m[1]
    o = 4 + len(s) - 1 if s.islower() else 4 - len(s)
    return 12 * (o + 1) + STEP[s[0].lower()] + m[2].count("#") - m[2].count("-")


def rows(path):
    """Rivit osioittain, kertaukset *>[...]-listan mukaan."""
    lab, sec, order, head = None, {}, None, []
    for l in open(path, encoding="utf-8").read().split("\n"):
        c = l.split("\t")
        if c[0].startswith("*>["):
            order = c[0][3:-1].split(",")
        elif c[0].startswith("*>norep"):
            pass
        elif c[0].startswith("*>"):
            lab = c[0][2:]
            sec[lab] = []
        elif lab is None:
            head.append(c)
        else:
            sec[lab].append(c)
    return [("", head)] if order is None else [("", head)] + [(k, sec[k]) for k in order]


def read(path):
    """[(alku, kesto, sävel, käsi, ääni, merkit)], [(aika, dyn)], tahtiviivat {(kierros, nro): aika}, varoitukset"""
    notes, dyn, bars, warn, tied = [], [], [], [], {}
    spines = None                      # [käsi, äänen nro kädessä, vapautumisaika]
    now, last, grace = Fr(0), None, []
    for lab, block in rows(path):
        for c in block:
            if not c[0] or c[0].startswith("!"):
                continue
            if c[0].startswith("**"):
                spines = [["L", Fr(0)], ["R", Fr(0)], ["D", Fr(0)]]
                continue
            if c[0].startswith("*"):
                if any(x in ("*^", "*v", "*-") for x in c):
                    new, i = [], 0
                    while i < len(c):
                        if c[i] == "*^":
                            new += [list(spines[i]), list(spines[i])]
                        elif c[i] == "*v":
                            j = i
                            while j + 1 < len(c) and c[j + 1] == "*v" and spines[j + 1][0] == spines[i][0]:
                                j += 1
                            new.append([spines[i][0], max(s[1] for s in spines[i:j + 1])])
                            i = j
                        elif c[i] != "*-":
                            new.append(spines[i])
                        i += 1
                    if new:
                        spines = new
                continue
            assert len(c) == len(spines), (path, c, spines)
            hands = [s for s in spines if s[0] != "D"]
            if c[0].startswith("="):
                now = max(s[1] for s in hands)
                for s in hands:
                    s[1] = now
                n = re.sub(r"\D", "", c[0])
                bars.append((now, int(n) if n else None, lab))
                continue
            isgrace = any("q" in x for x in c[:-1])
            if not isgrace:
                t = min(s[1] for s in hands)
                now = t
            for i, (s, x) in enumerate(zip(spines, c)):
                if x == ".":
                    continue
                if s[0] == "D":
                    dyn.append((now, x))
                    continue
                same = [k for k, q in enumerate(spines) if q[0] == s[0]]
                voice = (same.index(i), len(same))
                toks = x.split(" ")
                if isgrace:
                    if "q" in x:
                        grace += [(i, pitch(k), s[0], voice) for k in toks if "r" not in k]
                    continue
                if s[1] != now:
                    warn.append((bars[-1] if bars else 0, i, x, float(s[1] - now)))
                d = dur(toks[0])
                s[1] = now + d
                gs = [g for g in grace if g[0] == i]
                grace = [g for g in grace if g[0] != i]
                for k, g in enumerate(gs):
                    notes.append(dict(t=now, d=Fr(1, 8), p=g[1], h=g[2], v=voice, m="q", g=len(gs) - k, sec=lab))
                for k in toks:
                    if "r" in k:
                        continue
                    p, dd = pitch(k), dur(k) if re.search(r"\d", k) else d
                    key = (s[0], p)
                    if ("_" in k or "]" in k) and key in tied:
                        tied[key]["d"] = now + dd - tied[key]["t"]
                        tied[key]["m"] += k
                        if "]" in k:
                            del tied[key]
                        continue
                    n = dict(t=now, d=dd, p=p, h=s[0], v=voice, m=k, g=0, sec=lab, top=False, chord=len(toks))
                    notes.append(n)
                    if "[" in k:
                        tied[key] = n
    return notes, dyn, bars, warn


# ---- dynamiikka -------------------------------------------------------------------------
LEVEL = dict(pp=46, p=58, mp=66, mf=76, f=90, ff=106)


def dynamics(dyn, start, end, peak):
    """Palauttaa funktion aika -> perusvoima ja joukon sf-hetkiä."""
    pts, sf, cur, hp = [(Fr(0), start)], set(), start, None
    for t, x in dyn:
        for k in x.split(" "):
            if k in ("[", "]", "]]") or k in LEVEL or k in ("fp", "sf"):
                if hp and k != "sf":
                    t0, sign, v0 = hp
                    goal = min(112, v0 + peak) if sign > 0 else max(40, v0 - peak)
                    pts += [(t0, v0), (t, goal)]
                    cur, hp = goal, None
            if k in LEVEL:
                cur = LEVEL[k]
                pts.append((t, cur))
            elif k == "fp":
                sf.add(t)
                cur = LEVEL["p"]
                pts.append((t, cur))
            elif k == "sf":
                sf.add(t)
            elif k in "<>" and k:
                hp = (t, 1 if k == "<" else -1, cur)
    ts = [p[0] for p in pts]

    def f(t):
        i = bisect_right(ts, t) - 1
        if i + 1 < len(pts) and pts[i + 1][1] != pts[i][1] and (pts[i], pts[i + 1]) in ramps:
            a, b = pts[i], pts[i + 1]
            return a[1] + (b[1] - a[1]) * float((t - a[0]) / (b[0] - a[0]))
        return pts[i][1]
    ramps = set()
    cur, hp = start, None
    for i in range(len(pts) - 1):          # rampit: peräkkäinen pari, jonka alku on kiilan alku
        if any(t == pts[i][0] and ("<" in x or ">" in x) for t, x in dyn) and pts[i + 1][0] > pts[i][0]:
            ramps.add((pts[i], pts[i + 1]))
    return f, sf


# ---- osien tulkinta ---------------------------------------------------------------------
def perform(path, movement):
    notes, dyn, bars, warn = read(path)
    end = max(n["t"] + n["d"] for n in notes)
    at = {}
    for t, n, lab in bars:
        at.setdefault((lab, n), t)
        at.setdefault(n, t)
    rng = random.Random(27)
    level, sf = dynamics(dyn, {1: 46, 2: 58, 3: 58}[movement], end, {1: 14, 2: 14, 3: 26}[movement])
    # tempo: (aika, iskua minuutissa); hidastukset neljäsosan välein
    tempo = [(Fr(0), {1: 54, 2: 176, 3: 156}[movement])]

    def rit(a, b, frm, to, after=None):
        k = max(1, int((b - a) * 2))
        for i in range(k):
            tempo.append((a + (b - a) * i / k, frm + (to - frm) * (i + 1) / k))
        if after:
            tempo.append((b, after))
    if movement == 1:
        rit(end - 12, end, 53, 36)
        for m in (5, 23, 42):              # laulu alkaa, paluu, kertaus: pieni hengitys
            if m in at:
                rit(at[m] - 2, at[m], 52, 46, 54)
    if movement == 2:
        rit(end - 6, end, 165, 125)
    if movement == 3:
        fer = {}
        for n in notes:
            if ";" in n["m"]:
                fer[n["t"]] = max(fer.get(n["t"], 0), n["d"])
        a189 = at[189]
        for t, d in sorted(fer.items()):
            if t < at[186]:
                tempo += [(t, 156 / 1.8), (t + d, 156)]
        t188 = at[188]
        tempo += [(t188, 84)]
        rit(t188 + 4, t188 + 10, 84, 108)
        rit(t188 + 10, a189, 100, 52)
        tempo += [(a189, 58), (a189 + 6, 50), (at[191], 156)]
        rit(end - 11, end - 8, 156, 140)
    tempo.sort(key=lambda x: x[0])
    # korkein ääni kädessä kullakin hetkellä
    tops = {}
    for n in notes:
        if n["g"] == 0 and n["h"] == "R":
            tops[n["t"]] = max(tops.get(n["t"], 0), n["p"])
    out = []
    for n in notes:
        t, d, m = n["t"], n["d"], n["m"]
        v = level(t)
        if movement == 1:
            split = n["v"][1] > 1
            if n["h"] == "R" and split and n["v"][0] == 1 and "12" not in m:
                v += 22                       # laulu ylimpänä
            elif n["h"] == "R":
                v += -3 if (t * 3) % 3 else 0
            if t >= end - 8:                 # kaksi viimeistä sointua pianissimo
                v -= 12
        else:
            if n["h"] == "R" and n["p"] == tops.get(t):
                v += 9
            elif n["h"] == "L":
                v += -6 if d < 1 else 0
            if t % 1 == 0:
                v += 3
        if t in sf:
            v += 24 if movement == 3 else 14
        if n["g"]:
            sp = Fr(1, 10) if movement == 3 else Fr(1, 6)
            t, d, v = t - sp * n["g"], sp, v - 6
        gate = d
        if "`" in m:
            gate = d * Fr(4, 10)
        elif "'" in m:
            gate = d * Fr(45, 100)
        v = int(max(18, min(124, v + rng.uniform(-3, 3))))
        if ("T" in m or re.search(r"(?<!\w)?t", m)) and movement == 3:    # trilli yläsivusäveleltä
            up = n["p"] + trill_step(m)
            k = max(4, int(d * (12 if d >= 3 else 8)))
            k -= k % 2
            for i in range(k):
                out.append([t + d * i / k, d / k, up if i % 2 == 0 else n["p"], max(18, v - (10 if i else 0))])
            continue
        out.append([t, gate, n["p"], v])
    # sama sävel päällekkäin: kaksoiskappaleet yhteen, uusi isku katkaisee vanhan
    out.sort(key=lambda x: (x[2], x[0], -x[1]))
    clean = []
    for n in out:
        if clean and clean[-1][2] == n[2]:
            q = clean[-1]
            if n[0] == q[0]:
                q[1], q[3] = max(q[1], n[1]), max(q[3], n[3])
                continue
            if q[0] + q[1] > n[0]:
                n[1] = max(n[1], q[0] + q[1] - n[0])
                q[1] = n[0] - q[0]
        clean.append(list(n))
    # pedaali
    ped = []
    if movement == 1:
        ch = sorted({n["t"] for n in notes if n["h"] == "L"} | {b[0] for b in bars if b[0] < end - 1} | {Fr(0)})
        for i, t in enumerate(ch):
            ped += [(t, 0), (t + Fr(1, 12), 127)]
        ped.append((end, 0))
    if movement == 3:
        for t in sorted(sf):
            if sum(1 for n in notes if n["t"] == t and "`" in n["m"]) >= 3:
                ped += [(t + Fr(1, 32), 127), (t + Fr(9, 10), 0)]
        for a, b, s in ((at[186], at[188], 2), (at[197], at[200], 2), (at[188], at[189], 4)):
            t = a
            while t < b:
                ped += [(t, 0), (t + Fr(1, 16), 127)]
                t += s
            ped.append((b, 0))
        ped += [(at[189] + Fr(1, 8), 127), (at[190], 0), (at[190] + Fr(1, 8), 127), (at[191], 0)]
    return clean, sorted(ped), tempo, end, warn, bars


def trill_step(m):                     # kern: T = koko-, t = puolisävelaskel
    return 2 if "T" in m else 1


def vlq(n):
    q = [n & 127]
    while n > 127:
        n >>= 7
        q.append(n & 127 | 128)
    return bytes(reversed(q))


def midi(notes, ped, tempo, end, name):
    k = lambda t: max(0, round(t * PPQ)) + PPQ // 8       # pieni alkutauko
    ev = [(k(t), 1, b"\xff\x51\x03" + round(60e6 / b).to_bytes(3, "big")) for t, b in tempo]
    ev.append((0, 0, b"\xff\x51\x03" + round(60e6 / tempo[0][1]).to_bytes(3, "big")))
    ev.append((0, 0, b"\xff\x03" + vlq(len(name)) + name.encode()))
    ev.append((0, 0, b"\xc0\x00"))
    for t, v in ped:
        ev.append((k(t), 2, bytes((0xB0, 64, v))))
    for t, d, p, v in notes:
        ev.append((k(t), 4, bytes((0x90, p, v))))
        ev.append((max(k(t) + 10, k(t + d) - 4), 3, bytes((0x80, p, 0))))
    ev.sort(key=lambda e: (e[0], e[1]))
    b, now = b"", 0
    for t, _, m in ev:
        b += vlq(t - now) + m
        now = t
    b += vlq(PPQ * 2) + b"\xff\x2f\x00"
    return b"MThd" + struct.pack(">IHHH", 6, 0, 1, PPQ) + b"MTrk" + struct.pack(">I", len(b)) + b


if __name__ == "__main__":
    src, dst = sys.argv[1:]
    os.makedirs(dst, exist_ok=True)
    for mv in (1, 2, 3):
        notes, ped, tempo, end, warn, bars = perform(os.path.join(src, "sonata14-%d.krn" % mv), mv)
        ln = [(b[1], float(c[0] - b[0])) for b, c in zip(bars, bars[1:]) if c[0] - b[0] != {1: 4, 2: 3, 3: 4}[mv]]
        sec, t, bpm = 0.0, Fr(0), tempo[0][1]
        for a, b in tempo + [(end, 0)]:
            a = min(a, end)
            sec += float(a - t) * 60 / bpm
            t, bpm = a, b or bpm
        print("osa %d: %d nuottia, %d tahtiviivaa, %.0f:%02.0f, varoituksia %d, poikkeavat tahdit %s, voimat %d–%d, alue %d–%d" % (
            mv, len(notes), len(bars), sec // 60, sec % 60, len(warn), ln, min(n[3] for n in notes), max(n[3] for n in notes),
            min(n[2] for n in notes), max(n[2] for n in notes)), warn[:4])
        name = "Kuutamosonaatti %d" % mv
        with open(os.path.join(dst, "kuutamo-%d.mid" % mv), "wb") as f:
            f.write(midi(notes, ped, tempo, end, name))
        with open(os.path.join(dst, "kuutamo-%d.mid.cfg" % mv), "w") as f:
            f.write("# GM-pankin flyygeli (kielisynteesi); ei omia soitinasetuksia\n[song]\nbank = gm\nreverb = %s\nroom = 0.75\n"
                    % {1: .22, 2: .15, 3: .15}[mv])
