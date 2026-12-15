#!/usr/bin/env python3
"""preflight - refuse to freeze an RSI study whose endpoints cannot answer its question.

stdlib only, no CAIN imports. Input: a JSON study spec holding DEV-ONLY pilot data.
Exit 0 = every blocking gate passes; 1 = at least one endpoint is blocked; 2 = bad spec.

Spec: {"study": str, "family_alpha": 0.05, "power_target": 0.8, "endpoints": [ENDPOINT, ...]}
ENDPOINT:
  id, sesoi (>0), n_planned, design ("paired"|"unpaired")
  treatment, control : pilot scores, one per seed (paired: same order)
  max_possible       : best score the metric allows (optional)
  option_scores      : scores of every option the search may choose for this endpoint (optional)
  treatment_config, control_config : anything JSON; what each arm actually executes (optional)
  treatment_start, control_start   : quality of each arm's starting point per seed (optional)
  start_tolerance    : allowed |mean start difference|, default sesoi/2
  strongest_baseline : true if the control is the strongest known non-inheriting method
"""
import hashlib, json, math, random, statistics as st, sys

def canon(x): return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

def perm_floor(n, design):
    """Smallest one-sided p an exact permutation / sign-flip test can ever return with n per arm."""
    return 1 / 2 ** n if design == "paired" else 1 / math.comb(2 * n, n)

def power(sd, sesoi, n, alpha, design):
    """Normal-approximation one-sided power. sd: of paired differences, or per-arm for unpaired."""
    if sd == 0: return 1.0
    se = sd * math.sqrt((1 if design == "paired" else 2) / n)
    N = st.NormalDist(); return 1 - N.cdf(N.inv_cdf(1 - alpha) - sesoi / se)

def n_needed(sd, sesoi, alpha, target, design, cap=1_000_000):
    if sd == 0: return 2
    N = st.NormalDist(); k = 1 if design == "paired" else 2
    n = math.ceil(k * ((N.inv_cdf(1 - alpha) + N.inv_cdf(target)) * sd / sesoi) ** 2)
    while perm_floor(n, design) > alpha: n += 1
    return min(max(n, 2), cap)

def sd_upper(xs, seed=7, draws=2000):
    """80th percentile bootstrap SD: small pilots underestimate spread, so plan on a pessimistic SD."""
    r = random.Random(seed); v = sorted(st.pstdev(r.choices(xs, k=len(xs))) * math.sqrt(len(xs) / (len(xs) - 1)) for _ in range(draws))
    return max(st.stdev(xs), v[int(.8 * draws)])

def check(e, alpha, target):
    out = []; add = lambda g, ok, why, blocking=True: out.append({"gate": g, "ok": bool(ok), "blocking": blocking, "detail": why})
    s, n, d = e["sesoi"], e["n_planned"], e.get("design", "paired"); t, c = e["treatment"], e["control"]
    if s <= 0 or len(t) < 2 or len(c) < 2 or (d == "paired" and len(t) != len(c)): raise ValueError(f"{e['id']}: need sesoi>0 and >=2 pilot scores per arm (equal length if paired)")
    if "option_scores" in e:
        rng = max(e["option_scores"]) - min(e["option_scores"])
        add("G1_RESPONSIVE", rng >= s, f"range over all reachable options {rng:.4f} vs SESOI {s}")
    if "max_possible" in e:
        head = e["max_possible"] - st.mean(c)
        add("G2_HEADROOM", head >= s, f"control leaves {head:.4f} headroom vs SESOI {s}")
    if "treatment_config" in e and "control_config" in e:
        add("G3_ARMS_DIFFER", canon(e["treatment_config"]) != canon(e["control_config"]), "treatment and control execute " + ("different procedures" if canon(e["treatment_config"]) != canon(e["control_config"]) else "THE SAME procedure; only the random draws differ"))
    if "treatment_start" in e and "control_start" in e:
        gap = st.mean(e["control_start"]) - st.mean(e["treatment_start"]); tol = e.get("start_tolerance", s / 2)
        add("G4_FAIR_START", abs(gap) <= tol, f"control starts {gap:+.4f} relative to treatment (tolerance {tol})")
    fl = perm_floor(n, d); add("G5_P_REACHABLE", fl <= alpha, f"smallest attainable exact p at n={n} is {fl:.3g}; per-endpoint alpha {alpha:.3g}")
    diff = [a - b for a, b in zip(t, c)] if d == "paired" else None
    sd = sd_upper(diff) if diff else math.sqrt((sd_upper(t) ** 2 + sd_upper(c, 8) ** 2) / 2)
    if sd == 0: add("G6_POWER", False, "pilot differences have zero variance: power is undefined, check G1")
    else:
        pw = power(sd, s, n, alpha, d); add("G6_POWER", pw >= target, f"power {pw:.2f} at n={n}, planning SD {sd:.4f}; n needed {n_needed(sd, s, alpha, target, d)}")
    add("G7_STRONG_BASELINE", e.get("strongest_baseline") is True, "control declared strongest known non-inheriting method" if e.get("strongest_baseline") is True else "no declaration that the control is the strongest non-inheriting method", blocking=False)
    return out

def evaluate(spec):
    a = spec.get("family_alpha", .05) / len(spec["endpoints"]); rep = {"study": spec["study"], "per_endpoint_alpha_bonferroni": a, "endpoints": {}}
    for e in spec["endpoints"]:
        g = check(e, a, spec.get("power_target", .8)); rep["endpoints"][e["id"]] = {"decision": "BLOCK" if any(x["blocking"] and not x["ok"] for x in g) else "OK", "gates": g}
    rep["decision"] = "BLOCK" if any(v["decision"] == "BLOCK" for v in rep["endpoints"].values()) else "OK_TO_FREEZE"; return rep

if __name__ == "__main__":
    try: r = evaluate(json.load(open(sys.argv[1])))
    except (ValueError, KeyError, IndexError, OSError) as x: print(f"bad spec: {x!r}", file=sys.stderr); sys.exit(2)
    print(json.dumps(r, indent=1)); sys.exit(r["decision"] == "BLOCK")
