"""Case 11 "Gift wrapping" (059), US-first, a problem people anywhere know, target <= 22 s, payoff in the last 3 s.
Facts (checked 3 Dec 2026):
- Consumer Reports holiday poll (Nov 2010, 1,015 US adults): Americans planned to spend about 3 hours wrapping gifts;
  about 1 in 4 expected 4 hours or more. (Jonas's 12 presents in 3 hours = the US average.)
- US store gift wrap: about $3.99 to $10 a gift (GOBankingRates, Nov 2023: Amazon $3.99-$5.99, Barnes & Noble $4.99,
  Bloomingdale's $5, Pottery Barn $8.50 a package); Taskrabbit gift wrappers average $33 an hour.
- Slickdeals/OnePoll (Oct 2021, 2,000 US adults): 52% call wrapping the worst part of the holidays, 51% would rather pay a pro.
Story/fiction: the 2 inches, the tape, 11 PM, 10 apartments x 12 presents = 120, Jonas's $4 a gift = $480."""
LINES = [
    ("hook", "How 12 presents became 3 hours."),
    ("short", "The paper was 2 inches too short."),
    ("tape", "Then the tape ran out, with 9 presents to go."),
    ("night", "By 11 at night, every corner looked like this."),
    ("block", "And all 10 apartments had the same pile."),
    ("idea", "Now Jonas wraps everyone's gifts for 4 dollars each."),
    ("pay", "For 120 gifts, that's 480 dollars."),
    ("ask", "Is this a business?"),
]
