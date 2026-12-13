"""Student starter: simplified Bombe-inspired cryptanalysis (Phase 2).

Uses the Phase 1 Enigma simulator (all ring settings fixed at A) to explore
crib alignment, menu graphs, and plugboard constraint propagation.
Only Python 3.10+ and its standard library are needed.
"""

from collections import deque
from itertools import permutations
from enigma import ALPHABET, REFLECTOR_B, ROTOR_SPECS, Reflector, Rotor, make_machine

ALL_LETTERS = frozenset(ALPHABET)


def _clean_letters(text):
    """Normalize text to uppercase A-Z letters only."""
    if not isinstance(text, str):
        raise ValueError("Expected a text string")
    return "".join(ch for ch in text.upper() if ch in ALPHABET)


def crib_alignments(ciphertext, crib):
    """Return every start offset where ``crib`` has no self-encryptions."""
    # TODO 1
    if not isinstance(ciphertext, str) or not isinstance(crib, str):
        raise ValueError("Ciphertext and crib must be strings")
    cipher = _clean_letters(ciphertext)
    plain = _clean_letters(crib)
    if not plain or len(plain) > len(cipher):
        raise ValueError("Crib must be non-empty and no longer than ciphertext")

    valid_offsets = []
    for offset in range(len(cipher) - len(plain) + 1):
        if all(cipher[offset + i] != plain[i] for i in range(len(plain))):
            valid_offsets.append(offset)
    return valid_offsets


class CribMenu:
    """Undirected multigraph connecting crib letters to ciphertext letters."""

    def __init__(self, ciphertext, crib, offset):
        """Build the crib-ciphertext menu at one alignment offset."""
        if not isinstance(ciphertext, str) or not isinstance(crib, str):
            raise ValueError("Ciphertext and crib must be strings")
        cipher = _clean_letters(ciphertext)
        plain = _clean_letters(crib)
        if not plain:
            raise ValueError("Crib must be non-empty")
        if not isinstance(offset, int) or isinstance(offset, bool) or not (0 <= offset <= len(cipher) - len(plain)):
            raise ValueError("Offset out of range")

        self._ciphertext = cipher
        self._crib = plain
        self._offset = offset
        edges = []
        adj = {ch: [] for ch in ALPHABET}

        for i, p_ch in enumerate(plain):
            c_ch = cipher[offset + i]
            if p_ch == c_ch:
                raise ValueError(f"Self-encryption at crib index {i}: {p_ch} -> {c_ch}")
            step = offset + i
            edges.append((step, p_ch, c_ch))
            adj[p_ch].append((step, c_ch))
            adj[c_ch].append((step, p_ch))

        self._edges = tuple(edges)
        self._adj = {ch: tuple(neighbors) for ch, neighbors in adj.items()}

    @property
    def offset(self):
        """Starting index of the crib inside the cleaned ciphertext."""
        return self._offset

    @property
    def edges(self):
        """Tuple of (ciphertext_index, crib_letter, cipher_letter) links."""
        return self._edges

    def neighbors(self, letter):
        """Return tuple of (ciphertext_index, other_letter) adjacent to letter."""
        if not isinstance(letter, str) or len(letter) != 1 or letter.upper() not in ALPHABET:
            raise ValueError("Expected one A-Z letter")
        return self._adj[letter.upper()]

    def degrees(self):
        """Return dict mapping active menu letters to their edge degree."""
        # TODO 2
        return {ch: len(neighbors) for ch, neighbors in self._adj.items() if neighbors}

    def suggested_test_letter(self):
        """Return highest-degree menu letter, breaking ties alphabetically."""
        # TODO 2
        deg = self.degrees()
        if not deg:
            raise ValueError("Menu has no active letters")
        return min(deg.keys(), key=lambda ch: (-deg[ch], ch))


class BombeSimulator:
    """Simplified Bombe-style search across rotor orders and window settings."""

    def __init__(self, rotor_names=("I", "II", "III")):
        """Initialize the simulator with available rotor names."""
        if not isinstance(rotor_names, (tuple, list)) or len(rotor_names) < 3:
            raise ValueError("At least three rotor names are required")
        if len(set(rotor_names)) != len(rotor_names):
            raise ValueError("Rotor names must be distinct")
        for name in rotor_names:
            if name not in ROTOR_SPECS:
                raise ValueError(f"Unknown rotor: {name}")
        self._rotor_names = tuple(rotor_names)

    @property
    def rotor_names(self):
        """Tuple of rotor names searched by this simulator."""
        return self._rotor_names

    def _rotor_orders(self):
        """Yield every 3-rotor left-middle-right permutation."""
        return permutations(self._rotor_names, 3)

    def _core_tables(self, order, start_positions, length):
        """Precompute unsteckered Enigma core permutations for each step 0..length-1."""
        # TODO 3
        machine = make_machine(positions=start_positions, pairs=(), order=order)
        tables = []
        for _ in range(length):
            machine._step_rotors()
            perm = []
            for sig in range(26):
                s = machine._right.forward(sig)
                s = machine._middle.forward(s)
                s = machine._left.forward(s)
                s = machine._reflector.reflect(s)
                s = machine._left.backward(s)
                s = machine._middle.backward(s)
                s = machine._right.backward(s)
                perm.append(ALPHABET[s])
            tables.append("".join(perm))
        return tuple(tables)

    def search_no_plugboard(self, ciphertext, crib, offset=None):
        """Find (order, start_positions, offset) matching crib without plugboard."""
        # TODO 4
        cipher = _clean_letters(ciphertext)
        plain = _clean_letters(crib)
        if not plain or len(plain) > len(cipher):
            raise ValueError("Invalid crib length")

        offsets = crib_alignments(cipher, plain) if offset is None else [offset]
        if offset is not None:
            if not isinstance(offset, int) or isinstance(offset, bool) or not (0 <= offset <= len(cipher) - len(plain)):
                raise ValueError("Offset out of range")
            if any(cipher[offset + i] == plain[i] for i in range(len(plain))):
                return []

        matches = []
        for order in self._rotor_orders():
            for a in ALPHABET:
                for b in ALPHABET:
                    for c in ALPHABET:
                        start = f"{a}{b}{c}"
                        tables = self._core_tables(order, start, len(cipher))
                        for off in offsets:
                            if all(tables[off + i][ord(plain[i]) - 65] == cipher[off + i] for i in range(len(plain))):
                                matches.append((order, start, off))
        return matches

    def propagate(self, menu, tables, test_letter, assumed_partner):
        """Propagate reciprocal plugboard implications from one assumption."""
        # TODO 5
        raise NotImplementedError("TODO 5")

    def run_menu(self, menu, max_plug_pairs=10):
        """Search all rotor orders and windows for consistent plugboard hypotheses."""
        # TODO 6
        raise NotImplementedError("TODO 6")


class CandidateChecker:
    """Verify Bombe hypotheses by decrypting the full intercept with Phase 1."""

    def __init__(self, ciphertext, crib):
        """Store normalized ciphertext and crib for verification."""
        if not isinstance(ciphertext, str) or not isinstance(crib, str):
            raise ValueError("Ciphertext and crib must be strings")
        self._ciphertext = _clean_letters(ciphertext)
        self._crib = _clean_letters(crib)
        if not self._crib or len(self._crib) > len(self._ciphertext):
            raise ValueError("Invalid ciphertext or crib")

    def check(self, candidate):
        """Decrypt full ciphertext using candidate dict and verify crib match."""
        # TODO 7
        raise NotImplementedError("TODO 7")
