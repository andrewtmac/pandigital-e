"""
EXHAUSTIVE SEARCH v2 — corrected to handle digit reuse properly.

Family: (1 + N^{-T})^{T'} where N^T = T' as numbers, all digits 1-9 distinct.

Parameterization:
  N = c^(d^r)  written with digits S_N
  b = d^q      (the base used for T)
  T = b^Y      written with digits S_b ∪ S_Y (b often a single digit if d^q ≤ 9)
  T' = c^(d^m) written with digits {c, d} ∪ S_m
  Identity: N^T = c^(d^r × b^Y) = c^(d^r × d^(qY)) = c^(d^(r + qY))
            T' = c^(d^m), so m = r + qY

All digit sets must partition {1..9}\{1} = {2..9}.
The digit "1" is fixed for the "1 +" prefix.
"""

import math
import functools
from itertools import combinations

OPS_BIN = ['+', '-', '*', '/', '^', 'concat']

def safe_pow(a, b):
    if a == 0 and b <= 0: return None
    if abs(b) > 100: return None
    if abs(a) > 1 and abs(b) > 60: return None
    try:
        v = a ** b
        if abs(v) > 1e30: return None
        return v
    except (OverflowError, ValueError, ZeroDivisionError): return None

def safe_concat(a, b):
    if not (0 <= a <= 9 and 0 <= b <= 9): return None
    if a == 0: return None
    return a*10 + b

def apply_op(op, a, b):
    if op == '+': return a + b
    if op == '-': return a - b
    if op == '*': return a * b
    if op == '/':
        if b == 0: return None
        if a % b != 0: return None
        return a // b
    if op == '^': return safe_pow(a, b)
    if op == 'concat': return safe_concat(a, b)
    return None

@functools.lru_cache(maxsize=None)
def gen_values(digits_tuple):
    """Return dict: value -> example expression string."""
    digits = list(digits_tuple)
    n = len(digits)
    if n == 0:
        return {}
    if n == 1:
        return {digits[0]: str(digits[0])}

    out = {}
    for mask in range(1, (1 << n) - 1):
        left = tuple(sorted(digits[i] for i in range(n) if mask & (1 << i)))
        right = tuple(sorted(digits[i] for i in range(n) if not (mask & (1 << i))))
        if left > right: continue  # canonical order to dedupe
        L = gen_values(left)
        R = gen_values(right)
        for la, lstr in L.items():
            for ra, rstr in R.items():
                for op in ['+', '*']:
                    v = apply_op(op, la, ra)
                    if v is not None and (v not in out or len(f"({lstr}{op}{rstr})") < len(out[v])):
                        out[v] = f"({lstr}{op}{rstr})"
                # non-commutative
                for op in ['-', '/', '^', 'concat']:
                    v1 = apply_op(op, la, ra)
                    if v1 is not None and v1 not in out:
                        out[v1] = f"({lstr}{op}{rstr})" if op != 'concat' else f"concat({lstr},{rstr})"
                    v2 = apply_op(op, ra, la)
                    if v2 is not None and v2 not in out:
                        out[v2] = f"({rstr}{op}{lstr})" if op != 'concat' else f"concat({rstr},{lstr})"
    return out

# ── Search ──

print("="*70)
print("CORRECTED SEARCH: All Sabey-family pandigital formulas")
print("="*70)

# All single-digit values for N. N = c^(d^r):
# c=2, d=2: N=2^2,2^4,2^8,2^16... — but 16 is not single
# c=3, d=2, r=1: N=9
# c=3, d=2, r=2: N=81 (2-digit)
# c=2, d=3, r=1: N=8
# c=2, d=2, r=2: N=2^4=16 (2-digit)
# c=5, d=2, r=1: N=25 (2-digit)
# c=7, d=2, r=1: N=49 (2-digit)
# c=2, d=5, r=1: N=2^5=32 (2-digit)
# c=2, d=3, r=2: N=2^9=512 (3-digit)
# c=2, d=2, r=3: N=2^8=256 (3-digit)
# c=3, d=3, r=1: N=27 (2-digit)
# c=2, d=7, r=1: N=2^7=128 (3-digit)

results = []

# Try all (c, d, r, q):
configs = []
for c in [2, 3, 5, 7]:
    for d in [2, 3, 5, 7]:
        if d == c: continue
        for r in [1, 2, 3]:
            N_val = c ** (d ** r) if d**r < 30 else None
            if N_val is None or N_val > 999: continue
            for q in [1, 2, 3, 4, 5]:
                b_val = d ** q
                if b_val > 9: continue  # require b to be a single digit for clean formula
                configs.append((c, d, r, q, N_val, b_val))

print(f"\nTrying {len(configs)} (c, d, r, q, N, b) configurations...")
print()

