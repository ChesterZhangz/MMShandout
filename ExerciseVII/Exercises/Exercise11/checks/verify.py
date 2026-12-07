#!/usr/bin/env python3
"""Independent checks for Exercise 11 (实数的完备性与区间套). Run: python3 checks/verify.py"""
from fractions import Fraction as F
import math
PASSED = 0
def check(c, m):
    global PASSED
    assert c, m
    PASSED += 1

# Example 1: a_1 = 0, a_{n+1} = (a_n^2+1)/2: increasing, 0 <= a_n < 1, 1 - a_n <= 2/(n+1).
a = F(0)
for n in range(1, 13):
    check(0 <= a < 1, "E1 range")
    check(1 - a <= F(2, n + 1), f"E1 error bound n={n}")
    e = 1 - a
    nxt = (a*a + 1)/2
    e1 = 1 - nxt
    check(e1 == e - e*e/2 and nxt > a, "E1 error recursion, increasing")
    check(1/e1 - 1/e == e/(2*e1) >= F(1, 2), "E1 reciprocal increment")
    a = nxt
x = 0.0
for n in range(1, 100001):
    assert 1 - x <= 2/(n + 1) + 1e-12
    x = (x*x + 1)/2
PASSED += 1

# Example 2: a_1 = 0, a_{n+1} = 1 - a_n^2/2, lambda = sqrt(3) - 1.
check(F(3) < F(49, 16), "E2 lambda < 3/4")
lam = math.sqrt(3) - 1
check(abs(1 - lam*lam/2 - lam) < 1e-15, "E2 fixed point")
xs = [0.0]
for _ in range(60):
    xs.append(1 - xs[-1]**2/2)
for i in range(60):
    d0, d1 = xs[i] - lam, xs[i+1] - lam
    if abs(d0) > 1e-13:
        check(d0*d1 < 0 and abs(d1) <= 7/8*abs(d0) + 1e-15, "E2 alternating contraction")
    check(abs(d0) < 7/((i + 1) + 6) + 1e-15, "E2 |a_n - lambda| < 7/(n+6)")
check(max(xs) == xs[1] == 1 and min(xs) == xs[0] == 0, "E2 max a_2, min a_1")
odd, even = xs[0::2][:20], xs[1::2][:20]
check(all(odd[i] < odd[i+1] < lam for i in range(19)), "E2 odd increasing below lambda")
check(all(even[i] > even[i+1] > lam for i in range(19)), "E2 even decreasing above lambda")
# exact rational check of the first terms (sign of a_n^2 + 2a_n - 2 decides the side of lambda)
a = F(0)
for n in range(1, 9):
    side = a*a + 2*a - 2          # negative iff a < lambda (a >= 0)
    check((side < 0) == (n % 2 == 1), f"E2 side n={n}")
    a = 1 - a*a/2

# Task 1 (2022 Chongming T15): a1 = 2, |a2| < 2; answer C (S_n always has a minimum term).
def partial_sums(q, n):
    s, out = F(0), []
    for k in range(n):
        s += 2*q**k
        out.append(s)
    return out
for q in [F(k, 20) for k in range(-19, 20) if k != 0]:
    S = partial_sums(q, 80)
    total = F(2)/(1 - q)
    check(all(S[n-1] == total - total*q**n for n in range(1, 81)), "T1 S_n = S - S q^n")
    inc = all(S[i+1] > S[i] for i in range(79))
    dec = all(S[i+1] < S[i] for i in range(79))
    if q > 0:
        check(inc and not dec and min(S) == S[0] == 2, "T1 q>0 increasing, min S_1")
        check(all(s < total for s in S), "T1 q>0 bounded by S, no max (strictly increasing)")
    else:
        check(not inc and not dec, "T1 q<0 not monotone")
        check(min(S) == S[1] == 2 + 2*q and max(S) == S[0] == 2, "T1 q<0 min S_2, max S_1")
        check(all(S[i] > total for i in range(0, 80, 2)) and all(S[i] < total for i in range(1, 80, 2)), "T1 sides")
        check(all(S[i+2] < S[i] for i in range(0, 78, 2)) and all(S[i+2] > S[i] for i in range(1, 78, 2)), "T1 odd/even monotone")
    # option C true for every admissible q; A false for q<0, B false for q>0, D false for q>0
    check((q < 0 and not inc) or (q > 0 and not dec), "T1 A/B refuted")

