"""061 "Guess my candy order." puzzle check: brute force over all 120 orders + a logic-only solver.

    python3 puzzle.py          # prints the clue table, the candidates left after each clue, and the logic chain

Feedback rule (Mastermind-style, count only): "N in the right spot" = how many candies of the guess sit in the
same spot as in the hidden order. The five candies are always the same five (one of each colour), so the hidden
order is one of 5! = 120 orders.
"""
import itertools

NAMES = {"R": "red heart", "Y": "yellow star", "G": "green ball", "B": "blue square", "P": "purple oval"}
HIDDEN = "GPRYB"
CLUES = [("RYGBP", 0), ("YRBPG", 0), ("YPRBG", 2), ("GBRYP", 3)]
ORDERS = ["".join(p) for p in itertools.permutations("RYGBP")]


def right(a, b):
    return sum(x == y for x, y in zip(a, b))


def consistent(clues):
    return [h for h in ORDERS if all(right(h, g) == k for g, k in clues)]


def logic(clues):
    """Solve with simple rules only (no trial and error), and log each step:
    a clue whose count is already reached rules out its other candies; a clue whose count equals the candies it has
    left confirms them all; one spot left for a colour / one colour left for a spot fixes it."""
    st, log = {}, []

    def put(i, c, v, why):
        if (i, c) in st:
            assert st[(i, c)] == v, "contradiction"
            return False
        st[(i, c)] = v
        if v:
            log.append(f"spot {i + 1} = {NAMES[c]}  ({why})")
        return True

    changed = True
    while changed:
        changed = False
        for n, (g, k) in enumerate(clues, 1):
            pairs = [(i, g[i]) for i in range(5)]
            yes = sum(st.get(q) is True for q in pairs)
            open_ = [q for q in pairs if q not in st]
            if yes == k:
                for q in open_:
                    changed |= put(*q, False, f"clue {n}")
            elif yes + len(open_) == k:
                for q in open_:
                    changed |= put(*q, True, f"clue {n}: {k} right and only these are left")
        for i in range(5):
            for c in "RYGBP":
                if st.get((i, c)) is True:
                    for c2 in "RYGBP":
                        if c2 != c:
                            changed |= put(i, c2, False, "taken")
                    for i2 in range(5):
                        if i2 != i:
                            changed |= put(i2, c, False, "used")
            left = [c for c in "RYGBP" if st.get((i, c)) is not False]
            if len(left) == 1:
                changed |= put(i, left[0], True, "the only candy left for this spot")
        for c in "RYGBP":
            left = [i for i in range(5) if st.get((i, c)) is not False]
            if len(left) == 1:
                changed |= put(left[0], c, True, "the only spot left for this candy")
    sol = "".join(next((c for c in "RYGBP" if st.get((i, c)) is True), "?") for i in range(5))
    return sol, log


if __name__ == "__main__":
    print("hidden:", HIDDEN, "=", ", ".join(NAMES[c] for c in HIDDEN))
    for n, (g, k) in enumerate(CLUES, 1):
        assert right(HIDDEN, g) == k
        print(f"clue {n}: {g} = {', '.join(NAMES[c] for c in g)}  ->  {k} in the right spot")
    for n in range(1, 5):
        c = consistent(CLUES[:n])
        print(f"orders left after clues 1-{n}: {len(c)}" + (f"  {c}" if len(c) <= 4 else ""))
    for drop in range(4):
        rest = [c for j, c in enumerate(CLUES) if j != drop]
        print(f"without clue {drop + 1}: {len(consistent(rest))} orders fit (so clue {drop + 1} is needed)")
    sol, log = logic(CLUES)
    print("logic-only solver:", sol, "(unique, no guessing)" if sol == HIDDEN else "(FAILED)")
    for line in log:
        print("  ", line)
    assert consistent(CLUES) == [HIDDEN] and sol == HIDDEN
