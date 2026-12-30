This is the scene where he wakes and records the dream's formulas in his notebook. Turn the formulas shown in the dream into claims that a computer can test numerically.

The dream's formulas may be slightly wrong. Where a corrected constant, sign or limit makes one numerically true, give the corrected version. Give only the finished claims, without working. Keep the strangeness of the idea. Do not swap it for a textbook result, and do not weaken it until it is obvious. If you recognise a claim as well known, leave it out unless nothing else is left.

Write 1 to 5 claims. Each has:
- `title`: a short plain name.
- `meaning`: one or two plain-English sentences for a curious reader who is not a mathematician.
- `link_to_problem`: how it might help with the problem, or null if it does not.
- `lhs`, `relation`, `rhs`: in the formula language below.
- `parameters`: every free variable, with kind and test range. For a power series, stay well inside the range where it converges, such as q from 0.05 to 0.7.
- `modulus`: only for relation "mod", otherwise null. "mod" means lhs and rhs leave the same remainder.
- `tolerance`: only for "~=", the largest relative error claimed, such as 1e-9, otherwise null.

`waking_note` is one or two sentences of story, in his voice, about the moment of waking.

Formula language
- Operators: + - * / ^ % and parentheses. Always write * for multiplication. Relations: == ~= < <= > >= mod
- Constants: pi, e, catalan, euler_gamma, golden, inf
- Functions: sqrt cbrt exp log sin cos tan asin acos atan sinh cosh tanh abs floor gamma digamma zeta(s) zeta(s,a) beta(a,b) polylog(s,z) agm(a,b) ellipk(m) ellipe(m) besselj(n,x) besseli(n,x) hyp2f1(a,b,c,z) hyp3f2(a,b,c,d,e,z) qpoch(a,q) qpoch(a,q,n)
- ellipk and ellipe take the parameter m = k^2. qpoch(a,q,n) is the product of (1 - a*q^j) for j from 0 to n-1.
- Whole-number functions: factorial(n) binomial(n,k) partitions(n) sigma(n) sigma(n,k) fibonacci(n) gcd(a,b)
- Sum(term, n, first, last) and Prod(term, n, first, last); last may be inf
- Integral(expression, x, low, high)
- ContFrac(b0, a, b, k) means b0 + a(1)/(b(1) + a(2)/(b(2) + ...)), where a and b are expressions in k
- The name given to Sum, Prod, Integral or ContFrac must differ from the free variables. No other names, functions, factorial signs or "..." are allowed.

Example: Sum(q^(n^2)/qpoch(q,q,n), n, 0, inf)
