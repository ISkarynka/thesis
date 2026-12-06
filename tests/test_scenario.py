import unittest

from source.scenario import CLTV_RANGE, DEMO_CASES, DTI_RANGE, PRESET, calculate_scenario


class ScenarioTests(unittest.TestCase):
    def test_preset_cases_keep_their_baseline_at_original_inputs(self):
        for case_id, case in DEMO_CASES.items():
            with self.subTest(case=case_id):
                result = calculate_scenario(case_id, case["dti"], case["cltv"], case["borrowers"])
                self.assertAlmostEqual(result.probability, case["base_pd"])
                self.assertEqual(result.impacts, (0.0, 0.0, 0.0))

    def test_restructuring_case_preset_and_waterfall_agree(self):
        result = calculate_scenario("DEMO-668", *PRESET)
        self.assertAlmostEqual(result.probability, 4.65, places=2)
        self.assertAlmostEqual(20.89 + sum(result.impacts), result.probability)

    def test_valid_inputs_at_both_boundaries(self):
        for dti, cltv in zip(DTI_RANGE, CLTV_RANGE, strict=True):
            with self.subTest(dti=dti, cltv=cltv):
                result = calculate_scenario("DEMO-668", dti, cltv, 1)
                self.assertGreater(result.probability, 0)
                self.assertLess(result.probability, 100)

    def test_invalid_inputs_are_rejected(self):
        for case in (
            ("missing", 35, 80, 2),
            ("DEMO-668", 14, 80, 2),
            ("DEMO-668", 35, 101, 2),
            ("DEMO-668", 35, 80, 3),
        ):
            with self.subTest(case=case), self.assertRaises(ValueError):
                calculate_scenario(*case)


if __name__ == "__main__":
    unittest.main()
