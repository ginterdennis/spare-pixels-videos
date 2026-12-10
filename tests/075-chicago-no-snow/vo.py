"""075 voice setup: Fish "ethan" (A/B test plan, GROWTH.md "Voice"), untouched takes (no tightening, no tempo-up;
narration rules 5 Dec). Import this BEFORE voice.say/measure/place/narrate."""
import re
import sys
sys.path.insert(0, "/home/claude/kit")
import voice
voice.use("ethan")

_orig_words = voice._words
_ALIAS = {"ninos": "ninos", "snowplow": "snowplows", "snow": "snow"}


def _words(s):
    s = s.replace("ñ", "n").replace("Ñ", "N")                     # "El Niños" == "El Ninos"
    s = re.sub(r"(?i)\bel\s?ninos?\b", lambda m: "el ninos", s)     # "El Nino's" / "Elninos" == "El Ninos"
    s = re.sub(r"(?i)\bsnow\s?plows\b", "snowplows", s)
    s = re.sub(r"(?i)\bu\.?\s?s\.?\s?a?\b", "united states", s) if "united states" not in s.lower() else s
    s = re.sub(r"(?i)\bone hundred (and )?forty\b", "140", s)
    return [_ALIAS.get(w, w) for w in _orig_words(s)]


voice._words = _words