# Task 2 (2023 Beijing T10): a_{n+1} = (a_n - 6)^3/4 + 6; answer B.
def orbit(a1, n):
    a, out = F(a1), [F(a1)]
    for _ in range(n - 1):
        a = (a - 6)**3/4 + 6
        out.append(a)
    return out
A = orbit(3, 5); B = orbit(5, 6); C = orbit(7, 6); D = orbit(9, 5)
check(all(A[i+1] < A[i] for i in range(4)) and all(A[n-1] <= 6 - 3*n for n in range(1, 6)), "T2 A decreasing, a_n <= 6-3n")
check(all(B[i+1] > B[i] for i in range(5)) and all(b < 6 for b in B) and all(-1 <= b - 6 < 0 for b in B), "T2 B increasing, a_n < 6")
check(all(C[i+1] < C[i] for i in range(5)) and all(c > 6 for c in C), "T2 C decreasing, a_n > 6")
check(all(C[n-1] - 6 <= F(1, 4**(n-1)) <= F(1, n) for n in range(1, 7)), "T2 C a_n - 6 <= 1/4^(n-1) <= 1/n")
check(all(D[i+1] > D[i] for i in range(4)) and all(D[n-1] >= 6 + 3*n for n in range(1, 6)), "T2 D increasing, a_n >= 6+3n")
for n in range(1, 60):
    check(F(9, 4)**(n-1) >= 1 + F(5, 4)*(n-1) >= n and 4**(n-1) >= 1 + 3*(n-1) >= n, "T2 Bernoulli bounds")
for M in [F(61, 10), F(6001, 1000), F(7)]:
    n = math.floor(1/(M - 6)) + 1     # Archimedes choice n > 1/(M-6)
    check(F(1, n) < M - 6, "T2 C: a_n <= 6 + 1/n < M")
check(orbit(7, 4)[-1] < F(61, 10), "T2 C: direct instance a_4 < 6.1")
check(all((abs(b)**3/4 < abs(b)) == (0 < abs(b) < 2) for b in [F(k, 10) for k in range(-40, 41) if k]), "T2 comment |b|<2")

# Task 3 (round 5): (a) k = j0 - M with j0 the least positive integer > x + M, M > |x|;
# (b) N > 1/(b-a), x = Na gives a < k/N < b; (c) r + sqrt(2) with r rational in (a - sqrt2, b - sqrt2).
def least_j(x, M):
    j = 1
    while not j > x + M:
        j += 1
    return j
for x in [F(7, 3), F(-7, 3), F(0), F(-5), F(5), F(1, 1000), F(-1, 1000), F(-3, 2)]:
    M = math.floor(abs(x)) + 1
    check(M > abs(x) and x + M > 0, "T3(a) M")
    j0 = least_j(x, M)
    check(j0 == 1 or not (j0 - 1 > x + M), "T3(a) minimality")
    k = j0 - M
    check(k - 1 <= x < k and k == math.floor(x) + 1, "T3(a) k-1 <= x < k")