for c, d, r, q, N_val, b_val in configs:
    # Determine digit set for N representation:
    # If N is single digit, S_N = {N_val}
    # If N is 2-digit (10..99), S_N = {tens, units} via concat (if both nonzero, distinct)
    # We can also write N as c^(d^r) — uses {c, d, r} if r is a digit

    N_options = []
    if 1 <= N_val <= 9:
        N_options.append(({N_val}, str(N_val)))
    elif 10 <= N_val <= 99:
        a, bb = N_val // 10, N_val % 10
        if a != bb and a > 0 and bb > 0 and a != 1 and bb != 1:
            N_options.append(({a, bb}, f"{a}{bb}"))
    elif 100 <= N_val <= 999:
        a, bb, cc = N_val // 100, (N_val // 10) % 10, N_val % 10
        if len({a, bb, cc}) == 3 and 1 not in {a, bb, cc} and 0 not in {a, bb, cc}:
            N_options.append(({a, bb, cc}, f"{a}{bb}{cc}"))

    # Could also write N = c^(d^r) etc — skip for now (more complex digit usage)

    for S_N, N_expr in N_options:
        # b is a single-digit. b_digit = {b_val}.
        # T' uses {c, d} for the "c^(d^m)" outer structure.
        S_fixed = S_N | {b_val} | {c, d} | {1}
        if len(S_fixed) != len(S_N) + 1 + 2 + 1:
            continue  # overlap

        remaining = set(range(1, 10)) - S_fixed
        if len(remaining) == 0: continue

        # Split remaining into Y_digits and m_digits
        rlist = sorted(remaining)
        R = len(rlist)
        for mask in range(0, 1 << R):
            Y_d = frozenset(rlist[i] for i in range(R) if mask & (1 << i))
            m_d = frozenset(rlist[i] for i in range(R) if not (mask & (1 << i)))

            # both must be non-empty
            if not Y_d or not m_d: continue

            Y_vals = gen_values(tuple(sorted(Y_d)))
            m_vals = gen_values(tuple(sorted(m_d)))

            for Y, Y_str in Y_vals.items():
                if Y < 1 or Y > 1000: continue
                target_m = r + q * Y
                if target_m in m_vals and target_m >= 1:
                    m_str = m_vals[target_m]
                    # log10(n) = (b^Y) × log10(c) approx, for moderate Y
                    try:
                        if Y < 100:
                            log_n = (b_val ** Y) * math.log10(c)
                            if log_n > 1e30:
                                log_log = Y * math.log10(b_val) + math.log10(math.log10(c))
                                log_n_alt = float('inf')
                            else:
                                log_log = math.log10(log_n)
                        else:
                            log_log = Y * math.log10(b_val) + math.log10(math.log10(c))
                            log_n = float('inf')
                    except (ValueError, OverflowError):
                        log_log = -1
                        log_n = -1

                    results.append({
                        'N': N_val, 'N_expr': N_expr, 'N_digits': sorted(S_N),
                        'c': c, 'd': d, 'r': r, 'q': q, 'b': b_val,
                        'Y': Y, 'Y_expr': Y_str, 'Y_digits': sorted(Y_d),
                        'm': target_m, 'm_expr': m_str, 'm_digits': sorted(m_d),
                        'log_log_n': log_log,
                    })

print(f"Found {len(results)} valid formulas with all 9 digits used exactly once.")
print()

# Deduplicate by (N, b, Y, m) — same formula can be expressed multiple ways
seen = set()
unique = []
for r in results:
    key = (r['N'], r['b'], r['c'], r['d'], r['Y'], r['m'])
    if key not in seen:
        seen.add(key)
        unique.append(r)

print(f"After dedup: {len(unique)} unique formulas.")
print()

# Sort by precision (log_log_n is log10(log10(n)), bigger is better)
unique.sort(key=lambda x: -x['log_log_n'])

print("Top 15 by precision (sorted by log10(log10(n)) — bigger = much more correct digits):")
print("-" * 75)
for i, r in enumerate(unique[:15]):
    formula = f"(1 + {r['N_expr']}^{{-{r['b']}^{r['Y_expr']}}})^{{{r['c']}^{{{r['d']}^{r['m_expr']}}}}}"
    digit_check = sorted([1] + r['N_digits'] + [r['b']] + [r['c'], r['d']] + r['Y_digits'] + r['m_digits'])
    pandigital_ok = digit_check == list(range(1, 10))
    print(f"\n#{i+1}:")
    print(f"  Formula: {formula}")
    print(f"  Y={r['Y']}, m={r['m']}, log10(log10(n))≈{r['log_log_n']:.3f}")
    print(f"  Digit usage: {digit_check} (pandigital? {pandigital_ok})")

# Sabey explicit
print()
print("="*75)
sabey_log_log = math.log10(1.846e25)
print(f"SABEY: log10(log10(n)) ≈ {sabey_log_log:.3f}")
print("="*75)

# Find Sabey in our list
sabey_match = [r for r in unique if r['c']==3 and r['d']==2 and r['r']==1 and r['q']==2 and r['Y']==42 and r['m']==85]
if sabey_match:
    s = sabey_match[0]
    rank = unique.index(s) + 1
    print(f"Sabey found at rank #{rank}: log_log_n = {s['log_log_n']:.3f}")
else:
    print("Sabey NOT found in search results — check parameters")
