"""Student starter: simplified three-rotor Enigma I simulator.

All rotor ring settings are fixed at A. Implement TODOs 1-8; do not add
ring-setting controls. Only Python 3.10+ and its standard library are needed.
"""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
ROTOR_SPECS = {
    "I": ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II": ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
}
REFLECTOR_B = "YRUHQSLDPXNGOKMIEBFZCWVJAT"


def _index(letter):
    """Return the zero-based index of one uppercase letter A-Z."""
    if not isinstance(letter, str) or len(letter) != 1 or letter not in ALPHABET:
        raise ValueError("Expected one uppercase letter A-Z")
    return ord(letter) - ord("A")


def _permutation(wiring):
    """Validate a wiring string and convert it to a permutation of 0..25."""
    if not isinstance(wiring, str) or len(wiring) != 26 or set(wiring) != set(ALPHABET):
        raise ValueError("Wiring must be a permutation of A-Z")
    return tuple(_index(letter) for letter in wiring)


class Plugboard:
    """Optional swaps at both ends of the Enigma electrical signal path."""

    def __init__(self, pairs=()):
        """Configure up to 10 nonoverlapping, unordered letter pairs."""
        if isinstance(pairs, str):
            raise ValueError("Pairs must be an iterable of two-letter strings")
        pair_list = list(pairs)
        if len(pair_list) > 10:
            raise ValueError("At most 10 plugboard pairs are allowed")

        mapping = list(range(26))
        used = set()
        normalized = []

        for pair in pair_list:
            if not isinstance(pair, str) or len(pair) != 2:
                raise ValueError("Each plugboard pair must be a two-letter string")
            a, b = pair.upper()
            ia, ib = _index(a), _index(b)
            if ia == ib or a in used or b in used:
                raise ValueError("Plugboard letters must be distinct and unused")
            used.add(a)
            used.add(b)
            mapping[ia] = ib
            mapping[ib] = ia
            normalized.append("".join(sorted((a, b))))

        self._mapping = tuple(mapping)
        self._pairs = tuple(sorted(normalized))

    @property
    def pairs(self):
        """Return the configured pairs as a sorted, immutable tuple."""
        return self._pairs

    def swap(self, signal):
        """Map one contact index (0..25) through the plugboard."""
        if not isinstance(signal, int) or isinstance(signal, bool) or not (0 <= signal < 26):
            raise ValueError("Signal must be an integer 0..25")
        return self._mapping[signal]


class Rotor:
    """A wired substitution permutation that rotates between keypresses."""

    def __init__(self, name, wiring, notch, position="A"):
        """Create a rotor and compute the inverse permutation once."""
        self._name = name
        self._forward = _permutation(wiring)
        inverse = [0] * 26
        for i, output in enumerate(self._forward):
            inverse[output] = i
        self._reverse = tuple(inverse)
        self._notch = _index(notch)
        self._position = 0
        self.position = position

    @property
    def name(self):
        """Read-only identifier of this rotor (e.g. I, II, or III)."""
        return self._name

    @property
    def position(self):
        """Visible A-Z window letter; changing it changes the wiring offset."""
        return ALPHABET[self._position]

    @position.setter
    def position(self, letter):
        """Set the window letter, accepting upper/lowercase input."""
        if not isinstance(letter, str) or len(letter) != 1:
            raise ValueError("Expected one uppercase letter A-Z")
        self._position = _index(letter.upper())

    @property
    def at_notch(self):
        """Whether the current window letter equals the turnover letter."""
        return self._position == self._notch

    def advance(self):
        """Rotate the window one letter forward (Z wraps around to A)."""
        self._position = (self._position + 1) % 26

    def forward(self, signal):
        """Traverse rotor wiring on the forward (right-to-left) trip."""
        offset = self._position
        return (self._forward[(signal + offset) % 26] - offset) % 26

    def backward(self, signal):
        """Traverse the same wires in reverse (left-to-right) direction."""
        offset = self._position
        return (self._reverse[(signal + offset) % 26] - offset) % 26


class Reflector:
    """A fixed reflector whose contacts are connected in disjoint pairs."""

    def __init__(self, wiring):
        """Validate the reflector's fixed 26-letter reciprocal wiring."""
        mapping = _permutation(wiring)
        for i, target in enumerate(mapping):
            if target == i or mapping[target] != i:
                raise ValueError("Reflector wiring must be a fixed-point-free involution")
        self._mapping = mapping

    def reflect(self, signal):
        """Return the contact paired with the integer ``signal`` index."""
        if not isinstance(signal, int) or isinstance(signal, bool) or not (0 <= signal < 26):
            raise ValueError("Signal must be an integer 0..25")
        return self._mapping[signal]


