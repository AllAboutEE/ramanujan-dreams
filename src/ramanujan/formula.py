"""The small formula language that claims are written in.

Formulas come from a language model, so they are untrusted text. They are
parsed to a syntax tree, checked against an allowlist, and walked by the
evaluator below. Nothing here calls eval, exec, getattr on input, or sympify.
"""

import ast
import math

import mpmath
from mpmath import mp, mpf

MAX_LENGTH = 600
MAX_NODES = 250
MAX_EXACT_BITS = 200_000
MAX_PARTITION = 5000
DIRECT_TERMS = 2000


class FormulaError(ValueError):
    """The text is not a formula in this language."""


class Undefined(ArithmeticError):
    """The formula has no value at this point, such as a pole."""


class Unreliable(ArithmeticError):
    """A value could not be computed to a trustworthy accuracy."""


CONSTANTS = {
    "pi": (lambda: +mp.pi, r"\pi"),
    "e": (lambda: +mp.e, "e"),
    "catalan": (lambda: +mp.catalan, "G"),
    "euler_gamma": (lambda: +mp.euler, r"\gamma"),
    "golden": (lambda: +mp.phi, r"\varphi"),
    "inf": (lambda: mp.inf, r"\infty"),
}

# name: (fewest arguments, most arguments, implementation)
REAL_FUNCTIONS = {
    "sqrt": (1, 1, lambda x: mp.sqrt(x)),
    "cbrt": (1, 1, lambda x: mp.cbrt(x)),
    "exp": (1, 1, lambda x: mp.exp(x)),
    "log": (1, 1, lambda x: mp.log(x)),
    "sin": (1, 1, lambda x: mp.sin(x)),
    "cos": (1, 1, lambda x: mp.cos(x)),
    "tan": (1, 1, lambda x: mp.tan(x)),
    "asin": (1, 1, lambda x: mp.asin(x)),
    "acos": (1, 1, lambda x: mp.acos(x)),
    "atan": (1, 1, lambda x: mp.atan(x)),
    "sinh": (1, 1, lambda x: mp.sinh(x)),
    "cosh": (1, 1, lambda x: mp.cosh(x)),
    "tanh": (1, 1, lambda x: mp.tanh(x)),
    "abs": (1, 1, lambda x: abs(x)),
    "floor": (1, 1, lambda x: int(mp.floor(x))),  # exact, so it can index and count
    "gamma": (1, 1, lambda x: mp.gamma(x)),
    "digamma": (1, 1, lambda x: mp.digamma(x)),
    "zeta": (1, 2, lambda *a: mp.zeta(*a)),
    "beta": (2, 2, lambda a, b: mp.beta(a, b)),
    "polylog": (2, 2, lambda s, z: mp.polylog(s, z)),
    "agm": (2, 2, lambda a, b: mp.agm(a, b)),
    "ellipk": (1, 1, lambda m: mp.ellipk(m)),
    "ellipe": (1, 1, lambda m: mp.ellipe(m)),
    "besselj": (2, 2, lambda n, x: mp.besselj(n, x)),
    "besseli": (2, 2, lambda n, x: mp.besseli(n, x)),
    "hyp2f1": (4, 4, lambda a, b, c, z: mp.hyp2f1(a, b, c, z)),
    "hyp3f2": (6, 6, lambda a, b, c, d, f, z: mp.hyp3f2(a, b, c, d, f, z)),
    "qpoch": (2, 3, lambda a, q, n=None: mp.qp(a, q) if n is None else mp.qp(a, q, n)),
}

_partition_table = [1]


