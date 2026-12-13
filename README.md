# Simplified Enigma I Simulator & Bombe Cryptanalysis (Phase 1 & 2)

A Python 3.10+ object-oriented simulation of a three-rotor Wehrmacht Enigma I machine and a simplified Bombe-inspired crib-analysis solver, built using only the Python standard library.

## Project Structure

- `enigma.py` / `enigma_starter_simplified.py`: Phase 1 Enigma I simulator (`Plugboard`, `Rotor`, `Reflector`, `EnigmaMachine`).
- `test_enigma_public_simplified.py`: Public unit tests for Phase 1.
- `test_enigma_student.py`: Student unit tests covering edge cases, validation, and invariants.
- `bombe_starter_simplified.py`: Phase 2 cryptanalysis tools (`crib_alignments`, `CribMenu`, `BombeSimulator`, `CandidateChecker`).
- `test_bombe_public_simplified.py` & `test_bombe_student.py`: Unit tests for Phase 2.
- `phase2_intercepts_simplified.txt`: Classroom intercept exercises.
- `phase2_report.md`: Summary of Phase 2 intercept findings and reflections.

## How to Run

1. Run the Interactive Enigma CLI:
   `python3 enigma.py`
   Example session:
   - Starting windows [AAA]: `AAA`
   - Plugboard pairs (e.g. AB CD): *(leave blank for none)*
   - Message: `HELLOWORLD`
   - Output: `ILBDAAMTAZ` (Final windows: `AAK`)

2. Run Doctests and Unit Tests:
   - Phase 1:
     `python3 -m doctest -v enigma.py`
     `python3 -m unittest -v test_enigma_public_simplified.py`
     `python3 -m unittest -v test_enigma_student.py`
   - Phase 2:
     `python3 -m doctest -v bombe_starter_simplified.py`
     `python3 -m unittest -v test_bombe_public_simplified.py`
     `python3 -m unittest -v test_bombe_student.py`

## Project Scope & Limitations

- Fixed Ring Settings: All rotor ring settings (Ringstellung) are permanently fixed at A (offset 0); no adjustable ring-setting attribute or CLI prompt is implemented.
- Rotors & Reflector: Supports historical rotors I, II, and III with Reflector B and accurate double-stepping mechanics.
- Text Normalization: Input text is converted to uppercase ASCII A-Z. Spaces, digits, and punctuation are stripped and do not advance the rotors.
- Pedagogical Bombe Model: The Phase 2 solver is a simplified teaching model demonstrating crib alignment, menu graphs, and reciprocal plugboard constraint propagation rather than a full electrical replica of a wartime Turing-Welchman Bombe.