for a, b in [(F(1, 3), F(1, 2)), (F(-7, 5), F(-13, 10)), (F(0), F(1, 1000)), (F(-3), F(-2999, 1000))]:
    N = math.floor(1/(b - a)) + 1
    check(N > 1/(b - a), "T3(b) N")
    x = N*a
    M = math.floor(abs(x)) + 1
    k = least_j(x, M) - M
    check(k - 1 <= N*a < k and N*a < k <= N*a + 1 < N*b, "T3(b) k")
    check(a < F(k, N) < b, "T3(b) r")
    # (c) rational r in (a - sqrt2, b - sqrt2); interval endpoints in floats with margin
    lo, hi = float(a) - math.sqrt(2), float(b) - math.sqrt(2)
    Nc = math.floor(1/(hi - lo)) + 2
    kc = math.floor(Nc*lo) + 1
    r = kc/Nc
    check(lo < r < hi and float(a) < r + math.sqrt(2) < float(b), "T3(c) irrational between")

# Task 4 comment (round 5): (0,1/n) nested, no common point.
for n in range(1, 50):
    check(0 < F(1, n+1) < F(1, n), "T4 comment nested")
for x in [F(1, 7), F(1, 1000), F(3, 2), F(999, 1000)]:
    N = math.floor(1/x) + 1
    check(not (0 < x < F(1, N)), "T4 comment x not in (0,1/N)")

# Task 5: bisection for sqrt(A).
for A_ in [F(2), F(1, 3), F(10), F(49, 4)]:
    a, b = F(0), A_ + 1
    for n in range(1, 40):
        check(b - a == (A_ + 1)/2**(n-1), "T5(a) length")
        check(a*a <= A_ < b*b and 0 <= a and b <= A_ + 1, "T5(a) invariant")
        check(b*b - a*a <= 2*(A_ + 1)*(b - a), "T5(b) estimate")
        c = math.sqrt(A_)            # the common point
        check(float(a) <= c + 1e-12 and c <= float(b) + 1e-12, "T5(b) c in [a_n,b_n]")
        check(abs(c*c - float(A_)) <= float(b*b - a*a) + 1e-12, "T5(b) |c^2-A| <= b^2-a^2")
        m = (a + b)/2
        if m*m <= A_:
            a = m
        else:
            b = m
    check(abs(float(a) - math.sqrt(A_)) < 1e-9, "T5(c) limit")
for n in range(1, 60):
    check(2**(n-1) >= n, "T5(a) 2^(n-1) >= n")


# Round 6 (2026-11-12): Example 2 picks the odd index n = 2N-1 with N > 7/eps.
for N in range(1, 200):
    n = 2*N - 1
    check(n % 2 == 1 and n + 6 > N, "R6 E2 odd index")
# Example 2: no term equals lambda (terms are rational, lambda irrational) and
# the signs of a_n - lambda alternate, starting below lambda.
# exact for the first terms (denominators square at each step), floats afterwards
a = F(0)
for n in range(1, 12):
    # a < sqrt(3)-1  <=>  a+1 < sqrt(3)  <=>  (a+1)^2 < 3 (a+1 > 0)
    check(((a + 1)**2 < 3) == (n % 2 == 1) and (a + 1)**2 != 3, f"R6 E2 side n={n}")
    a = 1 - a*a/2
lam = math.sqrt(3) - 1
x = 0.0
for n in range(1, 60):
    check((x < lam) == (n % 2 == 1), f"R6 E2 side (float) n={n}")
    x = 1 - x*x/2
# Task 1 comment: S - S_n = S q^n for 0 < q < 1.
for q in [F(1, 3), F(1, 2), F(9, 10)]:
    S = 2/(1 - q)
    Sn = F(0)
    for n in range(1, 20):
        Sn += 2*q**(n-1)
        check(S - Sn == S*q**n, "R6 T1 comment S - S_n")

# The width after n-1 bisections is below the requested tolerance for all later n.
for A in (F(1, 4), F(2), F(7)):
    for epsilon in (F(1, 5), F(2), F(9)):
        N = int((A + 1) / epsilon) + 1
        check(all((A + 1) / 2**(n-1) <= (A + 1) / n < epsilon
                  for n in (N, N+1, N+3)), "T5(b) the full tail of interval widths")

print(f"Exercise 11: all {PASSED} checks passed.")
