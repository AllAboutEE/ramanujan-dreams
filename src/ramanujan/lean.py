"""Turns a tested claim into a Lean statement.

This is ordinary code on purpose. If Claude wrote the statement, it could prove
something easier than the formula shown on the page.

Lean gives every expression a value, even where mathematicians would say it has
none: 1/0 is 0, a divergent sum is 0, and the square root of a negative number
is 0. So each statement also demands that its parts make sense ("side
conditions"). When in doubt a condition is added. An extra condition can make a
true claim harder to prove, but can never make a false one provable.
"""

import ast
import re
from dataclasses import dataclass, field
from fractions import Fraction

from .checker import parse_claim
from .formula import FormulaError

RELATIONS = {"==": "=", "<": "<", "<=": "≤", ">": ">", ">=": "≥"}
HEADER = "import Ramanujan.Basic\n\nopen Filter Finset\nopen scoped Topology BigOperators\n\n"


class Untranslatable(ValueError):
    """The claim uses something this translator does not support yet."""


@dataclass
class Scope:
    """What is known about the variables at some point inside a formula."""

    naturals: dict = field(default_factory=dict)   # name -> (Lean text, smallest value)
    reals: dict = field(default_factory=dict)      # name -> (Lean text, smallest, largest)
    binders: tuple = ()                            # quantifiers for side conditions

    def natural(self, name, text, low, *binders):
        return Scope({**self.naturals, name: (text, low)}, self.reals, self.binders + binders)


def statement(claim, name="claim"):
    """Return the Lean text of the claim up to, but not including, its proof."""
    return HEADER + _Translator().theorem(claim, name)


def is_translatable(claim):
    try:
        statement(claim)
    except (Untranslatable, FormulaError):
        return False
    return True


