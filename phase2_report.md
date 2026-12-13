# Phase 2 Cryptanalysis Report

## Case A — No-Plugboard Search (Core Requirement)

- **Ciphertext:** `CLLRHUOGSYSDBJNMEBPBEVSGHYBSB`
- **Crib:** `WETTERVORHERSAGE`
- **Known Rotor Order (L-M-R):** `('I', 'II', 'III')`
- **Plausible Crib Alignments (No Self-Encryption):** `[0, 2, 3, 4, 7, 8, 11, 13]`
- **Search Results:**
  - Searching offset `0` across all $26^3 = 17{,}576$ window positions yielded a unique match: `(('I', 'II', 'III'), 'MCK', 0)`.
  - Searching across all 8 valid alignments confirmed `(('I', 'II', 'III'), 'MCK', 0)` is the sole match.
- **Verification (`CandidateChecker`):**
  - `matches_crib`: `True`
  - **Recovered Full Plaintext:** `WETTERVORHERSAGEFOLGTAMMORGEN`

## Case B — Menu-Based Plugboard Propagation (Advanced Requirement)

- **Ciphertext:** `PBFOFEPATRCLANWUMDYLLECSCMBTU`
- **Crib:** `WETTERVORHERSAGE` (Offset `0`)
- **Known Rotor Order (L-M-R):** `('I', 'II', 'III')`
- **Candidate Windows Tested:** `AAA`, `PRA`, `ZZZ`
- **Menu Analysis:**
  - Active letter degrees: `{'A': 3, 'B': 1, 'C': 1, 'E': 5, 'F': 2, 'G': 1, 'H': 1, 'L': 1, 'N': 1, 'O': 2, 'P': 2, 'R': 4, 'S': 1, 'T': 3, 'U': 1, 'V': 1, 'W': 2}`
  - Selected `suggested_test_letter()`: `'E'` (highest degree = 5)
- **Surviving Partial Stop:**
  - Only window `'PRA'` with `guessed_partner = 'N'` survived propagation without contradiction across all $3 \times 26 = 78$ hypotheses (`AAA` and `ZZZ` were completely eliminated).
  - **Deduced Plugboard Pairs:** `('AT', 'EN', 'RS')`
  - **Fixed Letters (Self-Steckered in Component):** `('B', 'C', 'F', 'H', 'L', 'O', 'U')`
  - **Edge Coverage:** `13` checked edges, `3` unresolved edges (`G`, `P`, `V`, `W` lie outside `'E'`'s connected component, so this stop is a *partial hypothesis* rather than a complete key until verified).
- **Full Key Verification (`CandidateChecker`):**
  - Testing `('I', 'II', 'III')`, `'PRA'`, and `('AT', 'EN', 'RS')` yielded `matches_crib = True` and decrypted the complete intercept: **`WETTERVORHERSAGEFOLGTAMMORGEN`**.

## Method Reflections & Historical Limitations

- **Why Cribs & Loops Prune the Search Space:** A 16-letter crib produces cycles in the menu graph. Assuming a wrong partner for `'E'` propagates around a cycle and forces a conflicting reciprocal assignment (`mapping[a] != b`), eliminating false windows immediately.
- **Why Partial Stops Are Not Automatically Complete Keys:** Letters outside the connected component of the test letter remain unconstrained (`unresolved_edges = 3`), so a Bombe stop only narrows down plugboard pairs; full verification against the entire ciphertext (`CandidateChecker`) is essential.
- **Comparison to the Wartime Turing–Welchman Bombe:** Historical Bombes evaluated all 26 partner wires simultaneously using physical diagonal boards and electrical relays, whereas this simplified implementation tests hypotheses sequentially in Python and keeps all ring settings fixed at `A`.
