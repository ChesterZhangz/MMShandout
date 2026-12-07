#!/usr/bin/env python3
"""Independent checks for Exercise 03 (随机变量：期望与方差).

Exact rational arithmetic on random finite probability spaces and exhaustive
enumeration of 0-1 strings and permutations; the three exam tasks are
recomputed exactly.  Run: python3 checks/verify.py
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, factorial
import random

random.seed(3)
PASSED = 0


def check(cond, msg):
    global PASSED
    assert cond, msg
    PASSED += 1


def random_space(size):
    w = [random.randint(0, 9) for _ in range(size)]
    if sum(w) == 0:
        w[0] = 1
    t = sum(w)
    return [F(x, t) for x in w]


def E(p, X):
    return sum(pi * xi for pi, xi in zip(p, X))


def D(p, X):
    m = E(p, X)
    return E(p, [(x - m) ** 2 for x in X])


# ---------- Example 1(1): distribution formula, linearity, indicators ----------
for _ in range(300):
    size = random.randint(1, 8)
    p = random_space(size)
    X = [random.randint(-4, 4) for _ in range(size)]
    Y = [F(random.randint(-9, 9), random.randint(1, 5)) for _ in range(size)]
    a, b, c = (F(random.randint(-5, 5), random.randint(1, 4)) for _ in range(3))
    vals = sorted(set(X))
    check(E(p, X) == sum(x * sum(pi for pi, xi in zip(p, X) if xi == x) for x in vals), "E1 distribution formula")
    check(E(p, [a * x + b * y + c for x, y in zip(X, Y)]) == a * E(p, X) + b * E(p, Y) + c, "E1 linearity")
    events = [set(i for i in range(size) if random.random() < 0.5) for _ in range(random.randint(1, 4))]
    N = [sum(1 for A in events if i in A) for i in range(size)]
    check(E(p, N) == sum(sum(p[i] for i in A) for A in events), "E1 E(N) = sum P(A_i)")

# ---------- Example 1(1) (cont.): variance formula ----------
for _ in range(300):
    size = random.randint(1, 8)
    p = random_space(size)
    X = [F(random.randint(-9, 9), random.randint(1, 3)) for _ in range(size)]
    check(D(p, X) == E(p, [x * x for x in X]) - E(p, X) ** 2, "E1(1) D = E(X^2) - E(X)^2")

# ---------- Example 2: pairs of shoes, E(Y) = k(2k-1)/(2n-1) (Example 2) ----------
for n in range(2, 6):
    shoes = [(j, side) for j in range(n) for side in range(2)]
    for k in range(1, n + 1):
        draws = list(combinations(shoes, 2 * k))
        check(len(draws) == comb(2 * n, 2 * k), "E2 |Omega|")
        A1 = [c for c in draws if (0, 0) in c and (0, 1) in c]
        check(len(A1) == comb(2 * n - 2, 2 * k - 2), "E2 |A_i|")
        check(F(len(A1), len(draws)) == F(k * (2 * k - 1), n * (2 * n - 1)), "E2 P(A_i)")
        EY = F(sum(sum(1 for j in range(n) if (j, 0) in c and (j, 1) in c) for c in draws), len(draws))
        check(EY == F(k * (2 * k - 1), 2 * n - 1), f"E2 E(Y) n={n} k={k}")
        if k < n and n >= 3:
            A2 = [c for c in A1 if (1, 0) in c and (1, 1) in c]
            check(F(len(A2), len(draws)) != F(len(A1), len(draws)) ** 2, "E2 A_1, A_2 not independent")
for n in range(2, 30):
    for k in range(1, n + 1):
        check(F(comb(2 * n - 2, 2 * k - 2), comb(2 * n, 2 * k)) == F(2 * k * (2 * k - 1), 2 * n * (2 * n - 1)), "E2 ratio of binomials")

# ---------- Example 3: parity of the number of heads ----------
for pp in [F(1, 2), F(1, 3), F(2, 3), F(1, 10), F(9, 10), F(3, 7)]:
    q = 1 - pp
    for n in range(1, 13):
        exact = sum(comb(n, k) * pp ** k * (1 - pp) ** (n - k) for k in range(0, n + 1, 2))
        if n <= 10:
            brute = sum(pp ** sum(w) * (1 - pp) ** (n - sum(w)) for w in product((0, 1), repeat=n) if sum(w) % 2 == 0)
            check(brute == exact, "E3 brute force")
        check(exact == q, f"E3 recursion q_{n}")
        check(0 < q < 1, "E3 0<q_n<1")
        check(q == F(1, 2) + F(1, 2) * (1 - 2 * pp) ** n, "E3 closed form")
        if pp == F(1, 2):
            check(q == F(1, 2), "E3 p=1/2")
        elif pp < F(1, 2):
            check(q > F(1, 2), "E3 p<1/2")
        else:
            check((q > F(1, 2)) == (n % 2 == 0) and q != F(1, 2), "E3 p>1/2 parity")
        q = (1 - pp) * q + pp * (1 - q)

# ---------- Exam task 1: 2014上海高考·T13 ----------
# minimise p5 subject to p_k >= 0, sum p_k = 1, sum k p_k = 4.2 (grid in steps of 0.01)
best = None
steps = 100
for p5 in range(steps + 1):
    for p4 in range(steps + 1 - p5):
        rest = steps - p5 - p4
        # the remaining mass sits on scores 1..3; mean ranges over [1,3]*rest
        target = 420 - 5 * p5 - 4 * p4
        if rest == 0 and target == 0 or rest > 0 and rest * 1 <= target <= rest * 3:
            best = p5 if best is None else min(best, p5)
check(best == 20, "T1 minimum P(5) = 0.2")
check(4 * F(8, 10) + 5 * F(2, 10) == F(42, 10), "T1 attained by p4 = 0.8, p5 = 0.2")

# ---------- Exam task 2: 2012上海高考·T17 ----------
for _ in range(2000):
    xs = sorted(random.sample(range(10, 10 ** 4 + 1), 4)) + [10 ** 5]
    ys = [F(xs[i] + xs[(i + 1) % 5], 2) for i in range(5)]
    p = [F(1, 5)] * 5
    check(E(p, xs) == E(p, ys), "T2 equal means")
    check(D(p, xs) > D(p, ys), "T2 answer A")

# ---------- Exam task 3: 2023新高考Ⅰ卷·T21(2)(3) ----------
# exact distribution of the shooter sequence by enumerating hit/miss outcomes
def shooter_probs(n):
    """P(shooter i is 甲) for i = 1..n, and E(Y), by exact enumeration of states."""
    hit = {0: F(6, 10), 1: F(8, 10)}  # 0 = 甲, 1 = 乙
    dist = {(0,): F(1, 2), (1,): F(1, 2)}  # sequences of shooters
    for _ in range(n - 1):
        new = {}
        for seq, pr in dist.items():
            cur = seq[-1]
            for nxt, pp in ((cur, hit[cur]), (1 - cur, 1 - hit[cur])):
                key = seq + (nxt,)
                new[key] = new.get(key, F(0)) + pr * pp
        dist = new
    probs = [sum(pr for seq, pr in dist.items() if seq[i] == 0) for i in range(n)]
    EY = sum(pr * seq.count(0) for seq, pr in dist.items())
    return probs, EY, dist


for n in range(1, 13):
    probs, EY, dist = shooter_probs(n)
    for i in range(1, n + 1):
        check(probs[i - 1] == F(1, 3) + F(1, 6) * F(2, 5) ** (i - 1), "T3(a) p_i formula")
    check(EY == F(n, 3) + F(5, 18) * (1 - F(2, 5) ** n), "T3(b) E(Y) formula")
    check(EY == sum(probs), "T3(b) linearity")
    check(0 < EY - F(n, 3) < F(5, 18), "T3 comment: E(Y) - n/3 in (0, 5/18)")
probs, EY, dist = shooter_probs(2)
pB1B2 = sum(pr for seq, pr in dist.items() if seq == (0, 0))
check(pB1B2 != probs[0] * probs[1], "T3 comment: B1, B2 not independent")

# ---------- Task 4: binomial distribution ----------
for n in range(1, 9):
    for p in (F(1, 3), F(2, 5), F(1, 2), F(5, 7)):
        q = 1 - p
        strings = list(product((0, 1), repeat=n))
        w = {s: p ** sum(s) * q ** (n - sum(s)) for s in strings}
        check(sum(w.values()) == 1, "T4 weights sum to 1")
        for m in range(1, n + 1):
            for I in combinations(range(n), m):
                check(sum(w[s] for s in strings if all(s[i] for i in I)) == p ** m, "T4(a) independence")
        for k in range(n + 1):
            check(sum(w[s] for s in strings if sum(s) == k) == comb(n, k) * p ** k * q ** (n - k), "T4(a) distribution")
        S = {s: sum(s) for s in strings}
        ES = sum(w[s] * S[s] for s in strings)
        check(ES == n * p, "T4(b) E = np")
        check(sum(w[s] * S[s] * (S[s] - 1) for s in strings) == n * (n - 1) * p * p, "T4(b) E(S(S-1))")
        check(sum(w[s] * (S[s] - ES) ** 2 for s in strings) == n * p * q, "T4(b) D = npq")
    for k in range(1, n + 1):
        check(k * comb(n, k) == n * comb(n - 1, k - 1), "T4(b) k C(n,k) = n C(n-1,k-1)")

# ---------- Task 5: fixed points ----------
for n in range(2, 8):
    perms = list(permutations(range(n)))
    tot = len(perms)
    check(tot == factorial(n), "T5 n! permutations")
    for i in range(n):
        check(F(sum(1 for s in perms if s[i] == i), tot) == F(1, n), "T5(a) P(A_i)")
        for j in range(n):
            if i != j:
                check(F(sum(1 for s in perms if s[i] == i and s[j] == j), tot) == F(1, n * (n - 1)), "T5(a) P(A_iA_j)")
    X = [sum(1 for i in range(n) if s[i] == i) for s in perms]
    EX = F(sum(X), tot)
    check(EX == 1, "T5(a) E(X) = 1")
    check(F(sum((x - EX) ** 2 for x in X), tot) == 1, "T5(b) D(X) = 1")
    check(F(1, n * (n - 1)) != F(1, n * n), "T5(b) A_1, A_2 not independent")
    check(n * F(1, n) * (1 - F(1, n)) == 1 - F(1, n), "T5 comment: binomial variance 1 - 1/n")

# ---------- Task 6: records ----------
def H(n):
    return sum(F(1, j) for j in range(1, n + 1))


for n in range(1, 8):
    perms = list(permutations(range(1, n + 1)))
    tot = len(perms)
    for k in range(1, n + 1):
        cnt = sum(1 for a in perms if all(a[k - 1] > a[j] for j in range(k - 1)))
        check(F(cnt, tot) == F(1, k), "T6(a) P(record at k) = 1/k")
    R = [sum(1 for k in range(n) if all(a[k] > a[j] for j in range(k))) for a in perms]
    check(F(sum(R), tot) == H(n), "T6(a) E(R_n) = H_n")
h = F(0)
for k in range(0, 11):  # exact; equality at k = 0, 1
    lo = 2 ** (k - 1) + 1 if k >= 1 else 1
    h += sum(F(1, j) for j in range(lo, 2 ** k + 1))
    check(h >= 1 + F(k, 2), f"T6(b) H_(2^{k}) >= 1 + k/2 (exact)")
    check(sum(F(1, j) for j in range(lo, 2 ** k + 1)) >= (F(1, 2) if k >= 1 else 1), "T6(b) block sum >= 1/2")
import math
hf = 0.0
for k in range(0, 21):  # floating point; margin exceeds 0.1 for k >= 11
    lo = 2 ** (k - 1) + 1 if k >= 1 else 1
    hf += math.fsum(1.0 / j for j in range(lo, 2 ** k + 1))
    if k >= 11:
        check(hf - (1 + k / 2) > 0.1, f"T6(b) H_(2^{k}) >= 1 + k/2 (float, margin)")
    if k == 19:
        check(hf > 10.5 > 10 and 2 ** 19 == 524288, "T6(b) E(R_n) > 10 for n = 2^19")

# ---------- Fifth revision (2026-11-12): no induction in Example 3, exam task 3 and task 6 ----------
# Example 3: B_n contains all-tails, its complement contains "only the first toss is a head"
for pp in [F(1, 2), F(1, 3), F(9, 10)]:
    for n in range(1, 11):
        q_n = sum(pp ** sum(w) * (1 - pp) ** (n - sum(w)) for w in product((0, 1), repeat=n) if sum(w) % 2 == 0)
        check(q_n >= (1 - pp) ** n > 0 and 1 - q_n >= pp * (1 - pp) ** (n - 1) > 0, "E3 0<q_n<1 from two outcomes")
# Exam task 3: 0 < p_i < 1 from the outcomes "first shooter hits i-1 times"
for n in range(1, 11):
    probs, EY, dist = shooter_probs(n)
    for i in range(1, n + 1):
        check(probs[i - 1] >= F(1, 2) * F(6, 10) ** (i - 1) > 0, "T3(a) p_i > 0")
        check(1 - probs[i - 1] >= F(1, 2) * F(8, 10) ** (i - 1) > 0, "T3(a) p_i < 1")
# Task 5(a), n = 2: only the identity fixes both points, (n-2)! = 0! = 1
check(sum(1 for s in permutations(range(2)) if s == (0, 1)) == 1 == factorial(0), "T5(a) n=2")
# Task 6(a): swapping positions j and k maps T_j onto T_k bijectively
for n in range(1, 7):
    perms = list(permutations(range(1, n + 1)))
    for k in range(1, n + 1):
        T = {j: [a for a in perms if a.index(max(a[:k])) == j - 1] for j in range(1, k + 1)}
        for j in range(1, k + 1):
            sw = lambda a: tuple(a[k - 1] if t == j - 1 else a[j - 1] if t == k - 1 else a[t] for t in range(n))
            check(sorted(sw(a) for a in T[j]) == sorted(T[k]), "T6(a) swap maps T_j onto T_k")
            check(len(T[j]) * k == len(perms), "T6(a) |T_j| = n!/k")
# Task 6(c): block estimate and telescoping, exact for j <= 12
for j in range(1, 13):
    block = sum(F(1, i) for i in range(2 ** (j - 1) + 1, 2 ** j + 1))
    check(block >= F(2 ** (j - 1), 2 ** j) == F(1, 2), "T6(c) H_(2^j) - H_(2^(j-1)) >= 1/2")
    check(H(2 ** j) - H(2 ** (j - 1)) == block, "T6(c) block is the difference")
check(H(2 ** 12) >= 1 + F(12, 2), "T6(c) telescoped bound")
for M in range(1, 6):
    check(H(2 ** (2 * M)) >= 1 + M > M, "T6 comment: H_(2^(2M)) >= 1 + M > M")

# ---------- Sixth revision (2026-11-12): rewritten steps ----------
# Example 2: removing pair i is one-to-one from A_i onto (2k-2)-subsets of the other 2n-2 shoes
for n in range(1, 6):
    shoes = [(i, s) for i in range(n) for s in (0, 1)]
    for k in range(1, n + 1):
        Ai = [frozenset(c) for c in combinations(shoes, 2 * k) if (0, 0) in c and (0, 1) in c]
        rest = {X - {(0, 0), (0, 1)} for X in Ai}
        check(len(rest) == len(Ai) == comb(2 * n - 2, 2 * k - 2), "E2 A_i <-> (2k-2)-subsets")
# Example 3: for p = 1/2 every q_n - 1/2 vanishes (ratio 0), the closed form still holds
check(all(F(1, 2) + F(1, 2) * (1 - 2 * F(1, 2)) ** n == F(1, 2) for n in range(1, 13)), "E3 p = 1/2 closed form")
# Task 5(a): sigma with sigma(i) = i <-> one-to-one maps tau of U minus {i} onto itself (restriction)
for n in range(2, 7):
    U = list(range(n))
    perms = list(permutations(U))            # sigma as the tuple (sigma(0), ..., sigma(n-1))
    for i in range(n):
        fixed = [s for s in perms if s[i] == i]
        taus = {tuple(s[x] for x in U if x != i) for s in fixed}
        others = [x for x in U if x != i]
        check(len(taus) == len(fixed) == factorial(n - 1) and all(sorted(t) == others for t in taus), "T5(a) restriction is one-to-one")
    both = [s for s in perms if s[0] == 0 and s[1] == 1]
    check(len(both) == factorial(n - 2), "T5(a) (n-2)! maps fix two points (n = 2: one map, 0! = 1)")
    # Task 5(c): binomial with p = 1/n has the same mean 1 and the smaller variance 1 - 1/n
    pp = F(1, n)
    check(n * pp == 1 and n * pp * (1 - pp) == 1 - F(1, n) < 1, "T5(c) binomial comparison")
    check(F(1, n * (n - 1)) > F(1, n * n), "T5 comment: P(A_iA_j) exceeds the independent value")
# Task 6(a): swapping positions j and k maps T_j one-to-one onto T_k
for n in range(1, 7):
    perms = list(permutations(range(1, n + 1)))
    for k in range(1, n + 1):
        T = {j: [a for a in perms if max(a[:k]) == a[j - 1]] for j in range(1, k + 1)}
        for j in range(1, k + 1):
            sw = []
            for a in T[j]:
                b = list(a); b[j - 1], b[k - 1] = b[k - 1], b[j - 1]; sw.append(tuple(b))
            check(set(sw) == set(T[k]) and len(set(sw)) == len(T[j]), "T6(a) swap is one-to-one T_j -> T_k")

print(f"Exercise 03: all {PASSED} checks passed.")
