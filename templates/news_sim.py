"""news_sim.py – säsongssimulering för PropsData News (scenarier före/efter match).
Följer notes i outright_sweep_league_rules (club-model). Kontrollerad mot svepets pos_final 1 dec 2026 (inom 1 pe i 9 ligor).

Användning:
  python3 news_sim.py input.json > output.json
input.json:
{
  "base":..,"k":..,"home_adv":..,"dispersion":null|tal,"sim_sd":0.08,"sim_drift":0.0286,
  "n_sims":40000,"split":null|[[lo,hi,möten],...],
  "teams":[{"id":..,"name":"..","points":..,"gf":..,"ga":..,"attack":..,"defence":..}, ...],
  "remaining":[[home_id,away_id], ...],          # outright_sweep_matches status='kvar' (grundserien)
  "results":[[home_id,away_id,hg,ag], ...],      # valfritt: spelade efter morgonens körning (tas bort ur remaining)
  "track":[home_id,away_id],                      # valfritt: ger sannolikheter per utfall för den matchen
  "points_dist": true,                            # valfritt: slutpoängsfördelning per lag (lagprofil, "hur många poäng behöver X")
  "ko_pairs": true, "ko_top": 5,                  # valfritt (36-lags ligafas CL/EL/ECL): mest troliga playoff- och åttondelsmöten
  "clinch": {"line": 24, "round": [[h,a],...]},   # valfritt: matematiskt säkrat/utslaget mot gränsen nu och efter omgången
  "cut_by_points": [8, 24],                       # valfritt: per gräns L och slutpoäng v andelen lag med v poäng som når plats <= L
  "damp": 2.5                                     # valfritt (UEFA-ligafasen enligt notes): förväntade mål över 2,5 dämpas
}
Utdata: per lag p_pos (fördelning), p_title, p_top4, p_top6, p_bottom3, exp_rank; och om track: samma per utfall (home/draw/away);
points_dist {lag_id: {poäng: andel}}; ko {playoff, round_of_16}: top (mest troliga möten totalt) och by_team (vanligaste motståndare);
clinch {line, teams: [{secured_now, out_now, p_secure_after_round, p_out_after_round}]}.
"""
import itertools, json, sys
import numpy as np


def play(rng, c, ah, dh, aa, da):
    lh = np.exp(c['base'] + ah - da + c['home_adv'])
    la = np.exp(c['base'] + aa - dh)
    m, s = lh + la, (lh - la) * c['k']
    lh, la = np.maximum((m + s) / 2, 0.03), np.maximum((m - s) / 2, 0.03)
    dp = c.get('damp')   # UEFA-ligafas (uefa.py): förväntade mål över dp dämpas till dp + (x-dp)/2
    if dp:
        lh = np.where(lh > dp, dp + (lh - dp) / 2, lh); la = np.where(la > dp, dp + (la - dp) / 2, la)
    d = c.get('dispersion')
    if d is not None and d < 200:
        lh = lh * rng.gamma(d, 1 / d, size=lh.shape)
        la = la * rng.gamma(d, 1 / d, size=la.shape)
    return rng.poisson(lh), rng.poisson(la)


