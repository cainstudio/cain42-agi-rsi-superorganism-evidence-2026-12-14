import copy, random, unittest, preflight as P
r = random.Random(3); C = [.5 + r.gauss(0, .02) for _ in range(30)]; T = [c + .05 + r.gauss(0, .02) for c in C]
GOOD = dict(id="x", sesoi=.03, n_planned=30, treatment=T, control=C, max_possible=1., option_scores=[.2, .9], treatment_config="a", control_config="b", treatment_start=C, control_start=C)
def dec(**k): e = copy.deepcopy(GOOD); e.update(k); return P.evaluate({"study": "t", "endpoints": [e]})
def failed(rep): return {g["gate"] for g in rep["endpoints"]["x"]["gates"] if g["blocking"] and not g["ok"]}
class Tests(unittest.TestCase):
    def test_positive_control(self): self.assertEqual(dec()["decision"], "OK_TO_FREEZE")
    def test_each_gate_fires_alone(self):
        for gate, k in {"G1_RESPONSIVE": dict(option_scores=[1., 1.]), "G2_HEADROOM": dict(max_possible=.51), "G3_ARMS_DIFFER": dict(control_config="a"), "G4_FAIR_START": dict(control_start=[c + .1 for c in C])}.items(): self.assertEqual(failed(dec(**k)), {gate}, gate)
    def test_underpowered(self): self.assertIn("G6_POWER", failed(dec(n_planned=5, sesoi=.005)))
    def test_three_vs_three_can_never_reach_p05_two_sided(self):
        self.assertAlmostEqual(P.perm_floor(3, "unpaired"), .05); self.assertIn("G5_P_REACHABLE", failed(dec(design="unpaired", n_planned=3)) | failed(P.evaluate({"study": "t", "family_alpha": .025, "endpoints": [dict(GOOD, design="unpaired", n_planned=3)]})))
    def test_power_matches_simulation(self):
        sd, s, n, a = .05, .03, 25, .05; R = random.Random(1); z = P.st.NormalDist().inv_cdf(1 - a); hits = sum(sum(R.gauss(s, sd) for _ in range(n)) / n > z * sd / n ** .5 for _ in range(20000)) / 20000
        self.assertAlmostEqual(hits, P.power(sd, s, n, a, "paired"), delta=.015)
    def test_n_needed_achieves_target(self): self.assertGreaterEqual(P.power(.07, .02, P.n_needed(.07, .02, .01, .8, "paired"), .01, "paired"), .8)
    def test_bad_spec(self): self.assertRaises(ValueError, dec, sesoi=0)
unittest.main()
