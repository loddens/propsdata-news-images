"""UEFA association coefficient simulation (2026/27 season, ranking 2027).
Inputs: uefa_data.csv (official UEFA table, comp.uefa.com), fixtures.json (club-model CL/EL/ECL fixtures, results,
sweep p_home/p_draw/p_away for remaining league-phase matches), teams.json (team_id -> [country code, name]).
Rules (Annex D): 2/1 points per match in league phase and knockout (incl. KO play-offs), league-phase position bonus
(CL 12..6, EL 6..0, ECL 4..0; CL minimum 6 already counted by UEFA), +1.5/1/0.5 per round reached from R16 on
(CL/EL/ECL). Season coefficient = total points incl. bonus / clubs entered.
Knockout: strengths fitted per competition from the sweep probabilities; draw for KO play-offs/R16 approximated
(seeded halves random). Output: sim_out.json with per-country mean season coefficient, top-2 (EPS) probability,
projected five-year rank distribution.
"""
import json, csv, random, math, collections, sys
import numpy as np

N = 20000
random.seed(7); rng = np.random.default_rng(7)
SRC = sys.argv[1] if len(sys.argv) > 1 else "fixtures.json"; OUT = sys.argv[2] if len(sys.argv) > 2 else "sim_out.json"
rows = json.load(open(SRC))
for x in rows:
    for k in ("p_home", "p_draw", "p_away"):
        if x[k] is not None: x[k] = float(x[k])
tm = {int(k): v for k, v in json.load(open("teams.json")).items()}
U = {}
for r in csv.reader(open("uefa_data.csv")):
    U[r[0]] = dict(name=r[1], five=float(r[3]), pts=float(r[6]), clubs=int(r[7]), s2023=float(r[10]))

# dedupe (same pair twice: keep the one with probabilities / result)
seen = {}
for x in rows:
    k = (x["league_id"], x["h"], x["a"])
    if k not in seen or (x["hg"] is not None or x["p_home"] is not None):
        seen[k] = x
rows = [x for x in seen.values() if x["hg"] is not None or x["p_home"] is not None]  # drops a stray past CL fixture without result (AEK–Betis 4 Nov, both teams then have 9 games)

BONUS = {30: [12 - 0.25 * i for i in range(24)] + [6.0] * 12,
         32: [max(0, 6 - 0.25 * i) for i in range(36)],
         34: [4 - 0.25 * i for i in range(9)] + [max(0, 1.875 - 0.125 * i) for i in range(27)]}
ROUND = {30: 1.5, 32: 1.0, 34: 0.5}


def fit(comp):
    fx = [x for x in rows if x["league_id"] == comp and x["p_home"] is not None]  # played matches may keep their pre-match probabilities, so a finished league phase still has strengths
    teams = sorted({t for x in rows if x["league_id"] == comp for t in (x["h"], x["a"])})
    ix = {t: i for i, t in enumerate(teams)}
    A, b = [], []
    for x in fx:
        e = min(max(x["p_home"] + 0.5 * x["p_draw"], 0.02), 0.98)
        row = np.zeros(len(teams) + 1); row[ix[x["h"]]] = 1; row[ix[x["a"]]] = -1; row[-1] = 1
        A.append(row); b.append(math.log(e / (1 - e)))
    A = np.array(A); b = np.array(b)
    lam = 0.3
    R = np.eye(len(teams) + 1) * lam; R[-1, -1] = 0
    sol = np.linalg.solve(A.T @ A + R, A.T @ b)
    return {t: sol[ix[t]] for t in teams}, sol[-1]


def wdl(d):
    e = 1 / (1 + math.exp(-d))
    pd = max(0.08, 0.28 - 0.35 * abs(e - 0.5))
    pw = max(0.0, e - pd / 2)
    return pw, pd


def leg(rh, ra, hfa):
    pw, pd = wdl(rh - ra + hfa)
    u = random.random()
    return (2, 0) if u < pw else (1, 1) if u < pw + pd else (0, 2)


def tie(a, b, r, hfa, add):
    """two legs, a home first? b hosts 2nd leg (higher seed b). returns winner."""
    sa = sb = 0
    for h, aw in ((a, b), (b, a)):
        ph, pa = leg(r[h], r[aw], hfa)
        add[h] += ph; add[aw] += pa
        if h == a: sa += ph; sb += pa
        else: sb += ph; sa += pa
    if sa != sb:
        return a if sa > sb else b
    pa_ = 1 / (1 + math.exp(-(r[a] - r[b])))
    return a if random.random() < pa_ else b


