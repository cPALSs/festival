import json
from pathlib import Path
import unittest
from datetime import date
from score import score_weekend, total

S = {"lny": "2028-01-26", "super_bowl": "2028-02-13", "offsets": []}

class T(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(score_weekend(-1, S)[0], date(2028, 1, 22))
        self.assertEqual(score_weekend(0, S)[0], date(2028, 1, 29))
    def test_principles(self):
        sc = {o: score_weekend(o, S)[1] for o in range(-2, 4)}
        self.assertEqual([sc[o]["spending"] for o in range(-2, 4)], [5, 4, 3, 2, 1, 0])
        self.assertEqual(sc[0]["family"], 0)
        self.assertGreater(sc[1]["family"], sc[-1]["family"])
        self.assertEqual(sc[2]["superbowl"], 0)
        self.assertEqual(sc[1]["superbowl"], 5)
    def test_tet_near_and_precedent(self):
        sc = {o: score_weekend(o, S)[1] for o in range(-2, 4)}
        self.assertEqual(sc[0]["tet_near"], 5)
        self.assertGreater(sc[1]["tet_near"], sc[3]["tet_near"])
        self.assertEqual(sc[-2]["precedent"], 5)  # Sacramento warm-up mass, 2026
        self.assertEqual(sc[2]["precedent"], 3)   # SF parade, week +2 in 2024-2026
    def test_every_lens_weights_tet(self):
        import json
        from pathlib import Path
        cfg = json.loads((Path(__file__).parent / "examples" / "greater-sacramento-lny" / "principles.json").read_text())
        for name, w in cfg["lenses"].items():
            self.assertGreater(w.get("tet_near", 0), 0, name)
    def test_rollup_afterglow_and_sb_product(self):
        sc = {o: score_weekend(o, S)[1] for o in range(-2, 4)}
        self.assertEqual(sc[-2]["rollup"], 2)      # Jan 15: one season weekend (Jan 8) before
        self.assertEqual(sc[3]["afterglow"], 2)    # Feb 19: one weekend (Feb 26) after
        self.assertEqual(sc[2]["sb_product"], 5)
        self.assertIsNone(sc[1]["sb_product"])
        # weight 0 by default: SB weekend total unchanged by the product factor
        self.assertEqual(total(sc[2], {"superbowl": 1, "sb_product": 0}), 0)
        self.assertEqual(total(sc[2], {"superbowl": 1, "sb_product": 1}), 50)
    def test_competition(self):
        sc = {o: score_weekend(o, S)[1] for o in range(-2, 4)}
        self.assertEqual(sc[1]["competition"], 4)   # little LNY draw; Mardi Gras is its own factor
        self.assertEqual(sc[0]["competition"], 5)   # 2026 lull
    def test_holiday_mardi_gras_valentine(self):
        from score import easter, valentines_weekend
        self.assertEqual(easter(2028), date(2028, 4, 16))
        self.assertEqual(valentines_weekend(2028), date(2028, 2, 12))   # Mon Feb 14 -> weekend before
        self.assertEqual(valentines_weekend(2027), date(2027, 2, 13))   # Sun Feb 14 -> its own weekend
        sc = {o: score_weekend(o, S)[1] for o in range(-2, 4)}
        self.assertEqual(sc[-2]["three_day"], 2)          # Jan 15, 2028: MLK weekend
        self.assertEqual(sc[2]["valentine_product"], 5)   # Feb 12, 2028
        self.assertEqual(sc[0]["mardi_gras"], 5)
        s29 = {"lny": "2029-02-13", "offsets": []}
        self.assertEqual(score_weekend(-1, s29)[1]["mardi_gras"], 2)   # Feb 10, 2029: before Fat Tuesday Feb 13
        self.assertEqual(score_weekend(1, s29)[1]["mardi_gras"], 2)    # Feb 24: City of Trees window
    def test_mid_autumn(self):
        import mid_autumn as m
        cfg = Path(__file__).parent / "examples" / "greater-sacramento-mid-autumn"
        season = json.loads((cfg / "mid-autumn-2027.json").read_text())
        peers = m.load_peers(cfg, season)
        rows = {sat.isoformat(): (sc, n) for sat, sc, n in (m.score_saturday(o, season, m.load_heat(cfg), peers) for o in season["offsets"])}
        self.assertEqual(list(rows), ["2027-09-04", "2027-09-11", "2027-09-18", "2027-09-25", "2027-10-02"])
        self.assertEqual(rows["2027-09-04"][0]["labor_day"], 1)
        self.assertEqual(rows["2027-10-02"][0]["gpf"], 0)          # first Saturday of October
        self.assertEqual(rows["2027-09-18"][0]["moon_near"], 5)
        self.assertGreater(rows["2027-09-11"][0]["moon_night"], rows["2027-09-18"][0]["moon_night"])  # waning moon rises late
        self.assertIn("California Is My Home", rows["2027-09-18"][1]["peers"])
        self.assertEqual(rows["2027-09-18"][0]["tests"], 2)        # SAT (anticipated) + ACT (projected)
        self.assertEqual(rows["2027-09-11"][0]["tests"], 5)
        sunset, dusk = m.sun_times(date(2027, 9, 18))
        self.assertAlmostEqual(dusk, 19 + 35 / 60, delta=0.05)    # 7:35 PM per the 2027 Ideal Booking Dates sheet
    def test_missing_data_skipped(self):
        self.assertEqual(total({"a": 5, "b": None}, {"a": 1, "b": 1}), 100)

unittest.main()
