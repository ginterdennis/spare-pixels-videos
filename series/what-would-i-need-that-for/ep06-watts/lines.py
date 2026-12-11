"""Episode 6 "What would I ever need watts for?" (series "What would I need that for?" #6, made 11 Dec 2026 as 080,
for Sun Dec 13). The 10 Dec formula: hook + red stamp "EVERY TIME YOU PLUG SOMETHING IN", two teen examples of
P = V x I and energy = power x time (a space heater + a hair dryer trip a 15-amp bedroom breaker; what the heater
costs for one night), the realistic one taken further into a decision (heat one room with the thermostat down =
saves; the whole house stays warm too = it only adds), one adult-life beat (your first apartment's electric bill),
a clear takeaway, seamless loop. Written to claude/narration-rules.md (full sentences, no colon setups, no stacked
questions, numbers above 10 as digits). No live script review tonight (made by a sub-agent, rules followed strictly).

Facts (checked 11 Dec 2026, web search):
- P = V x I; US outlets are 120 volts. Bedrooms and living rooms are usually on 15-amp circuits, kitchens and
  bathrooms on 20-amp (Family Handyman, "How Circuit Breakers Work":
  https://www.familyhandyman.com/article/how-circuit-breakers-work/). 15 A x 120 V = 1,800 W.
- A breaker cuts the power when a circuit exceeds its capacity, because an overloaded circuit can overheat and start
  a fire (American Home Shield: https://www.ahs.com/home-matters/repair-maintenance/room-circuit-overload-how-to-fix-an-overloaded-circuit/;
  Family Handyman above: overload heats the breaker's bimetal strip until it trips).
- Space heater 1,500 W (the standard plug-in maximum): 1,500 / 120 = 12.5 A.
- Hair dryer: 1,500-2,000 W, about 1,800 W on average (EnergySage:
  https://www.energysage.com/electricity/house-watts/how-many-watts-does-a-hair-dryer-use/): 1,800 / 120 = 15 A.
  Together 27.5 A on a 15 A circuit.
- US average residential price, September 2026 (latest month): 18.17 cents per kWh (EIA Electric Power Monthly,
  Table 5.6.A: https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_6_a).
  1.5 kW x 8 h = 12 kWh x $0.1817 = $2.18 a night; x 30 nights = $65.40 a month.
- Small space heaters "can be less expensive to use if you only want to heat one room"; plug them directly into the
  wall outlet (Department of Energy, Energy Saver: https://www.energy.gov/energysaver/small-space-heaters).
  US Fire Administration (ready.gov flyer): "Plug space heaters directly into wall outlets, don't use an extension cord
  or power strip" (https://ready.gov/sites/default/files/2023-12/ready-gov_winterready_portable-heater-fire-safety_flyer.pdf).
"""
NARRATOR = "ethan"

LINES = [
    ("hook", "What would I ever need watts for?"),
    ("answer", "Every time you plug something in."),
    ("heater", "Watts are volts times amps, so a 1,500 watt space heater on a 120 volt outlet pulls 12.5 amps."),
    ("dryer", "Plug a 1,800 watt hair dryer into the same circuit, and together they pull 27.5 amps."),
    ("trip", "Most bedroom circuits are built for 15 amps, so the breaker trips to keep the wires in your wall from "
             "overheating."),
    ("cost", "Watts times hours is what you pay for, so 8 hours of that heater is 12 kilowatt-hours."),
    ("price", "At about 18 cents a kilowatt-hour, the U.S. average, that's about 2 dollars a night, or 65 dollars a "
              "month."),
    ("save", "A space heater saves money when you turn the thermostat down and heat only the room you're in."),
    ("waste", "If the whole house stays warm anyway, the heater just adds 65 dollars a month."),
    ("adult", "In your first apartment, the electric bill for everything you plug in has your name on it."),
    ("close", "So next time something makes heat, check the watts before you plug it in."),
]