class _Translator:
    def __init__(self):
        self.conditions = []

    def theorem(self, claim, name):
        lhs, rhs = parse_claim(claim)
        scope, binders = Scope(), []
        for p in claim["parameters"]:
            text = _name(p["name"])
            low, high = Fraction(repr(p["low"])), Fraction(repr(p["high"]))
            if p["kind"] == "integer":
                first = -(-low.numerator // low.denominator)
                if first < 0:
                    raise Untranslatable("whole-number variables below zero")
                binders.append(f"({text} : ℕ) (h{text} : {first} ≤ {text})")
                scope.naturals[p["name"]] = (text, first)
            else:
                binders.append(f"({text} : ℝ) (l{text} : {_rational(low)} ≤ {text}) "
                               f"(u{text} : {text} ≤ {_rational(high)})")
                scope.reals[p["name"]] = (text, low, high)
        if claim["relation"] == "mod":
            goal = self._congruence(lhs, rhs, claim["modulus"], scope)
        elif claim["relation"] in RELATIONS:
            goal = f"{self.real(lhs, scope)} {RELATIONS[claim['relation']]} {self.real(rhs, scope)}"
        else:
            raise Untranslatable("approximations")
        goals = " ∧\n    ".join([f"({c})" for c in dict.fromkeys(self.conditions)] + [f"({goal})"])
        return f"theorem {name} {' '.join(binders)} :\n    {goals}"

    def _congruence(self, lhs, rhs, modulus, scope):
        if not isinstance(modulus, int) or modulus < 2:
            raise Untranslatable("this modulus")
        try:
            return f"{self.nat(lhs, scope)} ≡ {self.nat(rhs, scope)} [MOD {modulus}]"
        except Untranslatable:
            self.conditions.clear()
            return f"{self.integer(lhs, scope)} ≡ {self.integer(rhs, scope)} [ZMOD {modulus}]"

    def _require(self, scope, condition):
        self.conditions.append("".join(scope.binders) + condition)

    # -- real numbers --------------------------------------------------------

    def real(self, node, scope):
        if isinstance(node, ast.Constant):
            return _rational(Fraction(repr(node.value)))
        if isinstance(node, ast.Name):
            if node.id in scope.naturals:
                return f"(({scope.naturals[node.id][0]} : ℕ) : ℝ)"
            if node.id in scope.reals:
                return scope.reals[node.id][0]
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise Untranslatable(f"the value {node.id}")
        if isinstance(node, ast.UnaryOp):
            inner = self.real(node.operand, scope)
            return f"(-{inner})" if isinstance(node.op, ast.USub) else inner
        if isinstance(node, ast.BinOp):
            return self._real_binary(node, scope)
        return self._real_call(node.func.id, node.args, scope)

    def _real_binary(self, node, scope):
        op, a, b = node.op, node.left, node.right
        if isinstance(op, ast.Pow):
            return self._real_power(a, b, scope)
        if isinstance(op, ast.Mod):
            return f"(({self.nat(node, scope)} : ℕ) : ℝ)"
        left, right = self.real(a, scope), self.real(b, scope)
        if isinstance(op, ast.Div):
            if not _positive(b, scope):
                self._require(scope, f"{right} ≠ 0")
            return f"({left} / {right})"
        sign = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}[type(op)]
        return f"({left} {sign} {right})"

    def _real_power(self, base, exponent, scope):
        text = self.real(base, scope)
        if _is_whole(exponent, scope):
            if _lowest(exponent, scope) is not None and _lowest(exponent, scope) >= 0:
                return f"({text} ^ ({self.nat(exponent, scope)} : ℕ))"
            if not _positive(base, scope):
                self._require(scope, f"{text} ≠ 0")
            return f"({text} ^ ({self.integer(exponent, scope)} : ℤ))"
        if not _positive(base, scope):
            self._require(scope, f"0 < {text}")
        return f"({text} ^ ({self.real(exponent, scope)} : ℝ))"

    def _real_call(self, name, args, scope):
        if name in ("Sum", "Prod"):
            return self._series(name, args, scope, self.real)
        if name == "ContFrac":
            first = self.real(args[0], scope)
            k = _name(args[3].id)
            inner = scope.natural(args[3].id, k, 1, f"∀ {k} : ℕ, 1 ≤ {k} → ")
            a = f"(fun {k} : ℕ => {self.real(args[1], inner)})"
            b = f"(fun {k} : ℕ => {self.real(args[2], inner)})"
            self._require(scope, f"Ramanujan.FractionConverges {a} {b}")
            return f"({first} + Ramanujan.fraction {a} {b})"
        if name in WHOLE_FUNCTIONS:
            return f"(({self.nat_call(name, args, scope)} : ℕ) : ℝ)"
        if name == "zeta" and len(args) == 1:
            low = _lowest(args[0], scope) if _is_whole(args[0], scope) else None
            if low is None or low < 2:
                raise Untranslatable("zeta away from whole numbers above 1")
            return f"(∑' m : ℕ, 1 / ((m : ℝ) + 1) ^ ({self.nat(args[0], scope)} : ℕ))"
        if name == "qpoch":
            return self._q_product(args, scope)
        if name not in REAL_FUNCTIONS:
            raise Untranslatable(f"the function {name}")
        template, condition = REAL_FUNCTIONS[name]
        x = self.real(args[0], scope)
        if condition and not (name in ("sqrt", "log", "gamma", "cbrt") and _positive(args[0], scope)):
            self._require(scope, condition.format(x))
        return template.format(x)

    def _q_product(self, args, scope):
        a, q = self.real(args[0], scope), self.real(args[1], scope)
        factor = f"(1 - {a} * {q} ^ (j : ℕ))"
        if len(args) == 3:
            return f"(∏ j ∈ Finset.range ({self.nat(args[2], scope)}), {factor})"
        self._require(scope, f"Multipliable (fun j : ℕ => {factor})")
        return f"(∏' j : ℕ, {factor})"

    def _series(self, name, args, scope, term):
        body, index, low, high = args[0], args[1].id, args[2], args[3]
        sign, i = "∑" if name == "Sum" else "∏", _name(index)
        start, least = self.nat(low, scope), _lowest(low, scope)
        if isinstance(high, ast.Name) and high.id == "inf":
            # Count from zero and shift, so n = i + start.
            shifted = i if start == "0" else f"({i} + {start})"
            inner = scope.natural(index, shifted, least, f"∀ {i} : ℕ, ")
            text = term(body, inner)
            word = "Summable" if name == "Sum" else "Multipliable"
            if term != self.real:
                raise Untranslatable("infinite sums of whole numbers")
            self._require(scope, f"{word} (fun {i} : ℕ => {text})")
            return f"({sign}' {i} : ℕ, {text})"
        # Icc a b is empty when b < a, as in the checker. An upper limit such as
        # n - 1 is written as Ico a n, because 0 - 1 is 0 for natural numbers.
        top = ast.BinOp(high, ast.Add(), ast.Constant(1))
        if _lowest(top, scope) is None or _lowest(top, scope) < 0:
            raise Untranslatable("this upper limit")
        interval = f"Finset.Ico ({start}) ({self.nat(top, scope)})"
        inner = scope.natural(index, i, least, f"∀ {i} ∈ {interval}, ")
        return f"({sign} {i} ∈ {interval}, {term(body, inner)})"

    # -- whole numbers -------------------------------------------------------

    def nat(self, node, scope):
        """A natural number. Refuses anything that might dip below zero."""
        low = _lowest(node, scope)
        if low is None or low < 0:
            raise Untranslatable("a whole number that might be negative")
        if isinstance(node, ast.Constant):
            return str(node.value)
        if isinstance(node, ast.Name):
            return scope.naturals[node.id][0]
        if isinstance(node, ast.UnaryOp):
            return self.nat(node.operand, scope)
        if isinstance(node, ast.Call):
            if node.func.id in ("Sum", "Prod"):
                return self._series(node.func.id, node.args, scope, self.nat)
            return self.nat_call(node.func.id, node.args, scope)
        op = node.op
        if isinstance(op, ast.Sub) or (isinstance(op, ast.Add) and _dips(node, scope)):
            return self._difference(node, scope)
        a, b = self.nat(node.left, scope), self.nat(node.right, scope)
        if isinstance(op, ast.Div):
            self._require(scope, f"({b}) ∣ ({a})")
            return f"({a} / {b})"
        if isinstance(op, ast.Mod):
            if _lowest(node.right, scope) < 1:
                raise Untranslatable("a remainder by something that might be zero")
            return f"({a} % {b})"
        return f"({a} {{}} {b})".format({ast.Add: "+", ast.Mult: "*", ast.Pow: "^"}[type(op)])

    def _difference(self, node, scope):
        """Collect plus and minus parts, so subtraction happens once, at the end."""
        plus, minus, stack = [], [], [(node, True)]
        while stack:
            item, positive = stack.pop()
            if isinstance(item, ast.BinOp) and isinstance(item.op, (ast.Add, ast.Sub)):
                flip = positive if isinstance(item.op, ast.Add) else not positive
                stack += [(item.right, flip), (item.left, positive)]
            elif isinstance(item, ast.UnaryOp):
                stack.append((item.operand, positive != isinstance(item.op, ast.USub)))
            else:
                (plus if positive else minus).append(item)
        constant = sum(p.value for p in plus if isinstance(p, ast.Constant)) - sum(
            m.value for m in minus if isinstance(m, ast.Constant))
        up = [self.nat(p, scope) for p in plus if not isinstance(p, ast.Constant)]
        down = [self.nat(m, scope) for m in minus if not isinstance(m, ast.Constant)]
        if constant > 0:
            up.append(str(constant))
        elif constant < 0:
            down.append(str(-constant))
        total = " + ".join(up) or "0"
        if not down:
            return total if len(up) == 1 else f"({total})"
        return f"(({total}) - ({' + '.join(down)}))"

    def nat_call(self, name, args, scope):
        if name not in WHOLE_FUNCTIONS:
            raise Untranslatable(f"the function {name} in a whole-number place")
        if name == "sigma":
            if _lowest(args[0], scope) is None or _lowest(args[0], scope) < 1:
                self._require(scope, f"1 ≤ {self.nat(args[0], scope)}")
            order = self.nat(args[1], scope) if len(args) == 2 else "1"
            return f"(ArithmeticFunction.sigma ({order}) ({self.nat(args[0], scope)}))"
        return "(" + WHOLE_FUNCTIONS[name].format(*[f"({self.nat(a, scope)})" for a in args]) + ")"

    def integer(self, node, scope):
        if not _is_whole(node, scope):
            raise Untranslatable("something that might not be a whole number")
        low = _lowest(node, scope)
        if low is not None and low >= 0:
            return f"(({self.nat(node, scope)} : ℕ) : ℤ)"
        if isinstance(node, ast.Constant):
            return f"({node.value} : ℤ)"
        if isinstance(node, ast.UnaryOp):
            inner = self.integer(node.operand, scope)
            return f"(-{inner})" if isinstance(node.op, ast.USub) else inner
        if isinstance(node, ast.BinOp):
            if isinstance(node.op, ast.Pow):
                return f"({self.integer(node.left, scope)} ^ ({self.nat(node.right, scope)} : ℕ))"
            if isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
                sign = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*"}[type(node.op)]
                return f"({self.integer(node.left, scope)} {sign} {self.integer(node.right, scope)})"
        raise Untranslatable("this whole-number expression")


