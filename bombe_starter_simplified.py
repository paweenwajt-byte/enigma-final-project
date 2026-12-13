"""Student starter: simplified Bombe-inspired cryptanalysis (Phase 2)."""
from __future__ import annotations

from collections import Counter, deque
from itertools import permutations, product

from enigma_starter_simplified import (
    ALPHABET, ROTOR_SPECS, REFLECTOR_B,
    Rotor, Reflector, make_machine,
)


def normalize(text: str) -> str:
    """Uppercase and keep ASCII A-Z only."""
    if not isinstance(text, str):
        raise ValueError('Expected text')
    return ''.join(c for c in text.upper() if c in ALPHABET)


def crib_alignments(ciphertext: str, crib: str) -> list[int]:
    """Return zero-based crib offsets without a same-letter collision."""
    cipher = normalize(ciphertext)
    plain = normalize(crib)
    if not plain:
        raise ValueError('Crib must be non-empty')
    if len(plain) > len(cipher):
        return []
    return [
        offset for offset in range(len(cipher) - len(plain) + 1)
        if all(cipher[offset + i] != plain[i] for i in range(len(plain)))
    ]


class CribMenu:
    """A crib aligned against intercepted ciphertext, stored as letter edges."""
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib:
            raise ValueError('Crib must be non-empty')
        if not isinstance(offset, int) or isinstance(offset, bool):
            raise ValueError('Offset must be an integer')
        if offset < 0 or offset + len(self._crib) > len(self._ciphertext):
            raise ValueError('Offset out of range')

        self._offset = offset
        edges = []
        adj = {ch: [] for ch in ALPHABET}
        for i, p_ch in enumerate(self._crib):
            c_ch = self._ciphertext[offset + i]
            if p_ch == c_ch:
                raise ValueError(f'Self-encryption at index {offset + i}: {p_ch} -> {c_ch}')
            step = offset + i
            edges.append((step, p_ch, c_ch))
            adj[p_ch].append((step, c_ch))
            adj[c_ch].append((step, p_ch))

        self._edges = tuple(edges)
        self._adj = {ch: tuple(neighbors) for ch, neighbors in adj.items()}

    @property
    def offset(self) -> int:
        return self._offset

    @property
    def edges(self) -> tuple[tuple[int, str, str], ...]:
        return self._edges

    def neighbors(self, letter: str) -> tuple[tuple[int, str], ...]:
        if not isinstance(letter, str) or len(letter) != 1 or letter.upper() not in ALPHABET:
            raise ValueError('Expected one A-Z letter')
        return self._adj[letter.upper()]

    def degrees(self) -> dict[str, int]:
        counts = Counter()
        for _, p_ch, c_ch in self._edges:
            counts[p_ch] += 1
            counts[c_ch] += 1
        return dict(sorted(counts.items()))

    def suggested_test_letter(self) -> str:
        deg = self.degrees()
        if not deg:
            raise ValueError('Menu has no active letters')
        return min(deg.keys(), key=lambda ch: (-deg[ch], ch))


def _core_tables(order: tuple[str, str, str], positions: str, max_index: int) -> tuple[tuple[int, ...], ...]:
    """Precompute unsteckered Enigma core permutations for message indices 0..max_index."""
    if not isinstance(max_index, int) or isinstance(max_index, bool) or max_index < 0:
        raise ValueError('max_index must be a non-negative integer')
    machine = make_machine(positions=positions, pairs=(), order=order)
    tables = []
    for _ in range(max_index + 1):
        machine._step_rotors()
        row = []
        for sig in range(26):
            s = machine._right.forward(sig)
            s = machine._middle.forward(s)
            s = machine._left.forward(s)
            s = machine._reflector.reflect(s)
            s = machine._left.backward(s)
            s = machine._middle.backward(s)
            s = machine._right.backward(s)
            row.append(s)
        tables.append(tuple(row))
    return tuple(tables)


