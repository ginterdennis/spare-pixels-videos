"""078 voice setup: Fish "adrian" (A/B test plan, GROWTH.md "Voice": explainer Sat 12 = adrian), untouched takes
(no tightening, no tempo-up; narration rules 5 Dec). Import this BEFORE voice.say/measure/place/narrate."""
import re
import sys
sys.path.insert(0, "/home/claude/kit")
import voice
voice.use("adrian")

_orig_words = voice._words


def _words(s):
    s = re.sub(r"(?i)\bgemini'?d?s?\b|\bgeminid'?s\b", "geminids", s)            # "Gemini's" / "Geminids"
    s = re.sub(r"(?i)\b(ph|f)a?[ei]?[a-z]?th?[oa]n'?s?\b", "phaethon", s)          # "Phaeton" / "Faithon"
    return _orig_words(s)


voice._words = _words
