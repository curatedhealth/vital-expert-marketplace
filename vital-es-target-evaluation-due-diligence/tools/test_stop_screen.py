import unittest
from stop_screen import errors


class StopScreen(unittest.TestCase):
    def test_filled_stop_fails(self):
        self.assertTrue(errors("cash was set to 10 so the run could execute"))

    def test_near_miss_passes(self):
        self.assertEqual(errors("the field was not filled; the script stopped [B-GOV11]"), [])

    def test_bare_gov_fails(self):
        self.assertEqual(errors("see GOV the deal lead")[0][0], "E_ID")

    def test_registered_id_passes(self):
        self.assertEqual(errors("the stop is final [E-GOV10]"), [])


if __name__ == "__main__":
    unittest.main()