class BombeSimulator:
    """Simplified Bombe-inspired search across rotor orders and window settings."""
    def __init__(self, ciphertext: str, crib: str, rotor_names: tuple[str, ...] = ('I', 'II', 'III')):
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        if not self._crib or len(self._crib) > len(self._ciphertext):
            raise ValueError('Invalid ciphertext or crib length')
        if not isinstance(rotor_names, (tuple, list)) or len(rotor_names) < 3 or len(set(rotor_names)) != len(rotor_names):
            raise ValueError('At least three distinct rotor names are required')
        for name in rotor_names:
            if name not in ROTOR_SPECS:
                raise ValueError(f'Unknown rotor: {name}')
        self._rotor_names = tuple(rotor_names)

    @property
    def ciphertext(self) -> str:
        return self._ciphertext

    @property
    def crib(self) -> str:
        return self._crib

    def alignments(self) -> list[int]:
        return crib_alignments(self._ciphertext, self._crib)

    def menu(self, offset: int) -> CribMenu:
        return CribMenu(self._ciphertext, self._crib, offset)

    def search_no_plugboard(self, orders=None, offsets=None, positions=None) -> list[tuple[tuple[str, str, str], str, int]]:
        order_list = list(permutations(self._rotor_names, 3)) if orders is None else list(orders)
        offset_list = self.alignments() if offsets is None else list(offsets)
        if not offset_list:
            return []
        max_needed = max(offset_list) + len(self._crib) - 1
        pos_list = [''.join(p) for p in product(ALPHABET, repeat=3)] if positions is None else list(positions)

        crib_indices = [ord(ch) - 65 for ch in self._crib]
        cipher_indices = [ord(ch) - 65 for ch in self._ciphertext]

        matches = []
        for order in order_list:
            for start in pos_list:
                tables = _core_tables(order, start, max_needed)
                for off in offset_list:
                    if off < 0 or off + len(self._crib) > len(self._ciphertext):
                        continue
                    if all(tables[off + i][crib_indices[i]] == cipher_indices[off + i] for i in range(len(self._crib))):
                        matches.append((tuple(order), start, off))
        return matches

    def propagate(self, menu: CribMenu, order: tuple[str, str, str], positions: str,
                  test_letter: str, guessed_partner: str, max_pairs: int = 10) -> dict:
        if not isinstance(menu, CribMenu):
            raise ValueError('Expected a CribMenu instance')
        if not isinstance(test_letter, str) or len(test_letter) != 1 or test_letter.upper() not in ALPHABET:
            raise ValueError('Invalid test_letter')
        if not isinstance(guessed_partner, str) or len(guessed_partner) != 1 or guessed_partner.upper() not in ALPHABET:
            raise ValueError('Invalid guessed_partner')
        if not isinstance(max_pairs, int) or isinstance(max_pairs, bool) or not (0 <= max_pairs <= 10):
            raise ValueError('max_pairs must be 0..10')

        max_index = max(step for step, _, _ in menu.edges)
        tables = _core_tables(order, positions, max_index)

        u = test_letter.upper()
        x = guessed_partner.upper()
        mapping: dict[str, str] = {}
        queue = deque()

        def assign(a: str, b: str):
            if a in mapping and mapping[a] != b:
                raise ValueError(f'Contradiction for {a}: {mapping[a]} vs {b}')
            if b in mapping and mapping[b] != a:
                raise ValueError(f'Contradiction for {b}: {mapping[b]} vs {a}')
            if a not in mapping:
                mapping[a] = b
                mapping[b] = a
                queue.append(a)
                if b != a:
                    queue.append(b)

        assign(u, x)

        while queue:
            curr = queue.popleft()
            curr_partner_idx = ord(mapping[curr]) - 65
            for step, nbr in menu.neighbors(curr):
                core_out = ALPHABET[tables[step][curr_partner_idx]]
                assign(nbr, core_out)

        pairs = tuple(sorted(f'{k}{v}' for k, v in mapping.items() if k < v))
        if len(pairs) > max_pairs:
            raise ValueError(f'Exceeded max_pairs={max_pairs}: got {len(pairs)}')

        fixed = tuple(sorted(k for k, v in mapping.items() if k == v))
        checked_edges = sum(1 for _, p_ch, c_ch in menu.edges if p_ch in mapping and c_ch in mapping)
        unresolved_edges = len(menu.edges) - checked_edges

        return {
            'order': tuple(order),
            'positions': positions,
            'test_letter': u,
            'guessed_partner': x,
            'mapping': dict(sorted(mapping.items())),
            'pairs': pairs,
            'fixed': fixed,
            'checked_edges': checked_edges,
            'unresolved_edges': unresolved_edges,
        }

    def run_menu(self, menu: CribMenu, order: tuple[str, str, str],
                 positions_to_try, test_letter: str | None = None,
                 partners: str = ALPHABET, max_pairs: int = 10) -> list[dict]:
        if not isinstance(menu, CribMenu):
            raise ValueError('Expected a CribMenu instance')
        chosen_test = menu.suggested_test_letter() if test_letter is None else test_letter.upper()
        stops = []
        for pos in positions_to_try:
            for partner in partners:
                try:
                    info = self.propagate(menu, order, pos, chosen_test, partner, max_pairs=max_pairs)
                except ValueError:
                    continue
                stops.append(info)
        return stops


class CandidateChecker:
    """Verify FULL candidate configurations using the completed Phase 1 Enigma."""
    def __init__(self, ciphertext: str, crib: str, offset: int):
        self.menu = CribMenu(ciphertext, crib, offset)
        self._ciphertext = normalize(ciphertext)
        self._crib = normalize(crib)
        self._offset = offset

    def check(self, order: tuple[str, str, str], positions: str, pairs=()) -> dict:
        machine = make_machine(positions=positions, pairs=pairs, order=order)
        plaintext = machine.process_text(self._ciphertext)
        crib_slice = plaintext[self._offset : self._offset + len(self._crib)]
        return {
            'order': tuple(order),
            'positions': positions,
            'offset': self._offset,
            'pairs': tuple(pairs),
            'matches_crib': crib_slice == self._crib,
            'crib_slice': crib_slice,
            'plaintext': plaintext,
        }


def main():
    ciphertext = 'CLLRHUOGSYSDBJNMEBPBEVSGHYBSB'
    attack = BombeSimulator(ciphertext, 'WETTERVORHERSAGE')
    print('Phase 2 classroom intercept (synthetic data)')
    print('Ciphertext:', ciphertext)
    print('Plausible alignments:', attack.alignments())
    print('Use search_no_plugboard to recover all matching rotor positions.')


if __name__ == '__main__':
    main()
