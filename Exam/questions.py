# Part 1: each question is a proof with ONE missing line ("?").
# lines = (line number, formula, justification). Premises use "Premise".
# "answer" is the letter of the correct choice (kept on the server only).

def P(n, f):
    return (n, f, "Premise")

PART1 = [
    {
        "goal": "¬A",
        "lines": [P(1, "(A ∨ B) → C"), P(2, "¬C"),
                  (3, "?", "1,2 MT"),
                  (4, "¬A ∧ ¬B", "3 DM"),
                  (5, "¬A", "4 Simp")],
        "choices": {"A": "¬A ∨ ¬B", "B": "¬(A ∨ B)", "C": "A ∨ B",
                    "D": "¬C → ¬(A ∨ B)"},
        "answer": "B",
    },
    {
        "goal": "¬U → ¬S",
        "lines": [P(1, "¬S ∨ T"), P(2, "T → U"),
                  (3, "S → T", "1 Impl"),
                  (4, "?", "2,3 HS"),
                  (5, "¬U → ¬S", "4 Trans")],
        "choices": {"A": "¬(U → S)", "B": "T → S", "C": "S → U",
                    "D": "¬S → ¬U"},
        "answer": "C",
    },
    {
        "goal": "¬Q",
        "lines": [P(1, "(P ∧ Q) → R"), P(2, "P"), P(3, "¬R"),
                  (4, "P → (Q → R)", "1 Exp"),
                  (5, "?", "2,4 MP"),
                  (6, "¬Q", "3,5 MT")],
        "choices": {"A": "Q → R", "B": "R → Q", "C": "Q ∧ R",
                    "D": "¬Q → ¬R"},
        "answer": "A",
    },
    {
        "goal": "¬E ∨ F",
        "lines": [P(1, "¬(D ∧ E)"), P(2, "D"),
                  (3, "?", "1 DM"),
                  (4, "¬¬D", "2 DN"),
                  (5, "¬E", "3,4 DS"),
                  (6, "¬E ∨ F", "5 Add")],
        "choices": {"A": "¬D ∨ ¬E", "B": "E ∨ F", "C": "F → ¬E",
                    "D": "¬E ∨ F"},
        "answer": "A",
    },
    {
        "goal": "P ↔ R",
        "lines": [P(1, "P ↔ Q"), P(2, "Q → R"), P(3, "R → P"),
                  (4, "(P → Q) ∧ (Q → P)", "1 Equiv"),
                  (5, "P → Q", "4 Simp"),
                  (6, "P → R", "5,2 HS"),
                  (7, "?", "6,3 Conj"),
                  (8, "P ↔ R", "7 Equiv")],
        "choices": {"A": "(P → R) ∨ (R → P)", "B": "(P → R) ∧ (R → P)",
                    "C": "(R → P) ∧ (R → P)", "D": "(P → R) ∨ (P → R)"},
        "answer": "B",
    },
]