#!/usr/bin/env python3
"""Independent checks for Exercise 01 (计数原理与二项式定理).

Every numerical claim, identity, counterexample and threshold in the examples
and tasks is checked by exhaustive enumeration or exact rational arithmetic.
Run: python3 checks/verify.py
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, factorial
import random

random.seed(29)
PASSED = 0


def check(cond, msg):
    global PASSED
    assert cond, msg
    PASSED += 1


def subsets(n, k):
    return list(combinations(range(1, n + 1), k))


# ---------- Example 1: 0-1 strings and subsets ----------
for n in range(1, 11):
    strings = list(product((0, 1), repeat=n))
    check(len(strings) == 2 ** n, f"E1 |{{0,1}}^{n}|")
    all_sub = [s for k in range(n + 1) for s in subsets(n, k)]
    check(len(all_sub) == 2 ** n, f"E1 subsets of [{n}]")
    # f is a bijection: image of subsets is all strings
    image = {tuple(1 if i in A else 0 for i in range(1, n + 1)) for A in all_sub}
    check(image == set(strings), f"E1 f bijective n={n}")
    for k in range(n + 1):
        check(sum(1 for w in strings if sum(w) == k) == comb(n, k), f"E1 strings with {k} ones, n={n}")

# ---------- Example 1(2): pairs A ⊆ B ⊆ S and sum C(n,k) 2^k = 3^n ----------
for n in range(1, 8):
    all_sub = [frozenset(s) for k in range(n + 1) for s in subsets(n, k)]
    pairs = [(A, B) for B in all_sub for A in all_sub if A <= B]
    check(len(pairs) == 3 ** n, f"E1(2) |{{(A,B)}}| n={n}")
    g = lambda A, B: tuple(2 if i in A else (1 if i in B else 0) for i in range(1, n + 1))
    check({g(A, B) for A, B in pairs} == set(product((0, 1, 2), repeat=n)), f"E1(2) g bijective n={n}")
    check(len({g(A, B) for A, B in pairs}) == len(pairs), "E1(2) g injective")
    # classification by |B|
    check(sum(1 for A, B in pairs if len(B) == 0) == 1, "E1(2) k=0")
for n in range(1, 21):
    check(sum(comb(n, k) * 2 ** k for k in range(n + 1)) == 3 ** n, f"E1(2) identity n={n}")
    check(4 ** n != 3 ** n, "E1(2) the wrong count 4^n differs")

# ---------- Example 2: subsets of {1..10} with no two-element sum divisible by 3 ----------
S10 = range(1, 11)
good = [frozenset(A) for r in range(11) for A in combinations(S10, r)
        if all((a + b) % 3 for a, b in combinations(A, 2))]
check(len(good) == 92 == 4 * (2 ** 4 + 2 ** 3 - 1), "E2 count 92")
R0, R1, R2 = {3, 6, 9}, {1, 4, 7, 10}, {2, 5, 8}
struct = [frozenset(A) for r in range(11) for A in combinations(S10, r)
          if len(set(A) & R0) <= 1 and (not (set(A) & R1) or not (set(A) & R2))]
check(set(good) == set(struct), "E2 structure is necessary and sufficient")
mx = max(len(A) for A in good)
maxsets = [A for A in good if len(A) == mx]
check(mx == 5 and len(maxsets) == 3, "E2 maximum 5 attained by 3 sets")
check(all(A & frozenset(R1 | R2) == frozenset(R1) for A in maxsets), "E2 maximal sets contain R1")
check(frozenset(R1 | {3}) in good, "E2 construction")

# ---------- Task 4(a) symmetry, Task 6(b) double count ----------
for n in range(1, 13):
    for k in range(1, n + 1):
        check(len(subsets(n, k)) == len(subsets(n, n - k)), "T4(a) symmetry from factorial formula")
        # double count pairs (A, a), a in A
        if n <= 9:
            T = [(A, a) for A in subsets(n, k) for a in A]
            check(len(T) == k * comb(n, k) == n * comb(n - 1, k - 1), "T6(b) double count")
        else:
            check(k * comb(n, k) == n * comb(n - 1, k - 1), "T6(b) identity")

# ---------- Task 4(a): permutations (theorem 组合数公式) ----------
for n in range(1, 8):
    for k in range(0, n + 1):
        cnt = sum(1 for _ in permutations(range(n), k))
        check(cnt == factorial(n) // factorial(n - k), f"T4(a) P_{n}^{k}")
        check(cnt == factorial(k) * comb(n, k), "T4(a) P = k! C")
    check(sum(1 for _ in permutations(range(n))) == factorial(n), "T4(a) bijections S->S")

# ---------- Task 4(b)(c): binomial theorem, alternating sum, largest coefficient ----------
for n in range(1, 13):
    for _ in range(3):
        a = F(random.randint(-9, 9), random.randint(1, 9))
        b = F(random.randint(-9, 9), random.randint(1, 9))
        check((a + b) ** n == sum(comb(n, k) * a ** (n - k) * b ** k for k in range(n + 1)), "T4(b) binomial")
    check(sum(comb(n, k) * 0 ** (n - k) * 1 for k in range(n + 1) if True) == 1, "T4(b) a=0 convention")
    if n <= 10:
        a = F(random.randint(-9, 9), random.randint(1, 9))
        b = F(random.randint(-9, 9), random.randint(1, 9))
        terms = [a ** (n - sum(w)) * b ** sum(w) for w in product((0, 1), repeat=n)]
        check(sum(terms) == (a + b) ** n, "T4(b) expansion over 0-1 strings")
for n in range(1, 13):
    even = sum(comb(n, k) for k in range(0, n + 1, 2))
    odd = sum(comb(n, k) for k in range(1, n + 1, 2))
    check(even == odd == 2 ** (n - 1), f"T4(b) parity n={n}")
    if n <= 8:
        # the toggle map phi is an involution swapping parity
        all_sub = [frozenset(s) for k in range(n + 1) for s in subsets(n, k)]
        phi = lambda A: A - {1} if 1 in A else A | {1}
        check(all(phi(phi(A)) == A and (len(phi(A)) - len(A)) % 2 == 1 for A in all_sub), "T4(b) parity involution")

# ---------- Task 6: Vandermonde ----------
for m in range(0, 9):
    for n in range(0, 9):
        for k in range(0, m + n + 1):
            lhs = sum(comb(m, i) * comb(n, k - i) for i in range(k + 1))
            check(lhs == comb(m + n, k), "T6(a) Vandermonde")
# enumeration version for small sizes
for m in range(0, 5):
    for n in range(0, 5):
        U = list(range(m + n))
        M = set(range(m))
        for k in range(m + n + 1):
            cls = {}
            for X in combinations(U, k):
                i = len(M.intersection(X))
                cls[i] = cls.get(i, 0) + 1
            for i, c in cls.items():
                check(c == comb(m, i) * comb(n, k - i), "T6(a) class sizes")
for n in range(1, 25):
    check(sum(comb(n, k) ** 2 for k in range(n + 1)) == comb(2 * n, n), "T6(a) sum of squares")
    check(sum(k * comb(n, k) ** 2 for k in range(1, n + 1)) == n * comb(2 * n - 1, n - 1), "T6(b)")


# ---------- Task 5: stars and bars ----------
def solutions(n, k, low):
    return [x for x in product(range(low, n + 1), repeat=k) if sum(x) == n]


for k in range(1, 6):
    for n in range(1, 11):
        sols = solutions(n, k, 1)
        check(len(sols) == comb(n - 1, k - 1), "T5(a) positive")
        # partial-sum map is a bijection onto (k-1)-subsets of {1..n-1}
        imgs = {tuple(sum(x[:j]) for j in range(1, k)) for x in sols}
        check(imgs == set(combinations(range(1, n), k - 1)), "T5(a) bijection")
    for n in range(0, 9):
        check(len(solutions(n, k, 0)) == comb(n + k - 1, k - 1), "T5(a) theorem (2) nonnegative")
sols = solutions(9, 3, 1)
check(len(sols) == 28 == comb(8, 2), "T5(c) total 28")
B = [[x for x in sols if x[i] >= 4] for i in range(3)]
check(all(len(Bi) == 10 == comb(5, 2) for Bi in B), "T5(c) |B_i| = 10")
check(sum(len(Bi) for Bi in B) == 30, "T5(c) wrong answer 30")
J = {x: sum(1 for v in x if v >= 4) for x in sols}
check(sum(J.values()) == 30, "T5(c) each solution counted J times")
check(sorted(x for x in sols if J[x] == 2) == [(1, 4, 4), (4, 1, 4), (4, 4, 1)], "T5(c) J=2 solutions")
check(not any(J[x] == 3 for x in sols), "T5(c) no J=3")
for i, j in combinations(range(3), 2):
    pair = [x for x in sols if x[i] >= 4 and x[j] >= 4]
    l = 3 - i - j
    shifted = {tuple(x[t] - (4 if t in (i, j) else 1) for t in range(3)) for x in pair}
    check(len(pair) == len(solutions(0, 3, 0)) == comb(2, 2) == 1 and shifted == {(0, 0, 0)}, "T5(c) theorem (2) gives one solution per pair")
check(len(solutions(6, 3, 1)) == comb(5, 2) and len(solutions(9, 3, 1)) == comb(8, 2), "T5(c) theorem (1) values")
check(sum(1 for x in sols if J[x] >= 1) == 27 == 30 - 3, "T5(c) correct answer 27")
check([x for x in sols if J[x] == 0] == [(3, 3, 3)], "T5(c) only (3,3,3) has all <= 3")


# ---------- Fifth revision (2026-11-12): guided parts of tasks 4-6 ----------
# Task 4(a): k-arrangements by the multiplication principle; bijections S->S <-> n-arrangements
for n in range(1, 7):
    S = list(range(n))
    for k in range(0, n + 1):
        arr = list(permutations(S, k))
        prod_ = 1
        for j in range(1, k + 1):
            prod_ *= n - j + 1          # t_j has n-j+1 choices whatever t_1..t_{j-1} are
        check(len(arr) == prod_ == factorial(n) // factorial(n - k), "T4(a) P_n^k = n!/(n-k)!")
        # Task 4(b): every k-subset is the image of exactly k! arrangements
        fibres = {}
        for a in arr:
            fibres[frozenset(a)] = fibres.get(frozenset(a), 0) + 1
        check(len(fibres) == comb(n, k) and set(fibres.values()) == {factorial(k)}, "T4(b) fibres have k! elements")
        check(len(arr) == factorial(k) * comb(n, k), "T4(b) P_n^k = k! C_n^k")
    if n <= 5:
        maps = list(product(S, repeat=n))          # all maps f: S -> S as value tuples
        bij = [f for f in maps if all(sum(1 for x in f if x == b) == 1 for b in S)]
        check(set(bij) == set(permutations(S, n)) and len(bij) == factorial(n), "T4(a) bijections <-> n-arrangements")
# Task 4(c): (a+b)^n is the sum of T(omega); omega with k ones gives a^(n-k) b^k
for n in range(1, 9):
    for w in product((0, 1), repeat=n):
        a, b = F(2), F(3)
        T = 1
        for e in w:
            T *= b if e else a
        check(T == a ** (n - sum(w)) * b ** sum(w), "T4(c) T(omega) = a^(n-k) b^k")
# Task 5(a): F is injective and onto the (k-1)-subsets; the inverse is given by differences
for k in range(1, 6):
    for n in range(1, 11):
        sols = solutions(n, k, 1)
        imgs = [frozenset(sum(x[:j]) for j in range(1, k)) for x in sols]
        check(len(set(imgs)) == len(sols), "T5(a) F injective")
        for Y in combinations(range(1, n), k - 1):
            t = (0,) + Y + (n,)
            x = tuple(t[j] - t[j - 1] for j in range(1, k + 1))
            check(min(x) >= 1 and sum(x) == n and frozenset(sum(x[:j]) for j in range(1, k)) == frozenset(Y), "T5(a) inverse by differences")
# Task 5(b): shifting by 1 is a bijection from nonnegative solutions onto positive solutions of sum n+k
for k in range(1, 5):
    for n in range(0, 8):
        nonneg = solutions(n, k, 0)
        shifted = {tuple(v + 1 for v in x) for x in nonneg}
        check(shifted == set(solutions(n + k, k, 1)) and len(shifted) == len(nonneg), "T5(b) shift bijection")
# Task 6(a): X -> (X cap M, X cap N) is a bijection on each class
for m in range(0, 4):
    for n in range(0, 4):
        U = list(range(m + n))
        M, N = set(range(m)), set(range(m, m + n))
        for k in range(m + n + 1):
            for i in range(k + 1):
                cls = [frozenset(X) for X in combinations(U, k) if len(M.intersection(X)) == i]
                pairs = {(X & frozenset(M), X & frozenset(N)) for X in cls}
                check(len(pairs) == len(cls) == comb(m, i) * comb(n, k - i), "T6(a) bijection onto pairs (Y,Z)")
                check(all(Y | Z in cls for Y, Z in pairs), "T6(a) inverse (Y,Z) -> Y cup Z")


# ---------- Sixth revision (2026-11-12): edge cases and rewritten steps ----------
# Example 1: an arbitrary n-set has 2^n subsets; subsets of a k-set B number 2^k (k = 0 included)
for n in range(0, 9):
    check(sum(1 for k in range(n + 1) for _ in combinations(range(n), k)) == 2 ** n, f"E1 2^{n} subsets")
# Example 2: V is empty, a nonempty subset of R1, or a nonempty subset of R2 (three disjoint classes)
R1l, R2l = [1, 4, 7, 10], [2, 5, 8]
Vs = {frozenset()} | {frozenset(c) for r in range(1, 5) for c in combinations(R1l, r)} \
    | {frozenset(c) for r in range(1, 4) for c in combinations(R2l, r)}
check(len(Vs) == 1 + 15 + 7 == 23, "E2 V has 1+15+7 = 23 values")
Us = [frozenset()] + [frozenset({x}) for x in (3, 6, 9)]
pairsUV = {(U, V) for U in Us for V in Vs}
check({U | V for U, V in pairsUV} == set(good) and len(pairsUV) == 92, "E2 A <-> (A cap R0, A cap (R1 u R2)) is one-to-one")
# Definition: C_n^k = 0 for k > n (no k-subsets); P_n^0 = 1 by convention agrees with n!/n!
for n in range(0, 7):
    for k in range(n + 1, n + 4):
        check(len(list(combinations(range(n), k))) == 0 == comb(n, k), "Def C_n^k = 0 for k > n")
    check(factorial(n) // factorial(n) == 1, "Def P_n^0 = 1")
# Task 5(a): for k > n there is no positive solution and C_{n-1}^{k-1} = 0
for n in range(1, 6):
    for k in range(n + 1, n + 4):
        check(len(solutions(n, k, 1)) == 0 == comb(n - 1, k - 1), "T5(a) k > n gives 0 = 0")
# Task 5(c): J(x) <= 2, so sum J = #{J>=1} + #{J=2}
sols9 = solutions(9, 3, 1)
check(max(J.values()) == 2 and sum(J.values()) == sum(1 for x in sols9 if J[x] >= 1) + sum(1 for x in sols9 if J[x] == 2), "T5(c) sum J decomposition")
check(sorted(x for x in sols9 if J[x] == 2) == sorted([(4, 4, 1), (4, 1, 4), (1, 4, 4)]), "T5(c) J = 2 solutions listed")
# Task 6(a): classes with i > m or k - i > n are empty, and C_m^i C_n^{k-i} = 0 for them
for m in range(0, 4):
    for n in range(0, 4):
        U = list(range(m + n))
        M = set(range(m))
        for k in range(m + n + 1):
            for i in range(k + 1):
                cnt = sum(1 for X in combinations(U, k) if len(M.intersection(X)) == i)
                if i > m or k - i > n:
                    check(cnt == 0 == comb(m, i) * comb(n, k - i), "T6(a) empty classes")
# Task 6(b): A -> A minus {a} is one-to-one onto (k-1)-subsets of N minus {a}
for n in range(1, 7):
    N_ = set(range(n))
    for k in range(1, n + 1):
        for a in N_:
            withA = [frozenset(A) for A in combinations(N_, k) if a in A]
            images = {A - {a} for A in withA}
            check(len(images) == len(withA) == comb(n - 1, k - 1) and all(len(B) == k - 1 and a not in B for B in images), "T6(b) complement map")


# ---------- Exam tasks 1-3 ----------
# T1 2024上海高考·T10: three-digit numbers with distinct digits, pairwise products even
nums = [x for x in range(100, 1000) if len(set(str(x))) == 3]
even = [x for x in nums if x % 2 == 0]
odd = [x for x in nums if x % 2 == 1]
check(len(even) == 328 == 9 * 8 + 4 * 8 * 8, "T1 328 even numbers")
check(135 in odd and all((x * 135) % 2 == 0 for x in even), "T1 evens plus one odd works")
check(all((x * y) % 2 == 1 for x in odd[:30] for y in odd[:30]), "T1 two odds give odd product")
check(len(even) + 1 == 329, "T1 = 329")

# T2 2023上海高考·T10: sign of coefficients of (1+2023x)^100 + (2023-x)^100
def polymul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, u in enumerate(p):
        for j, v in enumerate(q):
            r[i + j] += u * v
    return r


P1, P2 = [1], [1]
for _ in range(100):
    P1 = polymul(P1, [1, 2023])
    P2 = polymul(P2, [2023, -1])
coef = [u + v for u, v in zip(P1, P2)]
check(all(coef[k] == comb(100, k) * (2023 ** k + (-1) ** k * 2023 ** (100 - k)) for k in range(101)), "T2 a_k formula")
neg = [k for k in range(101) if coef[k] < 0]
check(neg == list(range(1, 50, 2)) and max(neg) == 49, "T2 = 49")

# T3 2023上海高考·T12: pairs of points completing an equilateral triangle of side 1
# to the five vertices of a regular square pyramid.
from math import sqrt, isclose


def sub(u, v):
    return tuple(x - y for x, y in zip(u, v))


def add(u, v):
    return tuple(x + y for x, y in zip(u, v))


def mul(c, u):
    return tuple(c * x for x in u)


def dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def cross(u, v):
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def unit(u):
    return mul(1 / sqrt(dot(u, u)), u)


def frame(p1, p2, p3):
    e1 = unit(sub(p2, p1))
    w = sub(p3, p1)
    e2 = unit(sub(w, mul(dot(w, e1), e1)))
    return e1, e2, cross(e1, e2)


def dist(u, v):
    return sqrt(dot(sub(u, v), sub(u, v)))


TA, TB, TC = (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.5, sqrt(3) / 2, 0.0)
pairs = set()
types = {}
for s_val, h_val, name in [(0.5, sqrt(0.5), "face"), (1 / (2 * sqrt(2)), sqrt(3) / 2, "diagonal")]:
    V = [(s_val, s_val, 0.0), (-s_val, s_val, 0.0), (-s_val, -s_val, 0.0), (s_val, -s_val, 0.0), (0.0, 0.0, h_val)]
    for roles in permutations(range(5), 3):
        p = [V[r] for r in roles]
        if not all(isclose(dist(p[i], p[j]), 1, abs_tol=1e-12) for i, j in [(0, 1), (0, 2), (1, 2)]):
            continue
        check(4 in roles, "T3 an equilateral triple contains the apex")
        e = frame(*p)
        for sign in (1, -1):
            f = list(frame(TA, TB, TC))
            f[2] = mul(sign, f[2])
            image = lambda x: add(TA, add(add(mul(dot(sub(x, p[0]), e[0]), f[0]), mul(dot(sub(x, p[0]), e[1]), f[1])), mul(dot(sub(x, p[0]), e[2]), f[2])))
            rest = [image(V[r]) for r in range(5) if r not in roles]
            key = tuple(sorted(tuple(round(c, 9) for c in q) for q in rest))
            pairs.add(key)
            types[key] = name
# the base triples are never equilateral
for s_val in [0.1 * k for k in range(1, 20)]:
    V = [(s_val, s_val, 0.0), (-s_val, s_val, 0.0), (-s_val, -s_val, 0.0)]
    check(not isclose(dist(V[0], V[1]), dist(V[0], V[2])), "T3 base triples are right isosceles")
check(len(pairs) == 9, "T3 = 9")
check(sum(1 for k in pairs if types[k] == "face") == 6 and sum(1 for k in pairs if types[k] == "diagonal") == 3, "T3 6 + 3")
check(all((k[0][2] > 0) == (k[1][2] > 0) for k in pairs if types[k] == "face"), "T3 face case: same side")
check(all(k[0][2] * k[1][2] < 0 for k in pairs if types[k] == "diagonal"), "T3 diagonal case: opposite sides")

print(f"Exercise 01: all {PASSED} checks passed.")