comps = {}
for c in (30, 32, 34):
    r, hfa = fit(c)
    teams = list(r)
    base = collections.Counter(); gd = collections.Counter(); gf = collections.Counter()
    rem = []
    for x in rows:
        if x["league_id"] != c: continue
        if x["hg"] is not None:
            for t, g, o in ((x["h"], x["hg"], x["ag"]), (x["a"], x["ag"], x["hg"])):
                base[t] += 3 if g > o else 1 if g == o else 0; gd[t] += g - o; gf[t] += g
        else:
            rem.append(x)
    comps[c] = dict(r=r, hfa=hfa, teams=teams, base=base, gd=gd, gf=gf, rem=rem)

SNAP = "2026-11-26T21:57"  # UEFA snapshot time (uefa_data.csv); results after it are added here
post = collections.Counter()
for x in rows:
    if x["hg"] is not None and x["kickoff"][:16].replace(" ", "T") > SNAP:
        post[tm[x["h"]][0]] += 2 if x["hg"] > x["ag"] else 1 if x["hg"] == x["ag"] else 0
        post[tm[x["a"]][0]] += 2 if x["ag"] > x["hg"] else 1 if x["hg"] == x["ag"] else 0
for k in post:
    if k in U:
        U[k]["pts"] += post[k]; U[k]["five"] += post[k] / U[k]["clubs"]  # five-year total must include the same results
codes = list(U)
season = {k: [] for k in codes}
top2 = collections.Counter(); rankpos = {k: collections.Counter() for k in codes}
for it in range(N):
    add = collections.Counter()  # coefficient points per team
    for c, d in comps.items():
        tbl = collections.Counter(d["base"])
        for x in d["rem"]:
            u = random.random()
            if u < x["p_home"]:
                tbl[x["h"]] += 3; add[x["h"]] += 2
            elif u < x["p_home"] + x["p_draw"]:
                tbl[x["h"]] += 1; tbl[x["a"]] += 1; add[x["h"]] += 1; add[x["a"]] += 1
            else:
                tbl[x["a"]] += 3; add[x["a"]] += 2
        order = sorted(d["teams"], key=lambda t: (-tbl[t], -d["gd"][t], -d["gf"][t], random.random()))
        for i, t in enumerate(order):
            add[t] += BONUS[c][i] - (6 if c == 30 else 0)
        r = d["r"]; hfa = d["hfa"]
        top8 = order[:8]; s9 = order[8:16]; s17 = order[16:24]
        random.shuffle(s17)
        po = [tie(lo, hi, r, hfa, add) for hi, lo in zip(s9, s17)]
        random.shuffle(po)
        r16 = []
        for hi, lo in zip(top8, po):
            for t in (hi, lo): add[t] += ROUND[c]
            r16.append(tie(lo, hi, r, hfa, add))
        alive = r16
        while len(alive) > 2:
            random.shuffle(alive)
            for t in alive: add[t] += ROUND[c]
            alive = [tie(alive[i], alive[i + 1], r, hfa, add) for i in range(0, len(alive), 2)]
        for t in alive: add[t] += ROUND[c]
        a, b = alive
        ph, pa = leg(r[a], r[b], 0.0)
        add[a] += ph; add[b] += pa
    cpts = collections.Counter()
    for t, v in add.items():
        cpts[tm[t][0]] += v
    vals = {k: (U[k]["pts"] + cpts[k]) / U[k]["clubs"] for k in codes}
    for k in codes: season[k].append(vals[k])
    best = sorted(codes, key=lambda k: -vals[k])
    for k in best[:2]: top2[k] += 1
    five = {k: U[k]["five"] - (U[k]["pts"] / U[k]["clubs"]) + vals[k] for k in codes}
    for i, k in enumerate(sorted(codes, key=lambda k: -five[k])):
        rankpos[k][i + 1] += 1

out = []
for k in codes:
    s = np.array(season[k])
    out.append(dict(code=k, name=U[k]["name"], now=round(U[k]["pts"] / U[k]["clubs"], 3), five_now=round(U[k]["five"], 3), five_mean=round(U[k]["five"] - U[k]["pts"] / U[k]["clubs"] + float(s.mean()), 3), clubs=U[k]["clubs"], added=post[k], mean=round(float(s.mean()), 3),
                    p10=round(float(np.percentile(s, 10)), 3), p90=round(float(np.percentile(s, 90)), 3),
                    eps=round(top2[k] / N, 4),
                    rank_mode=rankpos[k].most_common(1)[0][0],
                    rank_dist={p: round(n / N, 4) for p, n in sorted(rankpos[k].items())}))
out.sort(key=lambda o: -o["mean"])
json.dump(out, open(OUT, "w"), indent=1)
for o in out[:12]:
    print(f'{o["code"]} now {o["now"]:.3f} mean {o["mean"]:.3f} ({o["p10"]:.2f}-{o["p90"]:.2f}) EPS {o["eps"]*100:.1f}%')
