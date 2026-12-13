import unittest
from enigma import Plugboard, Reflector, Rotor, make_machine, ROTOR_SPECS, REFLECTOR_B


class StudentEnigmaTests(unittest.TestCase):
    def test_plugboard_invariants_and_immutability(self):
        pb = Plugboard(["ba", "CD"])
        self.assertEqual(pb.pairs, ("AB", "CD"))
        self.assertIsInstance(pb.pairs, tuple)
        self.assertEqual(pb.swap(0), 1)
        self.assertEqual(pb.swap(1), 0)
        self.assertEqual(pb.swap(4), 4)

    def test_invalid_inputs_raise_value_error(self):
        with self.assertRaises(ValueError):
            Plugboard(["AA"])
        with self.assertRaises(ValueError):
            Plugboard(["AB", "BC"])
        with self.assertRaises(ValueError):
            Reflector("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        with self.assertRaises(ValueError):
            make_machine(order=("I", "I", "II"))

    def test_rotor_wraparound_and_lowercase_setter(self):
        wiring, notch = ROTOR_SPECS["III"]
        rotor = Rotor("III", wiring, notch, position="z")
        self.assertEqual(rotor.position, "Z")
        rotor.advance()
        self.assertEqual(rotor.position, "A")

    def test_double_stepping_sequence(self):
        machine = make_machine(positions="ADU")
        self.assertEqual(machine.positions, "ADU")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "ADV")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "AEW")
        machine.encipher_letter("A")
        self.assertEqual(machine.positions, "BFX")

    def test_no_letter_encrypts_to_itself(self):
        machine = make_machine(positions="QEV", pairs=["AB", "CD", "EF"])
        for _ in range(100):
            cipher = machine.encipher_letter("X")
            self.assertNotEqual(cipher, "X")

    def test_non_letters_ignored_without_advancing_rotors(self):
        machine = make_machine(positions="AAA")
        out = machine.process_text("Hello, World! 123")
        self.assertEqual(out, "ILBDAAMTAZ")
        self.assertEqual(machine.positions, "AAK")


if __name__ == "__main__":
    unittest.main()