CONSTANTS = {"pi": "Real.pi", "e": "(Real.exp 1)", "catalan": "Ramanujan.catalan",
             "euler_gamma": "Real.eulerMascheroniConstant", "golden": "Real.goldenRatio"}

# Lean text, then the side condition under which it means the usual thing.
REAL_FUNCTIONS = {
    "sqrt": ("(Real.sqrt {0})", "0 ≤ {0}"), "cbrt": ("({0} ^ ((1 : ℝ) / 3))", "0 ≤ {0}"),
    "exp": ("(Real.exp {0})", None), "log": ("(Real.log {0})", "0 < {0}"),
    "sin": ("(Real.sin {0})", None), "cos": ("(Real.cos {0})", None),
    "tan": ("(Real.tan {0})", "Real.cos {0} ≠ 0"), "atan": ("(Real.arctan {0})", None),
    "asin": ("(Real.arcsin {0})", "-1 ≤ {0} ∧ {0} ≤ 1"),
    "acos": ("(Real.arccos {0})", "-1 ≤ {0} ∧ {0} ≤ 1"),
    "sinh": ("(Real.sinh {0})", None), "cosh": ("(Real.cosh {0})", None),
    "tanh": ("(Real.tanh {0})", None), "abs": ("|{0}|", None),
    "floor": ("((⌊{0}⌋ : ℤ) : ℝ)", None), "gamma": ("(Real.Gamma {0})", "0 < {0}"),
}
WHOLE_FUNCTIONS = {
    "factorial": "Nat.factorial {0}", "binomial": "Nat.choose {0} {1}",
    "partitions": "Fintype.card (Nat.Partition {0})", "fibonacci": "Nat.fib {0}",
    "gcd": "Nat.gcd {0} {1}", "sigma": None,
}


