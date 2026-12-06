import sys, unittest
sys.path.insert(0, "..")
from sortwise import Item, Bin, classify, audit, collection_plan, load_items, load_bins

class TestSortWise(unittest.TestCase):
    def test_pet_recycles(self):
        self.assertEqual(classify(Item("b","pet bottle",0.1)).stream, "recycle")
    def test_greasy_cardboard_landfill(self):
        d = classify(Item("box","cardboard",0.5,("greasy",)))
        self.assertEqual(d.stream, "landfill")
        self.assertIn("contaminated", d.reasons[-1])
    def test_chemical_overrides_to_hazardous(self):
        self.assertEqual(classify(Item("jug","hdpe jug",1,("chemical",))).stream, "hazardous")
    def test_battery_hazardous(self):
        self.assertEqual(classify(Item("aa","battery",0.1)).stream, "hazardous")
    def test_wet_newspaper_compost(self):
        self.assertEqual(classify(Item("n","newspaper",1,("wet",))).stream, "compost")
    def test_unknown_flagged_review(self):
        r = audit([Item("x","mystery goo",1)])
        self.assertEqual(r["review"], ["x"])
        self.assertEqual(r["decisions"][0].stream, "landfill")
    def test_diversion_rate(self):
        r = audit([Item("a","pet bottle",3), Item("b","chip bag",1)])
        self.assertAlmostEqual(r["diversion_rate"], 0.75)
    def test_campus_dataset(self):
        r = audit(load_items("data/campus_items.json"))
        self.assertGreater(r["diversion_rate"], 0.8)
        self.assertEqual(r["review"], ["Mystery composite"])
    def test_bin_days_until_full(self):
        b = Bin("x","recycle",100,90,5,0,0)
        self.assertAlmostEqual(b.days_until_full, 2.0)
    def test_collection_plan_picks_due_only(self):
        plan = collection_plan(load_bins("data/bins.json"), horizon_days=2.0)
        names = [s["bin"] for s in plan["route"]]
        self.assertIn("Canteen compost", names)
        self.assertIn("Workshop hazardous", names)
        self.assertNotIn("Gate landfill", names)
        self.assertGreater(plan["distance_km"], 0)
    def test_route_is_nearest_neighbour_order(self):
        bins = [Bin("far","recycle",10,10,1,5,0), Bin("near","recycle",10,10,1,1,0)]
        plan = collection_plan(bins)
        self.assertEqual(plan["route"][0]["bin"], "near")

if __name__ == "__main__":
    unittest.main()
