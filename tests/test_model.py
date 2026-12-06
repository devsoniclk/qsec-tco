import json, os, unittest
from qsec_tco.model import compare, npv, qkd_link_cost, key_rate
EX = os.path.join(os.path.dirname(__file__), "..", "examples", "scenario.json")


class T(unittest.TestCase):
    def setUp(self):
        self.sc = json.load(open(EX))

    def test_npv(self):
        self.assertAlmostEqual(npv([100, 110], 0.1), 200)

    def test_trusted_nodes(self):
        r = qkd_link_cost({"name": "x", "km": 170}, self.sc["qkd"], 10)
        self.assertEqual((r["spans"], r["trusted_nodes"]), (3, 2))

    def test_key_rate_falls(self):
        q = self.sc["qkd"]
        self.assertGreater(key_rate(10, q), key_rate(50, q))
        self.assertEqual(key_rate(81, q), 0.0)

    def test_compare_totals(self):
        r = compare(self.sc)
        t = r["total"]
        self.assertAlmostEqual(t["npv_qkd_plus_pqc"], t["npv_qkd"] + t["npv_pqc"], places=4)
        self.assertEqual(t["trusted_nodes"], 1)

    def test_owned_fiber_cheaper(self):
        q = self.sc["qkd"]
        a = npv(qkd_link_cost({"name": "x", "km": 20}, q, 10)["flows"], 0.08)
        b = npv(qkd_link_cost({"name": "x", "km": 20, "fiber_owned": True}, q, 10)["flows"], 0.08)
        self.assertLess(b, a)

    def test_auth_always_counted(self):
        q = dict(self.sc["qkd"], auth_cost_year=0)
        a = npv(qkd_link_cost({"name": "x", "km": 20}, q, 10)["flows"], 0.08)
        b = npv(qkd_link_cost({"name": "x", "km": 20}, self.sc["qkd"], 10)["flows"], 0.08)
        self.assertGreater(b, a)


if __name__ == "__main__":
    unittest.main()
