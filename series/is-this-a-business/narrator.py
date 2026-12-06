"""Pick a case's narrator from its lines file, the same way in every script of that case (6 Dec 2026).

A lines file (lines_cNN.py) may set
    NARRATOR = "ethan"      # or "adrian" (Fish A/B test, GROWTH.md "Voice"), or "A+"
    GAP1, GAP2 = 0.2, 0.2   # cut after a line, next line after the cut: ~0.4 s between sentences
Scripts call `narrator.setup("lines_cNN.py")` before any voice.say/measure/place/narrate.
Lines files without NARRATOR are old A+ cases: their scripts import vo_tight themselves (history only;
since 5 Dec no voice is tightened or sped up, claude/narration-rules.md).
"""
import importlib.util
import sys

sys.path.insert(0, "/home/claude/kit")
import voice  # noqa: E402


def lines(path):
    spec = importlib.util.spec_from_file_location("lines_" + path.replace(".py", "").replace("/", "_"), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def setup(path):
    """voice.use(<NARRATOR of the lines file>); returns (lines module, narrator name)."""
    mod = lines(path)
    name = getattr(mod, "NARRATOR", None)
    if name is None:
        raise SystemExit(f"{path} has no NARRATOR: set NARRATOR = 'ethan' / 'adrian' (GROWTH.md 'Voice')")
    voice.use(name)
    print(f"narrator: {voice.current()} ({path})", file=sys.stderr)
    return mod, voice.current()
