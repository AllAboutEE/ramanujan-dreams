"""A stand-in for Claude with canned replies, for tests and --dry-run."""

from .models import (Claim, DayPlan, Diary, Dream, Literature, Parameter, Queries, Scene, ScenePlan, Vision,
                     Waking)

TIMES = ("dawn", "morning", "afternoon", "evening", "night")
WEATHER = ("clear", "cloudy", "rain", "fog", "snow")
OTHER = ("walk", "pray", "eat", "talk", "sleep")
Q = Parameter(name="q", kind="real", low=0.05, high=0.6)
CLAIMS = [
    Claim(title="Lamps in fives", meaning="A sum over square numbers equals a product that skips by fives.",
          link_to_problem=None, lhs="Sum(q^(n^2)/qpoch(q,q,n), n, 0, inf)", relation="==",
          rhs="Prod(1/((1-q^(5*n+1))*(1-q^(5*n+4))), n, 0, inf)", parameters=[Q], modulus=None, tolerance=None),
    Claim(title="The rope's remainder", meaning="Every fifth partition number, starting one place early, is a multiple of five.",
          link_to_problem="Suggests looking at every fifth term.", lhs="partitions(5*n+3)", relation="mod", rhs="0",
          parameters=[Parameter(name="n", kind="integer", low=0, high=100)], modulus=5, tolerance=None),
    Claim(title="The unending ledger", meaning="A sum that never settles is given a value.",
          link_to_problem=None, lhs="Sum(n, n, 1, inf)", relation="==", rhs="-1/12",
          parameters=[], modulus=None, tolerance=None),
    Claim(title="Two ways to pour", meaning="The same amount, poured in a different order.",
          link_to_problem=None, lhs="pi+1", relation="==", rhs="1+pi", parameters=[], modulus=None, tolerance=None),
]


class Rehearsal:
    """Cycles through every place, time, weather and activity as days pass."""

    def __init__(self, day_number=0, ledger=None):
        self.n, self.scene, self.asked = day_number, 0, []

    def ask(self, step, system, prompt, shape, search=False):
        self.asked.append((step, system, prompt))
        return getattr(self, "_" + shape.__name__.lower())(prompt), []

    def _dayplan(self, prompt):
        places = prompt.split("Places for this date: ")[1].split("\n")[0].split(", ")
        return DayPlan(scenes=[
            ScenePlan(place=places[(self.n + i) % len(places)], time=TIMES[(self.n + 2 * i) % 5],
                      weather=WEATHER[(self.n + i) % 5], what_happens="A rehearsal scene.",
                      activity="slate" if i == 1 else OTHER[(self.n + i) % 5]) for i in range(3)])

    def _scene(self, prompt):
        self.scene += 1
        return Scene(narrative="This is rehearsal text, not a real day. A rope was coiled in the shape of a "
                               "spiral on the floor. Somebody argued about the price of lamp oil.",
                     speech="Every fifth lamp has gone out.", stuck_on="the fifth term of the series")

    def _dream(self, prompt):
        return Dream(narrative="Rehearsal dream. The rope uncoils into a row of lamps, and every fifth lamp is dark.",
                     shown=[Vision(formula="p(5n+4)", appearance="written in lamplight")])

    def _waking(self, prompt):
        return Waking(waking_note="The last lamp went out before I could count it.", claims=CLAIMS)

    def _queries(self, prompt):
        return Queries(queries=[])

    def _literature(self, prompt):
        return Literature(findings=[])

    def _diary(self, prompt):
        return Diary(entry="The rope would not leave me. I counted lamps by fives.", motif="a rope coiled like a spiral")
