"""
v3 — Broader search across formula FAMILIES.

Beyond (1+1/n)^n, also try:
  - (1+1/n)^(n + a) for a ≠ 0
  - ((2n+1)/(2n-1))^n (Padé[1/1])
  - Various other limit definitions

And: allow N to be 2-digit numbers expressed via concat or arithmetic.
And: allow the "1+" part to be replaced with other =1 expressions.
"""

import math
import functools
from mpmath import mp, mpf, e, log10, fabs, exp as mpe, log as mplog

mp.dps = 100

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
        if left > right: continue
        L = gen_values(left)
        R = gen_values(right)
        for la, lstr in L.items():
            for ra, rstr in R.items():
                for op in ['+', '*']:
                    v = apply_op(op, la, ra)
                    if v is not None and v not in out:
                        out[v] = f"({lstr}{op}{rstr})"
                for op in ['-', '/', '^', 'concat']:
                    v1 = apply_op(op, la, ra)
                    if v1 is not None and v1 not in out:
                        out[v1] = f"({lstr}{op}{rstr})" if op != 'concat' else f"concat({lstr},{rstr})"
                    v2 = apply_op(op, ra, la)
                    if v2 is not None and v2 not in out:
                        out[v2] = f"({rstr}{op}{lstr})" if op != 'concat' else f"concat({rstr},{lstr})"
    return out

# ── Compute correct digits for a given Sabey-family formula ──
def n_log10(c, d, m):
    """log10(c^(d^m))"""
    return d**m * math.log10(c) if d**m < 1000 else float('inf')

# ── 1) Sabey family with 0-9 pandigital, allowing "0!+" replacement ──

print("="*72)
print("v3 SEARCH: Sabey-family formulas with 0-9 pandigital (digit 0 allowed)")
print("="*72)

# In strict 1-9 pandigital, "1+" is fixed.
# In 0-9 pandigital, we can replace "1+" with "0!+" (since 0! = 1), freeing digit 1.

results = []

for one_expr in ['1', '0!']:  # how to express "1+" prefix
    one_digits = {1} if one_expr == '1' else {0}

    # Try (c, d, r, q) configurations
    for c in [2, 3, 5, 7]:
        for d in [2, 3, 5, 7]:
            if d == c: continue
            for r in [1, 2, 3]:
                N_val = c ** (d**r) if d**r < 30 else None
                if N_val is None or N_val > 999: continue
                for q in [1, 2, 3, 4, 5, 6]:
                    b_val = d ** q
                    if b_val > 9: continue

                    # N representation
                    N_digits_options = []
                    if 1 <= N_val <= 9:
                        if N_val not in one_digits and N_val != c and N_val != d and N_val != b_val:
                            N_digits_options.append(({N_val}, str(N_val)))
                    elif 10 <= N_val <= 99:
                        a, bb = N_val // 10, N_val % 10
                        if a != bb and a > 0 and bb > 0:
                            N_d = {a, bb}
                            if not (N_d & one_digits) and c not in N_d and d not in N_d and b_val not in N_d:
                                N_digits_options.append((N_d, f"{a}{bb}"))

                    for S_N, N_expr in N_digits_options:
                        S_fixed = one_digits | S_N | {b_val} | {c, d}
                        if len(S_fixed) != len(one_digits) + len(S_N) + 1 + 2:
                            continue  # overlap

                        digit_universe = set(range(10)) if one_expr == '0!' else set(range(1, 10))
                        remaining = digit_universe - S_fixed

                        rlist = sorted(remaining)
                        R = len(rlist)
                        for mask in range(1, (1 << R) - 1):
                            Y_d = frozenset(rlist[i] for i in range(R) if mask & (1 << i))
                            m_d = frozenset(rlist[i] for i in range(R) if not (mask & (1 << i)))

                            if not Y_d or not m_d: continue

                            # 0 not allowed as a leading digit by itself in a tower exponent
                            Y_vals = gen_values(tuple(sorted(Y_d)))
                            m_vals = gen_values(tuple(sorted(m_d)))

                            for Y, Y_str in Y_vals.items():
                                if Y < 1 or Y > 1000: continue
                                target_m = r + q * Y
                                if target_m in m_vals and target_m >= 1:
                                    m_str = m_vals[target_m]
                                    try:
                                        if Y < 100:
                                            log_n_val = (b_val ** Y) * math.log10(c)
                                        else:
                                            log_n_val = float('inf')
                                        log_log = math.log10(log_n_val) if log_n_val > 1 else -1
                                    except (ValueError, OverflowError):
                                        log_log = -1
                                        log_n_val = -1

                                    digits_used = sorted(list(one_digits) + list(S_N) + [b_val, c, d] + list(Y_d) + list(m_d))
                                    universe_list = sorted(digit_universe)
                                    if digits_used == universe_list:
                                        results.append({
                                            'one_expr': one_expr,
                                            'N': N_val, 'N_expr': N_expr,
                                            'c': c, 'd': d, 'r': r, 'q': q, 'b': b_val,
                                            'Y': Y, 'Y_expr': Y_str,
                                            'm': target_m, 'm_expr': m_str,
                                            'log_log_n': log_log,
                                            'pandigital_set': len(universe_list),
                                        })

print(f"Found {len(results)} valid formulas across both 1-9 and 0-9 pandigital.")
print()

# Dedupe
seen = set()
unique = []
for r in results:
    key = (r['one_expr'], r['N'], r['b'], r['c'], r['d'], r['Y'], r['m'])
    if key not in seen:
        seen.add(key)
        unique.append(r)

print(f"After dedup: {len(unique)} unique.")
unique.sort(key=lambda x: -x['log_log_n'])

print("\nTop 20 results (sorted by log10(log10(n)) — bigger = more correct digits):")
print("-"*72)
for i, r in enumerate(unique[:20]):
    formula = f"({r['one_expr']} + {r['N_expr']}^{{-{r['b']}^{r['Y_expr']}}})^{{{r['c']}^{{{r['d']}^{r['m_expr']}}}}}"
    print(f"\n#{i+1} [pandigital {r['pandigital_set']} digits]:")
    print(f"  {formula}")
    print(f"  Y={r['Y']}, m={r['m']}, log10(log10(n))={r['log_log_n']:.4f}")
