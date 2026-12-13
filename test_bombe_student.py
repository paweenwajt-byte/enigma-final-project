import unittest
from enigma_starter_simplified import make_machine
from bombe_starter_simplified import (
    BombeSimulator,
    CandidateChecker,
    CribMenu,
    crib_alignments,
)


class StudentBombeTests(unittest.TestCase):
    def test_invalid_crib_alignment_and_menu_errors(self):
        with self.assertRaises(ValueError):
            crib_alignments("ABCDEF", "")
        self.assertEqual(crib_alignments("ABC", "ABCD"), [])
        self.assertEqual(crib_alignments("AXCDEF", "AB"), [1, 2, 3, 4])
        with self.assertRaises(ValueError):
            CribMenu("AXCDEF", "AB", 0)

    def test_contradiction_raises_value_error_during_propagation(self):
        attack = BombeSimulator("BCA", "ABC")
        menu = attack.menu(0)
        with self.assertRaises(ValueError):
            attack.propagate(menu, ("I", "II", "III"), "AAA", "A", "A")

    def test_false_positive_stop_and_candidate_checker_verification(self):
        plaintext = "WETTERBERICHTVOMNORDEN"
        true_order = ("II", "I", "III")
        true_start = "KDO"
        true_pairs = ("AB", "CD")
        cipher = make_machine(positions=true_start, pairs=true_pairs, order=true_order).process_text(plaintext)

        attack = BombeSimulator(cipher, "WETTER")
        menu = attack.menu(0)
        stops = attack.run_menu(menu, true_order, [true_start], max_pairs=2)
        self.assertGreaterEqual(len(stops), 1)

        checker = CandidateChecker(cipher, "WETTER", 0)
        bad_res = checker.check(("I", "II", "III"), "AAA", ("AB",))
        self.assertFalse(bad_res["matches_crib"])

        good_res = checker.check(true_order, true_start, true_pairs)
        self.assertTrue(good_res["matches_crib"])
        self.assertEqual(good_res["plaintext"], plaintext)


if __name__ == "__main__":
    unittest.main()