def _name(text):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", text):
        raise Untranslatable("this variable name")
    return f"x_{text}"


def _rational(value):
    if value.denominator == 1:
        return f"({value.numerator} : ℝ)"
    return f"(({value.numerator} : ℝ) / {value.denominator})"


def _is_whole(node, scope):
    if isinstance(node, ast.Constant):
        return isinstance(node.value, int)
    if isinstance(node, ast.Name):
        return node.id in scope.naturals
    if isinstance(node, ast.UnaryOp):
        return _is_whole(node.operand, scope)
    if isinstance(node, ast.BinOp):
        if not (_is_whole(node.left, scope) and _is_whole(node.right, scope)):
            return False
        if isinstance(node.op, ast.Div):
            return _always_divides(node, scope)
        return not isinstance(node.op, ast.Pow) or (_lowest(node.right, scope) or -1) >= 0 \
            or _lowest(node.right, scope) == 0
    if node.func.id in ("Sum", "Prod"):
        if isinstance(node.args[3], ast.Name) and node.args[3].id == "inf":
            return False
        inner = scope.natural(node.args[1].id, "i", _lowest(node.args[2], scope) or 0)
        return _is_whole(node.args[0], inner)
    return node.func.id in WHOLE_FUNCTIONS


def _always_divides(node, scope):
    """A quick trial. The statement still demands a proof of divisibility."""
    names = sorted({n.id for n in ast.walk(node) if isinstance(n, ast.Name)})
    if any(isinstance(n, ast.Call) for n in ast.walk(node)) or not set(names) <= set(scope.naturals):
        return False
    from .formula import Evaluator
    for step in range(12):
        env = {name: scope.naturals[name][1] + step * (i + 1) for i, name in enumerate(names)}
        try:
            if not isinstance(Evaluator().value(node, env), int):
                return False
        except ArithmeticError:
            return False
    return True