def run(c, seed=1):
    rng = np.random.default_rng(seed)
    T = c['teams']; n = len(T); N = int(c.get('n_sims', 40000))
    ix = {t['id']: i for i, t in enumerate(T)}
    pts = np.array([t['points'] for t in T], float); gf = np.array([t['gf'] for t in T], float); ga = np.array([t['ga'] for t in T], float)
    att = np.array([t['attack'] for t in T], float); de = np.array([t['defence'] for t in T], float)
    rem = [(ix[h], ix[a]) for h, a in c['remaining']]
    for h, a, hg, ag in c.get('results', []):
        h, a = ix[h], ix[a]
        if (h, a) in rem: rem.remove((h, a))
        gf[h] += hg; ga[h] += ag; gf[a] += ag; ga[a] += hg
        pts[h] += 3 if hg > ag else (1 if hg == ag else 0); pts[a] += 3 if ag > hg else (1 if hg == ag else 0)
    cnt = np.zeros(n)
    for h, a in rem: cnt[h] += 1; cnt[a] += 1
    for lo, hi, mt in (c.get('split') or []): cnt += (hi - lo) * mt
    sig = np.sqrt(c.get('sim_sd', 0.08) ** 2 + (c.get('sim_drift', 0.0286) * np.sqrt(cnt / 3)) ** 2)
    off = rng.normal(0, 1, (N, n)) * sig
    A = att + off / 2; D = de + off / 2
    P = np.tile(pts, (N, 1)); GF = np.tile(gf, (N, 1)); GA = np.tile(ga, (N, 1)); rows = np.arange(N)
    track = tuple(ix[x] for x in c['track']) if c.get('track') else None; tr = None
    cl = c.get('clinch')
    if cl:   # spela omgångens matcher först så att läget efter omgången kan sparas
        rnd = [(ix[h], ix[a]) for h, a in cl.get('round', [])]
        rem = [m for m in rem if m in rnd] + [m for m in rem if m not in rnd]
        n_round = sum(1 for m in rem if m in rnd)
    for k_, (h, a) in enumerate(rem):
        if cl and k_ == n_round: P_round = P.copy()
        hg, ag = play(rng, c, A[:, h], D[:, h], A[:, a], D[:, a])
        if track == (h, a): tr = np.sign(hg - ag)
        P[:, h] += np.where(hg > ag, 3, np.where(hg == ag, 1, 0)); P[:, a] += np.where(ag > hg, 3, np.where(hg == ag, 1, 0))
        GF[:, h] += hg; GA[:, h] += ag; GF[:, a] += ag; GA[:, a] += hg
    if cl:
        if n_round == len(rem): P_round = P.copy()
        res_cl = clinch(cl, T, pts, P_round, rem[n_round:], [m for m in rem[:n_round]], n)
    key = lambda: P * 1e8 + (GF - GA + 5000) * 1e4 + GF + rng.random(P.shape)
    order = np.argsort(-key(), axis=1)
    for lo, hi, mt in (c.get('split') or []):
        grp = order[:, lo - 1:hi]; g = hi - lo + 1
        pairs = list(itertools.permutations(range(g), 2)) if mt == 2 else list(itertools.combinations(range(g), 2)) * max(mt, 1)
        for p, q in pairs:
            if mt != 2:
                flip = rng.random(N) < 0.5
                hi_, ai_ = np.where(flip, grp[:, q], grp[:, p]), np.where(flip, grp[:, p], grp[:, q])
            else:
                hi_, ai_ = grp[:, p], grp[:, q]
            hg, ag = play(rng, c, A[rows, hi_], D[rows, hi_], A[rows, ai_], D[rows, ai_])
            for t_, g1, g2 in ((hi_, hg, ag), (ai_, ag, hg)):
                np.add.at(GF, (rows, t_), g1); np.add.at(GA, (rows, t_), g2)
                np.add.at(P, (rows, t_), np.where(g1 > g2, 3, np.where(g1 == g2, 1, 0)))
        k2 = key()[rows[:, None], grp]
        order[:, lo - 1:hi] = np.take_along_axis(grp, np.argsort(-k2, axis=1), axis=1)
    pos = np.empty_like(order); pos[rows[:, None], order] = np.arange(1, n + 1)

    def summ(mask):
        out = []
        for i, t in enumerate(T):
            p = np.bincount(pos[mask, i], minlength=n + 1)[1:] / max(mask.sum(), 1)
            out.append(dict(id=t['id'], name=t['name'], p_title=round(float(p[0]), 4), p_top4=round(float(p[:4].sum()), 4),
                            p_top6=round(float(p[:6].sum()), 4), p_bottom3=round(float(p[-3:].sum()), 4),
                            exp_rank=round(float((p * np.arange(1, n + 1)).sum()), 2), p_pos=[round(float(x), 5) for x in p]))
        return out
    res = dict(n_sims=N, all=summ(np.ones(N, bool)))
    if c.get('points_dist'):
        res['points_dist'] = {T[i]['id']: {int(v): round(float(k_) / N, 4) for v, k_ in zip(*np.unique(P[:, i], return_counts=True))}
                              for i in range(n)}
    if c.get('cut_by_points'):   # gränsen per poäng: andel simulerade lag med en viss slutpoäng som når plats <= L
        Pf = P.ravel(); res['cut_by_points'] = {}
        for L in c['cut_by_points']:
            inn = (pos <= int(L)).ravel(); d = {}
            for v, k_ in zip(*np.unique(Pf, return_counts=True)):
                if k_ >= N * 0.002:
                    d[int(v)] = dict(p=round(float(inn[Pf == v].mean()), 4), share=round(float(k_) / (N * n), 4))
            res['cut_by_points'][str(L)] = d
    if c.get('ko_pairs') and n >= 24:
        res['ko'] = ko_pairs(rng, c, T, order, A, D, rows, N, int(c.get('ko_top', 5)))
    if cl:
        res['clinch'] = res_cl
    if tr is not None:
        res['by_outcome'] = {k: dict(share=round(float((tr == v).mean()), 4), teams=summ(tr == v)) for k, v in (('home', 1), ('draw', 0), ('away', -1))}
    return res


