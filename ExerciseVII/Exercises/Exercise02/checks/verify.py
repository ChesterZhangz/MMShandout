#!/usr/bin/env python3
"""Independent checks for Exercise 02 (概率：条件概率与独立性).

Exact rational arithmetic on random finite probability spaces, exhaustive
enumeration of 0-1 strings, and sympy for the symbolic Bayes identities;
the two exam tasks are recomputed exactly (task 2 symbolically for all p_i).
Run: python3 checks/verify.py
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, factorial
import random

import sympy as sp

random.seed(30)
PASSED = 0


def check(cond, msg):
    global PASSED
    assert cond, msg
    PASSED += 1


def random_space(size, zeros=False):
    w = [random.randint(0 if zeros else 1, 9) for _ in range(size)]
    if sum(w) == 0:
        w[0] = 1
    s = sum(w)
    return {i: F(x, s) for i, x in enumerate(w)}


def P(p, A):
    return sum((p[w] for w in A), F(0))


def rand_event(size):
    return frozenset(i for i in range(size) if random.random() < 0.5)


# ---------- Facts from the definition used in tasks 2-4; Theorem 2.x (total probability) of task 4(a) ----------
for _ in range(300):
    size = random.randint(1, 9)
    p = random_space(size)
    Om = frozenset(range(size))
    A, B = rand_event(size), rand_event(size)
    check(P(p, Om) == 1, "E1(1) P(Omega)=1")
    check(P(p, Om - A) == 1 - P(p, A), "E1(1) complement")
    check(P(p, A & B) <= P(p, A) <= 1 and P(p, A) >= 0, "E1(2) monotone, range")
    check(P(p, A | B) == P(p, A) + P(p, B) - P(p, A & B), "E1(3) addition")
    if P(p, B) > 0:
        q = {w: (p[w] / P(p, B) if w in B else F(0)) for w in Om}
        check(sum(q.values()) == 1 and min(q.values()) >= 0, "E2(1) q is a weight")
        check(P(q, A) == P(p, A & B) / P(p, B), "E2(1) Q(A) = P(A|B)")
    if P(p, A) > 0:
        check(P(p, A & B) == P(p, A) * (P(p, A & B) / P(p, A)), "E2(2) multiplication")
    # random partition into nonempty blocks with positive probability
    k = random.randint(1, size)
    labels = [random.randrange(k) for _ in range(size)]
    blocks = [frozenset(i for i in range(size) if labels[i] == j) for j in range(k)]
    blocks = [b for b in blocks if b]
    total = sum(P(p, b) * (P(p, A & b) / P(p, b)) for b in blocks)
    check(total == P(p, A), "T4(a) total probability")

# ---------- Example 1 (third revision): urn without replacement, A and B independent iff m = n ----------
def urn(m, n):
    balls = ["R"] * m + ["W"] * n
    N = m + n
    om = [(i, j) for i in range(N) for j in range(N) if i != j]
    A = [o for o in om if balls[o[0]] == "R"]
    B = [o for o in om if balls[o[0]] == balls[o[1]]]
    AB = [o for o in A if balls[o[1]] == "R"]
    tot = len(om)
    check(len(om) == N * (N - 1) and len(A) == m * (N - 1), "E1 counts |Omega|, |A|")
    check(len(B) == m * (m - 1) + n * (n - 1) and len(AB) == m * (m - 1), "E1 counts |B|, |AB|")
    return F(len(AB), tot) == F(len(A), tot) * F(len(B), tot)


for m in range(1, 12):
    for n in range(1, 12):
        check(urn(m, n) == (m == n), f"E1 independent iff m=n ({m},{n})")
mm, nn = sp.symbols("m n", positive=True)
NN = mm + nn
lhs = mm * (mm - 1) / (NN * (NN - 1))
rhs = mm / NN * (mm * (mm - 1) + nn * (nn - 1)) / (NN * (NN - 1))
check(sp.simplify(lhs - rhs - mm * nn * (mm - nn) / (NN ** 2 * (NN - 1))) == 0, "E1 difference equals mn(m-n)/(N^2(N-1))")

# ---------- Example 2 (third revision): two schemes with question banks ----------
p1, p2 = sp.symbols("p1 p2", positive=True)
T1 = sp.Rational(1, 2) * p1 ** 2 + sp.Rational(1, 2) * p2 ** 2
T2 = p1 * p2
check(sp.expand(T1 - T2 - (p1 - p2) ** 2 / 2) == 0, "E2 T1-T2 = (p1-p2)^2/2")
check(sp.expand(T1 - ((p1 + p2) / 2) ** 2 - ((p1 - p2) / 2) ** 2) == 0, "E2 dependence of the two answers")
# exact model: bank C uniform, two answers conditionally independent given the bank
for _ in range(200):
    a, b = F(random.randint(1, 19), 20), F(random.randint(1, 19), 20)
    om = {}
    for bank, q in (("A", a), ("B", b)):
        for e1, e2 in product((0, 1), repeat=2):
            om[(bank, e1, e2)] = F(1, 2) * (q if e1 else 1 - q) * (q if e2 else 1 - q)
    check(sum(om.values()) == 1, "E2 weights")
    G = [w for w in om if w[1] == w[2] == 1]
    E1 = [w for w in om if w[1] == 1]
    E2 = [w for w in om if w[2] == 1]
    check(P(om, G) == (a * a + b * b) / 2, "E2 T1")
    check(P(om, E1) == P(om, E2) == (a + b) / 2, "E2 each answer (p1+p2)/2")
    check((P(om, G) == P(om, E1) * P(om, E2)) == (a == b), "E2 independent iff p1=p2")
    check((P(om, G) > a * b) == (a != b) and P(om, G) >= a * b, "E2 comparison")

# ---------- Definition of trials and Example 3 ----------
for n in range(1, 8):
    for pp in (F(1, 3), F(2, 7), F(1, 2), F(5, 6)):
        Om = list(product((0, 1), repeat=n))
        wt = {w: pp ** sum(w) * (1 - pp) ** (n - sum(w)) for w in Om}
        check(sum(wt.values()) == 1, "def trials: weights sum to 1")
        for m in range(1, n + 1):
            for I in combinations(range(n), m):
                AI = [w for w in Om if all(w[i] == 1 for i in I)]
                check(P(wt, AI) == pp ** m, "E3 P(A_I) = p^m")
        for k in range(n + 1):
            check(P(wt, [w for w in Om if sum(w) == k]) == comb(n, k) * pp ** k * (1 - pp) ** (n - k), "E3 binomial")

# ---------- Task 4 (old 30-3): Bayes ----------
for _ in range(200):
    size = random.randint(2, 9)
    p = random_space(size)
    k = random.randint(2, size)
    labels = list(range(k)) + [random.randrange(k) for _ in range(size - k)]
    random.shuffle(labels)
    blocks = [frozenset(i for i in range(size) if labels[i] == j) for j in range(k)]
    A = rand_event(size)
    if P(p, A) == 0:
        continue
    denom = sum(P(p, b) * (P(p, A & b) / P(p, b)) for b in blocks)
    for b in blocks:
        check(P(p, A & b) / P(p, A) == P(p, b) * (P(p, A & b) / P(p, b)) / denom, "P3(a) Bayes")
r, s, f = sp.symbols("r s f", positive=True)
PT = r * s + (1 - r) * f
post = r * s / PT
check(sp.simplify(post / (1 - post) - r / (1 - r) * s / f) == 0, "P3(b) odds identity")
for _ in range(300):
    rv = F(random.randint(1, 99), 100)
    sv = F(random.randint(1, 100), 100)
    fv = F(random.randint(1, 99), 100)
    pv = rv * sv / (rv * sv + (1 - rv) * fv)
    check((pv > rv) == (sv > fv), "P3(b) P(D|T)>r iff s>f")
sv, fv = F(95, 100), F(2, 100)
rv = F(1, 1000)
pv = rv * sv / (rv * sv + (1 - rv) * fv)
check(pv == F(95, 2093) and pv < F(5, 100), "P3(c) r=0.001 gives 95/2093 < 0.05")
check(rv / (1 - rv) * sv / fv == F(95, 1998), "P3(c) odds 95/1998")
thr = F(2, 97)
check(fv / (sv + fv) == thr, "P3(c) threshold f/(s+f) = 2/97")
for num in range(1, 1000):
    rv = F(num, 1000)
    pv = rv * sv / (rv * sv + (1 - rv) * fv)
    check((pv >= F(1, 2)) == (rv >= thr), "P3(c) P(D|T) >= 1/2 iff r >= 2/97")
rv = thr
check(rv * sv / (rv * sv + (1 - rv) * fv) == F(1, 2), "P3(c) endpoint attained")

# ---------- Task 3 (old 30-4): independence; old counterexamples kept as checks of exam task 2 ----------
for _ in range(300):
    # build independent A, B on a product space
    a, b = F(random.randint(0, 6), 6), F(random.randint(0, 7), 7)
    p = {(x, y): (a if x else 1 - a) * (b if y else 1 - b) for x in (0, 1) for y in (0, 1)}
    Om = set(p)
    A = {w for w in Om if w[0] == 1}
    B = {w for w in Om if w[1] == 1}
    check(P(p, A & B) == P(p, A) * P(p, B), "P4 A,B independent")
    for X, Y in ((A, Om - B), (Om - A, B), (Om - A, Om - B)):
        check(P(p, X & Y) == P(p, X) * P(p, Y), "P4(a) complements independent")
    if P(p, B) > 0:
        check(P(p, A & B) / P(p, B) == P(p, A), "P4(a) P(A|B)=P(A)")
# counterexample 1: two fair coins
Om = list(product((0, 1), repeat=2))
q = {w: F(1, 4) for w in Om}
A1 = {w for w in Om if w[0] == 1}
B1 = {w for w in Om if w[1] == 1}
C1 = {w for w in Om if w[0] == w[1]}
for X, Y in ((A1, B1), (A1, C1), (B1, C1)):
    check(P(q, X & Y) == P(q, X) * P(q, Y) == F(1, 4), "P4(b) pairwise independent")
check(P(q, A1 & B1 & C1) == F(1, 4) != F(1, 8), "P4(b) not mutually independent")
# counterexample 2
q8 = {w: F(1, 8) for w in range(1, 9)}
A2, B2, C2 = {1, 2, 3, 4}, {1, 5, 6, 7}, {1, 5, 6, 8}
check(P(q8, A2) == P(q8, B2) == P(q8, C2) == F(1, 2), "P4(b) each 1/2")
check(P(q8, A2 & B2 & C2) == F(1, 8) == P(q8, A2) * P(q8, B2) * P(q8, C2), "P4(b) triple product holds")
check(P(q8, A2 & B2) == F(1, 8) != F(1, 4), "P4(b) A,B not independent")
# (c) complements of mutually independent events; union formula
for _ in range(100):
    n = random.randint(2, 4)
    probs = [F(random.randint(0, 5), 5) for _ in range(n)]
    Om = list(product((0, 1), repeat=n))
    wt = {}
    for w in Om:
        v = F(1)
        for i in range(n):
            v *= probs[i] if w[i] else 1 - probs[i]
        wt[w] = v
    ev = [{w for w in Om if w[i] == 1} for i in range(n)]
    allw = set(Om)
    ev2 = [allw - ev[0]] + ev[1:]
    for m in range(2, n + 1):
        for I in combinations(range(n), m):
            inter = set.intersection(*[ev2[i] for i in I])
            prod_ = F(1)
            for i in I:
                prod_ *= P(wt, ev2[i])
            check(P(wt, inter) == prod_, "P4(c) complement keeps mutual independence")
    U = set().union(*ev)
    prod_ = F(1)
    for i in range(n):
        prod_ *= 1 - probs[i]
    check(P(wt, U) == 1 - prod_, "P4(c) union formula")

# ---------- Task 5 (old 30-5): problem of points ----------
def match_prob(a, b, pp, memo=None):
    """Exact probability that A reaches a wins before B reaches b wins."""
    if memo is None:
        memo = {}
    if a == 0:
        return F(1)
    if b == 0:
        return F(0)
    key = (a, b)
    if key not in memo:
        memo[key] = pp * match_prob(a - 1, b, pp, memo) + (1 - pp) * match_prob(a, b - 1, pp, memo)
    return memo[key]


def formula(a, b, pp):
    N = a + b - 1
    return sum(comb(N, j) * pp ** j * (1 - pp) ** (N - j) for j in range(a, N + 1))


def E_event_prob(a, b, n, pp):
    tot = F(0)
    for w in product((0, 1), repeat=n):
        wins_a = wins_b = 0
        inE = False
        for t in range(n):
            if w[t]:
                wins_a += 1
            else:
                wins_b += 1
            if wins_a == a and wins_b < b:
                inE = True
                break
            if wins_b >= b:
                break
        if inE:
            tot += pp ** sum(w) * (1 - pp) ** (n - sum(w))
    return tot


for pp in (F(1, 2), F(1, 3), F(3, 5)):
    for a in range(1, 6):
        for b in range(1, 6):
            fm = formula(a, b, pp)
            check(match_prob(a, b, pp) == fm, "P5(a) formula equals actual match probability")
            check(match_prob(a, b, pp) + (1 - match_prob(a, b, pp)) == 1, "P5(a) complementary")
            N = a + b - 1
            if N <= 7:
                for n in range(N, N + 3):
                    check(E_event_prob(a, b, n, pp) == fm, "P5(a) P(E_n) independent of n")
            # characterization: E_n = at least a ones among the first N
            if N <= 6:
                for w in product((0, 1), repeat=N):
                    wa = wb = 0
                    inE = False
                    for t in range(N):
                        wa += w[t]
                        wb += 1 - w[t]
                        if wa == a and wb < b:
                            inE = True
                            break
                        if wb >= b:
                            break
                    check(inE == (sum(w) >= a), "P5(a) E_n iff >= a ones in first N")
                    check((sum(w) >= a) != (N - sum(w) >= b), "P5(a) exactly one player reaches target")
for a in range(1, 9):
    for b in range(1, 9):
        v = formula(a, b, F(1, 2))
        if a < b:
            check(v > F(1, 2), "P5(b) a<b gives share > 1/2")
            N = a + b - 1
            check(v - (1 - v) == F(sum(comb(N, j) for j in range(a, b)), 2 ** N), "P5(b) difference")
        if a == b:
            check(v == F(1, 2), "P5(b) a=b gives 1/2")
check(formula(2, 3, F(1, 2)) == F(11, 16), "P5(c) share 11/16")
check(1 - formula(2, 3, F(1, 2)) == F(5, 16), "P5(c) B's share 5/16 > 0")
check(F(comb(4, 2) + comb(4, 3) + comb(4, 4), 16) == F(11, 16), "P5(c) explicit sum")

# ---------- Exam task 1: 2025金山一模·T11 ----------
sols = []
for n in range(2, 16):
    Om = list(product((0, 1), repeat=n))
    A = {w for w in Om if 0 < sum(w) < n}
    B = {w for w in Om if sum(w) <= 1}
    Pr = lambda E: F(len(E), 2 ** n)
    check(Pr(A) == 1 - F(2, 2 ** n) and Pr(B) == F(n + 1, 2 ** n) and Pr(A & B) == F(n, 2 ** n), "T1 probabilities")
    if Pr(A & B) == Pr(A) * Pr(B):
        sols.append(n)
    check((Pr(A & B) == Pr(A) * Pr(B)) == (2 ** (n - 1) == n + 1), "T1 independence iff 2^(n-1) = n+1")
check(sols == [3], "T1 = 3")
check(all(2 ** (n - 1) > n + 1 for n in range(4, 200)), "T1 2^(n-1) > n+1 for n >= 4")

# ---------- Exam task 2: 2025徐汇一模·T19 ----------
p1, p2, p3 = sp.symbols("p1 p2 p3", positive=True)
ps = [p1, p2, p3]
T1 = 0
for w in product((0, 1), repeat=3):
    if sum(w) >= 2:
        term = 1
        for i in range(3):
            term *= ps[i] if w[i] else 1 - ps[i]
        T1 += term
T2 = sp.Rational(1, 3) * sum(ps[i] * ps[j] for i, j in combinations(range(3), 2))
check(sp.expand(T1 - (p1 * p2 + p2 * p3 + p3 * p1 - 2 * p1 * p2 * p3)) == 0, "T2(a) T1 formula")
check(sp.expand(T1 - T2 - sp.Rational(2, 3) * (p1 * p2 * (1 - p3) + p2 * p3 * (1 - p1) + p3 * p1 * (1 - p2))) == 0, "T2(b) difference identity")
for _ in range(2000):
    vals = {p1: F(random.randint(1, 999), 1000), p2: F(random.randint(1, 999), 1000), p3: F(random.randint(1, 999), 1000)}
    check(T1.subs(vals) > T2.subs(vals), "T2(b) T1 > T2")
# Task 3(b) counterexample: pairwise but not mutually independent; union formula fails
Pr = lambda E: F(len(E), 4)
A, B, C = {1, 2}, {1, 3}, {1, 4}
check(all(Pr(X & Y) == Pr(X) * Pr(Y) == F(1, 4) for X, Y in [(A, B), (A, C), (B, C)]), "P3(b) pairwise independent")
check(Pr(A | B | C) == 1 != 1 - (1 - F(1, 2)) ** 3 == F(7, 8), "P3(b) union formula fails")
check(Pr(A & B & C) == F(1, 4) != F(1, 8), "P3(b) not mutually independent")
# ---------- Fifth revision (2026-11-12) ----------
# Exam task 1: the bound 2^(n-1) > n+1 for n >= 4 from the binomial theorem (no induction)
for n in range(4, 200):
    three = 1 + comb(n - 1, 1) + comb(n - 1, 2)
    check(2 ** (n - 1) >= three == n + (n - 1) * (n - 2) // 2, "T1 binomial lower bound")
    check(three >= n + 3 > n + 1, "T1 n + (n-1)(n-2)/2 >= n+3")
# Task 4(b): g(x) = x/(1-x) is strictly increasing on (0,1): g(y)-g(x) = (y-x)/((1-x)(1-y))
for _ in range(500):
    x, y = sorted(F(random.randint(1, 999), 1000) for _ in range(2))
    if x == y:
        continue
    g = lambda z: z / (1 - z)
    check(g(y) - g(x) == (y - x) / ((1 - x) * (1 - y)) and g(y) > g(x), "P4(b) g strictly increasing")
# Task 5(a): B wins iff E_n does not occur; (b): p(omega) = p_N(u) p_{n-N}(v)
def B_wins(w, a, b):
    wa = wb = 0
    for e in w:
        if e:
            wa += 1
        else:
            wb += 1
        if wa == a:
            return False
        if wb == b:
            return True
    return None


for pp in (F(1, 2), F(2, 7)):
    for a in range(1, 4):
        for b in range(1, 4):
            N = a + b - 1
            for n in range(N, N + 3):
                for w in product((0, 1), repeat=n):
                    check(B_wins(w, a, b) is not None, "P5(a) the match is decided within N games")
                    check(B_wins(w, a, b) == (sum(w[:N]) < a), "P5(a) B wins iff fewer than a ones among first N")
                    u, v = w[:N], w[N:]
                    pw = pp ** sum(w) * (1 - pp) ** (n - sum(w))
                    pu = pp ** sum(u) * (1 - pp) ** (N - sum(u))
                    pv = pp ** sum(v) * (1 - pp) ** (n - N - sum(v))
                    check(pw == pu * pv, "P5(b) p(omega) = p_N(u) p_{n-N}(v)")

print(f"Exercise 02: all {PASSED} checks passed.")
