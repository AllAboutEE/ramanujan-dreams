"""Known results, used to measure how well proving works. Two of them are false."""


def _claim(lhs, relation, rhs, *parameters, modulus=None, meaning="", rounds=8):
    names = ("name", "kind", "low", "high")
    return {"title": meaning, "meaning": meaning, "link_to_problem": None, "lhs": lhs, "relation": relation,
            "rhs": rhs, "parameters": [dict(zip(names, p)) for p in parameters], "modulus": modulus,
            "tolerance": None, "rounds": rounds}


CLAIMS = {
    "0001-01-01-1": _claim("Sum(k^3, k, 0, n)", "==", "(n*(n+1)/2)^2", ("n", "integer", 0, 50),
                           meaning="The sum of the first n cubes."),
    "0001-01-01-2": _claim("Sum(x^n, n, 0, inf)", "==", "1/(1-x)", ("x", "real", 0.1, 0.9),
                           meaning="The geometric series."),
    "0001-01-01-3": _claim("Sum(1/n^2, n, 1, inf)", "==", "pi^2/6", meaning="Euler's sum of inverse squares."),
    "0001-01-01-4": _claim("ContFrac(1, 1, 1, k)", "==", "golden",
                           meaning="The golden ratio as a continued fraction."),
    "0001-01-01-5": _claim("partitions(n)", "<=", "partitions(n+1)", ("n", "integer", 0, 50),
                           meaning="The number of partitions never decreases."),
    "0001-01-01-6": _claim("Sum(1/n^2, n, 1, inf)", "==", "pi^2/6+1/1000", rounds=2,
                           meaning="A claimed value for the sum of inverse squares."),
    "0001-01-01-7": _claim("Sum(2^n, n, 0, inf)", "==", "0", rounds=2, meaning="A claimed value for a series."),
}
FALSE = {"0001-01-01-6", "0001-01-01-7"}
