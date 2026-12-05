# -*- coding: utf-8 -*-
"""J135 / volume 156: exact-form audit of the H3 x R torsion slice."""
from fractions import Fraction as F


def add(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, F(0)) + v
        if out[k] == 0:
            del out[k]
    return out


def scale(a, c):
    return {k: F(c) * v for k, v in a.items() if F(c) * v}


def wedge_basis(a, b):
    if set(a) & set(b):
        return None, 0
    seq = a + b
    inversions = sum(seq[i] > seq[j] for i in range(len(seq)) for j in range(i + 1, len(seq)))
    return tuple(sorted(seq)), (-1 if inversions % 2 else 1)


def wedge(a, b):
    out = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            key, sign = wedge_basis(ka, kb)
            if key is not None:
                out[key] = out.get(key, F(0)) + sign * va * vb
                if out[key] == 0:
                    del out[key]
    return out


def d_basis(indices):
    """Maurer--Cartan equations: d sigma^3=-sigma^1^sigma^2; others closed."""
    out = {}
    for pos, idx in enumerate(indices):
        if idx != 2:
            continue
        prefix, suffix = indices[:pos], indices[pos + 1:]
        kp, sp = wedge_basis(prefix, (0, 1))
        if kp is None:
            continue
        kf, sf = wedge_basis(kp, suffix)
        if kf is not None:
            # Leibniz sign (-1)^pos and d sigma^3 = -sigma^1^sigma^2.
            out[kf] = out.get(kf, F(0)) + ((-1) ** (pos + 1)) * sp * sf
    return {k: v for k, v in out.items() if v}


def exterior_d(form):
    out = {}
    for indices, coeff in form.items():
        for key, value in d_basis(indices).items():
            out[key] = out.get(key, F(0)) + coeff * value
            if out[key] == 0:
                del out[key]
    return out


def hodge_basis(indices):
    complement = tuple(i for i in range(4) if i not in indices)
    key, sign = wedge_basis(indices, complement)
    assert key == (0, 1, 2, 3)
    return {complement: F(sign)}


def hodge(form):
    out = {}
    for indices, coeff in form.items():
        out = add(out, scale(hodge_basis(indices), coeff))
    return out


def basis(i):
    return {(i,): F(1)}


def fmt(form):
    if not form:
        return "0"
    return " + ".join(f"{c}*sigma^{''.join(str(i + 1) for i in k)}" for k, c in sorted(form.items()))


e = [basis(i) for i in range(4)]
volume = {(0, 1, 2, 3): F(1)}
# Volume 148 indices a=0..3: e^0..e^3 = sigma^1..sigma^4;
# nonzero torsion slots are T^1=e^0^e^2 and T^3=e^0^e^3.
T = [{}, wedge(e[0], e[2]), {}, wedge(e[0], e[3])]

ny_quadratic, torsion_norm, alpha = {}, {}, {}
for a in range(4):
    ny_quadratic = add(ny_quadratic, wedge(T[a], T[a]))
    torsion_norm = add(torsion_norm, wedge(T[a], hodge(T[a])))
    alpha = add(alpha, wedge(e[a], T[a]))
ny_exact = exterior_d(alpha)

assert ny_quadratic == {}
assert torsion_norm == scale(volume, 2)
assert alpha == {(0, 1, 2): F(-1)}
assert ny_exact == {}

print("J135 exact exterior-algebra audit: PASS")
print(f"sum_a T^a ^ T_a             = {fmt(ny_quadratic)}")
print(f"sum_a T^a ^ *T_a            = {fmt(torsion_norm)}")
print(f"sum_a e^a ^ T_a             = {fmt(alpha)}")
print(f"d(sum_a e^a ^ T_a) = NY_4   = {fmt(ny_exact)}")
print("Integral on a closed quotient = 0 by exactness (Stokes).")