def partitions(n):
    if n < 0:
        return 0
    if n > MAX_PARTITION:
        raise Unreliable("partition argument is too large")
    while len(_partition_table) <= n:
        m = len(_partition_table)
        total, k = 0, 1
        while k * (3 * k - 1) // 2 <= m:
            sign = 1 if k % 2 else -1
            total += sign * _partition_table[m - k * (3 * k - 1) // 2]
            other = m - k * (3 * k + 1) // 2
            if other >= 0:
                total += sign * _partition_table[other]
            k += 1
        _partition_table.append(total)
    return _partition_table[n]


def sigma(n, k=1):
    if n < 1:
        raise Undefined("sigma needs a positive integer")
    if n > 10**9 or not 0 <= k <= 50:
        raise Unreliable("sigma argument is too large")
    total = 0
    for d in range(1, math.isqrt(n) + 1):
        if n % d == 0:
            total += d**k
            if d * d != n:
                total += (n // d) ** k
    return total


def _factorial(n):
    if n < 0:
        raise Undefined("factorial of a negative integer")
    if n > 5000:
        raise Unreliable("factorial argument is too large")
    return math.factorial(n)


def _binomial(n, k):
    if n < 0:
        raise Undefined("binomial of a negative integer")
    if n > 20000:
        raise Unreliable("binomial argument is too large")
    return math.comb(n, k) if 0 <= k <= n else 0


def _fibonacci(n):
    if n < 0 or n > 20000:
        raise Unreliable("fibonacci argument is out of range")
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# These take whole numbers and return exact whole numbers.
INTEGER_FUNCTIONS = {
    "factorial": (1, 1, _factorial),
    "binomial": (2, 2, _binomial),
    "partitions": (1, 1, partitions),
    "sigma": (1, 2, sigma),
    "fibonacci": (1, 1, _fibonacci),
    "gcd": (2, 2, math.gcd),
}

BINDERS = ("Sum", "Prod", "Integral", "ContFrac")
RESERVED = {*CONSTANTS, *REAL_FUNCTIONS, *INTEGER_FUNCTIONS, *BINDERS}
OPERATORS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod)


def parse(text, parameters=()):
    """Return a checked syntax tree, or raise FormulaError."""
    if len(text) > MAX_LENGTH:
        raise FormulaError("formula is too long")
    try:
        tree = ast.parse(text.strip().replace("^", "**"), mode="eval").body
    except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
        raise FormulaError(f"cannot read formula: {type(error).__name__}") from None
    if sum(1 for _ in ast.walk(tree)) > MAX_NODES:
        raise FormulaError("formula is too complicated")
    for name in parameters:
        if not name.isidentifier() or name in RESERVED:
            raise FormulaError(f"{name!r} cannot be used as a variable")
    _validate(tree, frozenset(parameters))
    return tree


def _validate(node, names):
    if isinstance(node, ast.Constant):
        if type(node.value) not in (int, float):
            raise FormulaError("only numbers are allowed as constants")
    elif isinstance(node, ast.Name):
        if node.id not in names and node.id not in CONSTANTS:
            raise FormulaError(f"unknown name {node.id!r}")
    elif isinstance(node, ast.UnaryOp):
        if not isinstance(node.op, (ast.USub, ast.UAdd)):
            raise FormulaError("operator is not allowed")
        _validate(node.operand, names)
    elif isinstance(node, ast.BinOp):
        if not isinstance(node.op, OPERATORS):
            raise FormulaError("operator is not allowed")
        _validate(node.left, names)
        _validate(node.right, names)
    elif isinstance(node, ast.Call):
        _validate_call(node, names)
    else:
        raise FormulaError(f"{type(node).__name__} is not allowed")


def _validate_call(node, names):
    if not isinstance(node.func, ast.Name) or node.keywords:
        raise FormulaError("only plain function calls are allowed")
    name, args = node.func.id, node.args
    if name in BINDERS:
        if len(args) != 4:
            raise FormulaError(f"{name} takes 4 arguments")
        index = args[3] if name == "ContFrac" else args[1]
        if not isinstance(index, ast.Name) or index.id in RESERVED or index.id in names:
            raise FormulaError(f"{name} needs a new variable name")
        inner = names | {index.id}
        if name == "ContFrac":
            _validate(args[0], names)
            _validate(args[1], inner)
            _validate(args[2], inner)
        else:
            _validate(args[0], inner)
            _validate(args[2], names)
            _validate(args[3], names)
        return
    table = REAL_FUNCTIONS.get(name) or INTEGER_FUNCTIONS.get(name)
    if table is None:
        raise FormulaError(f"unknown function {name!r}")
    if not table[0] <= len(args) <= table[1]:
        raise FormulaError(f"wrong number of arguments for {name}")
    for arg in args:
        _validate(arg, names)


def _whole(value):
    if isinstance(value, int):
        return value
    if isinstance(value, mpmath.mpc):
        if value.imag != 0:
            raise Undefined("a whole number was needed")
        value = value.real
    if not mp.isfinite(value):
        raise Undefined("a finite whole number was needed")
    nearest = int(mp.nint(value))
    if abs(value - nearest) > mpf(10) ** (-mp.dps // 2):
        raise Undefined("a whole number was needed")
    return nearest


class Evaluator:
    """Walks a checked tree. `depth` controls how far continued fractions go.

    Whole numbers stay exact Python integers until something makes them real,
    which is what lets congruences be tested exactly.
    """

    def __init__(self, depth=400):
        self.depth = depth

    def value(self, node, env):
        try:
            result = self._eval(node, env)
        except ZeroDivisionError:
            raise Undefined("division by zero") from None
        except mpmath.libmp.NoConvergence:
            raise Unreliable("did not converge") from None
        except (OverflowError, ValueError, TypeError) as error:
            raise Undefined(type(error).__name__) from None
        if not isinstance(result, int) and not mp.isfinite(result):
            raise Undefined("value is infinite or not a number")
        return result

    def _eval(self, node, env):
        if isinstance(node, ast.Constant):
            # Go through the literal so 0.1 means one tenth, not a rounded float.
            return node.value if isinstance(node.value, int) else mpf(repr(node.value))
        if isinstance(node, ast.Name):
            return env[node.id] if node.id in env else CONSTANTS[node.id][0]()
        if isinstance(node, ast.UnaryOp):
            value = self._eval(node.operand, env)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            return self._binary(node, env)
        name, args = node.func.id, node.args
        if name in BINDERS:
            return getattr(self, "_" + name.lower())(args, env)
        values = [self._eval(arg, env) for arg in args]
        if name in INTEGER_FUNCTIONS:
            return INTEGER_FUNCTIONS[name][2](*[_whole(v) for v in values])
        return REAL_FUNCTIONS[name][2](*[mp.convert(v) for v in values])

    def _binary(self, node, env):
        a, b = self._eval(node.left, env), self._eval(node.right, env)
        op, exact = node.op, isinstance(a, int) and isinstance(b, int)
        if isinstance(op, ast.Add):
            return a + b
        if isinstance(op, ast.Sub):
            return a - b
        if isinstance(op, ast.Mult):
            return a * b
        if isinstance(op, ast.Mod):
            return a % b
        if isinstance(op, ast.Div):
            if exact:
                return a // b if a % b == 0 else mpf(a) / b
            return mp.convert(a) / b
        if exact and a in (1, -1):  # signs such as (-1)^k stay exact for negative k too
            return -1 if a == -1 and b % 2 else 1
        if exact and b >= 0:
            if a in (0, 1):
                return a**b if b < 2 else a
            if a == -1:
                return -1 if b % 2 else 1
            if a.bit_length() * b <= MAX_EXACT_BITS:
                return a**b
        if a == 0 and mp.re(b) < 0:
            raise Undefined("zero to a negative power")
        return mp.power(a, b)

    def _bounds(self, args, env):
        low, high = _whole(self._eval(args[2], env)), self._eval(args[3], env)
        if isinstance(high, mpf) and high == mp.inf:
            return low, None
        return low, _whole(high)

    def _sum(self, args, env):
        return self._series(args, env, 0, lambda t, v: t + v, lambda v: abs(v), mp.nsum)

    def _prod(self, args, env):
        return self._series(args, env, 1, lambda t, v: t * v, lambda v: abs(v - 1), mp.nprod)

    def _series(self, args, env, start, combine, size, accelerate):
        body, index = args[0], args[1].id
        low, high = self._bounds(args, env)

        def term(n):
            return self._eval(body, {**env, index: n})

        if high is not None:
            if high - low > 20000:
                raise Unreliable("too many terms")
            total = start
            for n in range(low, high + 1):
                total = combine(total, term(n))
            return total

        total, quiet, marks = mpf(start), 0, []
        for count in range(1, DIRECT_TERMS + 1):
            value = term(low + count - 1)
            total = combine(total, value)
            if total == 0 and accelerate == mp.nprod:
                return total
            quiet = quiet + 1 if size(value) <= mp.eps * (abs(total) or 1) else 0
            if quiet >= 8 and count >= 30:
                return total
            if count in (DIRECT_TERMS // 4, DIRECT_TERMS // 2, DIRECT_TERMS):
                marks.append(total)
        # Slow series: extrapolate, then insist that the plain partial sums
        # really are closing in on the extrapolated value. Without this,
        # extrapolation happily assigns values to divergent series.
        limit = accelerate(lambda n: mp.convert(term(int(n))), [low, mp.inf])
        if not mp.isfinite(limit):
            raise Unreliable("series does not converge")
        gaps = [abs(mark - limit) for mark in marks]
        if not (gaps[1] <= 0.8 * gaps[0] and gaps[2] <= 0.8 * gaps[1]):
            raise Unreliable("partial sums do not settle")
        return limit

    def _integral(self, args, env):
        body, index = args[0], args[1].id
        low, high = self._eval(args[2], env), self._eval(args[3], env)
        value, error = mp.quad(
            lambda x: mp.convert(self._eval(body, {**env, index: x})), [low, high], error=True
        )
        if not mp.isfinite(value) or error > mpf(10) ** -10 * max(1, abs(value)):
            raise Unreliable("integral could not be computed accurately")
        return value

    def _contfrac(self, args, env):
        """ContFrac(b0, a, b, k) = b0 + a(1)/(b(1) + a(2)/(b(2) + ...))"""
        first, index = self._eval(args[0], env), args[3].id
        tail = mpf(0)
        for k in range(self.depth, 0, -1):
            inner = {**env, index: k}
            tail = self._eval(args[1], inner) / (self._eval(args[2], inner) + tail)
        return first + tail


def is_plain_arithmetic(node):
    """True when a formula has no functions or named constants at all."""
    return not any(isinstance(n, (ast.Call, ast.Name)) for n in ast.walk(node))


def normal_form(node):
    """A text form that ignores the order of sums and products."""
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Mult)):
        kind, parts, stack = type(node.op), [], [node]
        while stack:
            item = stack.pop()
            if isinstance(item, ast.BinOp) and isinstance(item.op, kind):
                stack += [item.left, item.right]
            else:
                parts.append(normal_form(item))
        return f"{kind.__name__}({','.join(sorted(parts))})"
    if isinstance(node, ast.BinOp):
        return f"{type(node.op).__name__}({normal_form(node.left)},{normal_form(node.right)})"
    if isinstance(node, ast.UnaryOp):
        return f"{type(node.op).__name__}({normal_form(node.operand)})"
    if isinstance(node, ast.Call):
        return f"{node.func.id}({','.join(normal_form(a) for a in node.args)})"
    return node.id if isinstance(node, ast.Name) else repr(node.value)


# The page shows LaTeX made from the same tree that was tested, so what a
# reader sees is always exactly what was checked.

_LATEX_NAMES = {
    "log": r"\log", "exp": r"\exp", "sin": r"\sin", "cos": r"\cos", "tan": r"\tan",
    "asin": r"\arcsin", "acos": r"\arccos", "atan": r"\arctan", "sinh": r"\sinh",
    "cosh": r"\cosh", "tanh": r"\tanh", "gamma": r"\Gamma", "digamma": r"\psi",
    "zeta": r"\zeta", "beta": r"\mathrm{B}", "ellipk": "K", "ellipe": "E",
    "partitions": "p", "gcd": r"\gcd",
}
_GREEK = {"alpha", "theta", "lambda", "mu", "nu", "rho", "tau", "phi", "delta", "epsilon"}


def latex(node, level=0):
    text, own = _latex(node)
    return rf"\left({text}\right)" if own < level else text


def _latex(node):
    """Return (text, binding strength): 1 sum, 2 product, 3 power, 4 atom."""
    if isinstance(node, ast.Constant):
        text = repr(node.value)
        if "e" in text:
            mantissa, power = text.split("e")
            return rf"{mantissa} \cdot 10^{{{int(power)}}}", 2
        return text, 4
    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id][1], 4
        if node.id in _GREEK:
            return "\\" + node.id, 4
        return (node.id if len(node.id) == 1 else rf"\mathrm{{{node.id}}}".replace("_", r"\_")), 4
    if isinstance(node, ast.UnaryOp):
        sign = "-" if isinstance(node.op, ast.USub) else "+"
        return sign + latex(node.operand, 2), 1
    if isinstance(node, ast.BinOp):
        op, a, b = node.op, node.left, node.right
        if isinstance(op, ast.Add):
            return f"{latex(a, 1)} + {latex(b, 1 if not isinstance(b, ast.UnaryOp) else 2)}", 1
        if isinstance(op, ast.Sub):
            return f"{latex(a, 1)} - {latex(b, 2)}", 1
        if isinstance(op, ast.Mod):
            return rf"{latex(a, 2)} \bmod {latex(b, 3)}", 1
        if isinstance(op, ast.Div):
            return rf"\frac{{{latex(a)}}}{{{latex(b)}}}", 2.5
        if isinstance(op, ast.Pow):
            return f"{latex(a, 4)}^{{{latex(b)}}}", 3
        joiner = r" \cdot " if latex(b, 2)[:1].isdigit() else r" \, "
        return latex(a, 2) + joiner + latex(b, 2), 2
    name, args = node.func.id, node.args
    if name in ("Sum", "Prod"):
        symbol = r"\sum" if name == "Sum" else r"\prod"
        return (rf"{symbol}_{{{latex(args[1])}={latex(args[2])}}}^{{{latex(args[3])}}} "
                f"{latex(args[0], 2)}"), 1.5
    if name == "Integral":
        return (rf"\int_{{{latex(args[2])}}}^{{{latex(args[3])}}} {latex(args[0], 2)} \, "
                f"d{latex(args[1])}"), 1.5
    if name == "ContFrac":
        k = latex(args[3])
        return (rf"{latex(args[0], 1)} + \underset{{{k}=1}}{{\overset{{\infty}}{{\mathrm{{K}}}}}} "
                rf"\frac{{{latex(args[1])}}}{{{latex(args[2])}}}"), 1
    if name == "sqrt":
        return rf"\sqrt{{{latex(args[0])}}}", 4
    if name == "cbrt":
        return rf"\sqrt[3]{{{latex(args[0])}}}", 4
    if name == "abs":
        return rf"\left|{latex(args[0])}\right|", 4
    if name == "floor":
        return rf"\left\lfloor {latex(args[0])} \right\rfloor", 4
    if name == "factorial":
        return f"{latex(args[0], 4)}!", 3
    if name == "binomial":
        return rf"\binom{{{latex(args[0])}}}{{{latex(args[1])}}}", 4
    if name == "fibonacci":
        return f"F_{{{latex(args[0])}}}", 4
    if name == "qpoch":
        tail = latex(args[2]) if len(args) == 3 else r"\infty"
        return rf"\left({latex(args[0])};{latex(args[1])}\right)_{{{tail}}}", 4
    if name == "sigma":
        order = latex(args[1]) if len(args) == 2 else "1"
        return rf"\sigma_{{{order}}}\left({latex(args[0])}\right)", 4
    if name == "polylog":
        return rf"\mathrm{{Li}}_{{{latex(args[0])}}}\left({latex(args[1])}\right)", 4
    if name in ("besselj", "besseli"):
        return rf"{name[-1].upper()}_{{{latex(args[0])}}}\left({latex(args[1])}\right)", 4
    shown = _LATEX_NAMES.get(name, rf"\operatorname{{{name}}}")
    return rf"{shown}\left({', '.join(latex(a) for a in args)}\right)", 4