def _lowest(node, scope):
    """A guaranteed lower bound for a whole-number expression, or None."""
    if not _is_whole_shape(node, scope):
        return None
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        return scope.naturals[node.id][1]
    if isinstance(node, ast.Call):
        if node.func.id == "factorial" and _lowest(node.args[0], scope) is not None:
            return 1
        if node.func.id in ("Sum", "Prod"):
            inner = scope.natural(node.args[1].id, "i", _lowest(node.args[2], scope) or 0)
            low = _lowest(node.args[0], inner)
            return 0 if low is not None and low >= 0 else None
        return 0
    if isinstance(node, ast.UnaryOp):
        if isinstance(node.op, ast.UAdd):
            return _lowest(node.operand, scope)
        return -node.operand.value if isinstance(node.operand, ast.Constant) else None
    linear = _linear(node, scope)
    if linear is not None:
        constant, slopes = linear
        if all(s >= 0 for s in slopes.values()):
            return constant + sum(s * scope.naturals[n][1] for n, s in slopes.items())
        return None
    a, b = _lowest(node.left, scope), _lowest(node.right, scope)
    if isinstance(node.op, ast.Mod):
        return 0 if a is not None and a >= 0 and b is not None and b >= 1 else None
    if isinstance(node.op, ast.Sub):
        return a - node.right.value if a is not None and isinstance(node.right, ast.Constant) else None
    if a is None or b is None:
        return None
    if isinstance(node.op, ast.Add):
        return a + b
    if a < 0 or b < 0:
        return None
    if isinstance(node.op, ast.Mult):
        return a * b
    if isinstance(node.op, ast.Pow):
        return (1 if a >= 1 else 0) if b > 64 or a > 10**6 else min(a**b, a**b if a else 0)
    return 0 if b >= 1 else None  # exact division


def _is_whole_shape(node, scope):
    """Like _is_whole, without asking for lower bounds (which would loop)."""
    if isinstance(node, ast.Constant):
        return isinstance(node.value, int)
    if isinstance(node, ast.Name):
        return node.id in scope.naturals
    if isinstance(node, ast.UnaryOp):
        return _is_whole_shape(node.operand, scope)
    if isinstance(node, ast.BinOp):
        return (_is_whole_shape(node.left, scope) and _is_whole_shape(node.right, scope)
                and (not isinstance(node.op, ast.Div) or _always_divides(node, scope)))
    if node.func.id in ("Sum", "Prod"):
        if isinstance(node.args[3], ast.Name) and node.args[3].id == "inf":
            return False
        inner = scope.natural(node.args[1].id, "i", 0)
        return _is_whole_shape(node.args[0], inner)
    return node.func.id in WHOLE_FUNCTIONS


def _linear(node, scope):
    """Return (constant, slopes) for a linear whole-number expression, or None."""
    if isinstance(node, ast.Constant):
        return node.value, {}
    if isinstance(node, ast.Name):
        return 0, {node.id: 1}
    if isinstance(node, ast.UnaryOp):
        inner = _linear(node.operand, scope)
        if inner is None or isinstance(node.op, ast.UAdd):
            return inner
        return -inner[0], {n: -s for n, s in inner[1].items()}
    if not isinstance(node, ast.BinOp):
        return None
    a, b = _linear(node.left, scope), _linear(node.right, scope)
    if a is None or b is None:
        return None
    if isinstance(node.op, (ast.Add, ast.Sub)):
        sign = 1 if isinstance(node.op, ast.Add) else -1
        slopes = dict(a[1])
        for n, s in b[1].items():
            slopes[n] = slopes.get(n, 0) + sign * s
        return a[0] + sign * b[0], slopes
    if isinstance(node.op, ast.Mult) and (not a[1] or not b[1]):
        scale, (constant, slopes) = (a[0], b) if not a[1] else (b[0], a)
        return scale * constant, {n: scale * s for n, s in slopes.items()}
    return None


def _dips(node, scope):
    """True when some part of a sum might be negative on its own."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub)):
        return isinstance(node.op, ast.Sub) or _dips(node.left, scope) or _dips(node.right, scope)
    low = _lowest(node, scope)
    return low is None or low < 0


def _positive(node, scope):
    """True only when the expression is certainly greater than zero."""
    if _is_whole_shape(node, scope):
        low = _lowest(node, scope)
        return low is not None and low > 0
    if isinstance(node, ast.Constant):
        return node.value > 0
    if isinstance(node, ast.Name):
        if node.id in scope.reals:
            return scope.reals[node.id][1] > 0
        return node.id in ("pi", "e", "golden")
    if isinstance(node, ast.BinOp):
        both = _positive(node.left, scope) and _positive(node.right, scope)
        if isinstance(node.op, (ast.Add, ast.Mult, ast.Div)):
            return both
        return isinstance(node.op, ast.Pow) and _positive(node.left, scope)
    if isinstance(node, ast.Call):
        name = node.func.id
        return name in ("exp", "cosh") or (name in ("sqrt", "cbrt", "gamma")
                                           and _positive(node.args[0], scope))
    return False