def clinch(cl, T, pts, P_round, rem_after, rnd, n):
    """Matematiskt säkrat/utslaget mot en gräns (t.ex. topp 24, topp 8, topp 4, plats n-3 = klarar nytt kontrakt).
    Säkrat = även i värsta fall (alla andra tar max poäng, lika poäng räknas emot laget) hamnar laget inom gränsen.
    Utslaget = även om laget tar max poäng räcker det inte (lika poäng räknas till lagets fördel).
    Ger: redan säkrat/utslaget nu, och andel simuleringar där det är säkrat/utslaget efter omgången (cl['round'])."""
    L = int(cl['line'])
    def left(ms):
        c_ = np.zeros(n)
        for h, a in ms: c_[h] += 1; c_[a] += 1
        return c_
    all_left = left(rnd) + left(rem_after); after = left(rem_after)
    def status(pnow, rest):   # pnow: (S, n) eller (n,)
        pnow = np.atleast_2d(pnow); mx = pnow + 3 * rest
        sec = np.array([((mx[:, np.arange(n) != i] >= pnow[:, [i]]).sum(1) <= L - 1) for i in range(n)]).T
        out = np.array([((pnow[:, np.arange(n) != i] > mx[:, [i]]).sum(1) >= L) for i in range(n)]).T
        return sec, out
    s0, o0 = status(pts, all_left)
    s1, o1 = status(P_round, after)
    rows = [dict(id=t['id'], name=t['name'], secured_now=bool(s0[0, i]), out_now=bool(o0[0, i]),
                 p_secure_after_round=round(float(s1[:, i].mean()), 4), p_out_after_round=round(float(o1[:, i].mean()), 4))
            for i, t in enumerate(T)]
    rows.sort(key=lambda r: (-r['secured_now'], -r['p_secure_after_round']))
    return dict(line=L, teams=rows)


def ko_pairs(rng, c, T, order, A, D, rows, N, top=5):
    """UEFA-ligafasens slutspel (CL/EL/ECL från 2024/25).
    Playoff: 9/10 mot 23/24, 11/12 mot 21/22, 13/14 mot 19/20, 15/16 mot 17/18 (lottning inom paren,
    seedade 9–16 har andra mötet hemma; lika efter två möten = 50/50 förlängning/straffar).
    Åttondel: 1/2 mot vinnarna från 15/16–17/18, 3/4 mot 13/14–19/20, 5/6 mot 11/12–21/22,
    7/8 mot 9/10–23/24 (lottning vilken av de två som möter vilken vinnare)."""
    seg = [((9, 10), (23, 24), (7, 8)), ((11, 12), (21, 22), (5, 6)), ((13, 14), (19, 20), (3, 4)), ((15, 16), (17, 18), (1, 2))]
    at = lambda p: order[:, p - 1]
    po, r16 = [], []
    for (s1, s2), (u1, u2), (t1, t2) in seg:
        f = rng.random(N) < 0.5
        ties = [(at(s1), np.where(f, at(u1), at(u2))), (at(s2), np.where(f, at(u2), at(u1)))]
        win = []
        for s, u in ties:
            po.append((s, u))
            g1u, g1s = play(rng, c, A[rows, u], D[rows, u], A[rows, s], D[rows, s])   # första mötet hemma hos oseedade
            g2s, g2u = play(rng, c, A[rows, s], D[rows, s], A[rows, u], D[rows, u])   # andra mötet hemma hos seedade
            ds, du = g1s + g2s, g1u + g2u
            sw = np.where(ds == du, rng.random(N) < 0.5, ds > du)
            win.append(np.where(sw, s, u))
        f2 = rng.random(N) < 0.5
        r16 += [(at(t1), np.where(f2, win[0], win[1])), (at(t2), np.where(f2, win[1], win[0]))]

    def tally(pairs):
        n = len(T); a0 = np.concatenate([p[0] for p in pairs]); b0 = np.concatenate([p[1] for p in pairs])
        a, b = np.minimum(a0, b0), np.maximum(a0, b0)   # samma möte oavsett vem som är seedad
        keys, cnt = np.unique(a * n + b, return_counts=True)
        m = [dict(a=T[k // n]['name'], a_id=T[k // n]['id'], b=T[k % n]['name'], b_id=T[k % n]['id'], p=round(float(v) / N, 4))
             for k, v in zip(keys, cnt)]
        m.sort(key=lambda x: -x['p'])
        per = {}
        for x in m:
            per.setdefault(x['a_id'], []).append(dict(opp=x['b'], opp_id=x['b_id'], p=x['p']))
            per.setdefault(x['b_id'], []).append(dict(opp=x['a'], opp_id=x['a_id'], p=x['p']))
        return dict(top=m[:15], by_team={k: v[:top] for k, v in per.items()})
    return dict(playoff=tally(po), round_of_16=tally(r16))


if __name__ == '__main__':
    c = json.load(open(sys.argv[1]))
    print(json.dumps(run(c)))