class EnigmaMachine:
    """Combine three rotors, a reflector, and a plugboard into one machine."""

    def __init__(self, left, middle, right, reflector, plugboard):
        """Store machine parts in left-middle-right order."""
        if not (isinstance(left, Rotor) and isinstance(middle, Rotor) and isinstance(right, Rotor)):
            raise ValueError("Left, middle, and right must be Rotor instances")
        if len({left.name, middle.name, right.name}) != 3:
            raise ValueError("Rotors must have three distinct names")
        if not isinstance(reflector, Reflector):
            raise ValueError("Reflector must be a Reflector instance")
        if not isinstance(plugboard, Plugboard):
            raise ValueError("Plugboard must be a Plugboard instance")
        self._left = left
        self._middle = middle
        self._right = right
        self._reflector = reflector
        self._plugboard = plugboard

    @property
    def positions(self):
        """Read-only string of the three visible windows: left-middle-right."""
        return f"{self._left.position}{self._middle.position}{self._right.position}"

    def set_positions(self, letters):
        """Reset all rotor windows to the three letters supplied."""
        if not isinstance(letters, str) or len(letters) != 3:
            raise ValueError("Expected a three-letter window string")
        normalized = letters.upper()
        for ch in normalized:
            _index(ch)
        self._left.position = normalized[0]
        self._middle.position = normalized[1]
        self._right.position = normalized[2]

    def _step_rotors(self):
        """Advance rotors before encrypting a letter, including double-step."""
        middle_at_notch = self._middle.at_notch
        right_at_notch = self._right.at_notch
        if middle_at_notch:
            self._left.advance()
            self._middle.advance()
        elif right_at_notch:
            self._middle.advance()
        self._right.advance()

    def encipher_letter(self, letter):
        """Encrypt one A-Z letter; uppercase input is not required."""
        if not isinstance(letter, str) or len(letter) != 1 or letter.upper() not in ALPHABET:
            raise ValueError("Expected a single A-Z letter")
        self._step_rotors()
        signal = _index(letter.upper())
        signal = self._plugboard.swap(signal)
        signal = self._right.forward(signal)
        signal = self._middle.forward(signal)
        signal = self._left.forward(signal)
        signal = self._reflector.reflect(signal)
        signal = self._left.backward(signal)
        signal = self._middle.backward(signal)
        signal = self._right.backward(signal)
        signal = self._plugboard.swap(signal)
        return ALPHABET[signal]

    def process_text(self, message):
        """Encrypt a full message and return uppercase letters only."""
        if not isinstance(message, str):
            raise ValueError("Message must be a string")
        out = []
        for ch in message.upper():
            if ch in ALPHABET:
                out.append(self.encipher_letter(ch))
        return "".join(out)


def make_machine(positions="AAA", pairs=(), order=("I", "II", "III")):
    """Create a configured machine from historical I/II/III rotor wirings."""
    if not isinstance(order, (tuple, list)) or len(order) != 3 or len(set(order)) != 3:
        raise ValueError("Order must specify three distinct rotor names")
    if not isinstance(positions, str) or len(positions) != 3:
        raise ValueError("Starting windows must be three letters")
    positions = positions.upper()
    for letter in positions:
        _index(letter)
    rotors = []
    for name, letter in zip(order, positions):
        if name not in ROTOR_SPECS:
            raise ValueError(f"Unknown rotor: {name}")
        wiring, notch = ROTOR_SPECS[name]
        rotors.append(Rotor(name, wiring, notch, position=letter))
    return EnigmaMachine(*rotors, Reflector(REFLECTOR_B), Plugboard(pairs))


def main():
    """Run the interactive console demonstration."""
    print("Enigma I text simulator (simplified: all rings fixed at A)")
    positions = input("Starting windows [AAA]: ").strip().upper() or "AAA"
    pairs = input("Plugboard pairs (e.g. AB CD): ").strip().upper().split()
    try:
        machine = make_machine(positions=positions, pairs=pairs)
        message = input("Message: ")
        print("Output:", machine.process_text(message))
        print("Final windows:", machine.positions)
    except ValueError as error:
        print("Invalid configuration:", error)


if __name__ == "__main__":
    main()
