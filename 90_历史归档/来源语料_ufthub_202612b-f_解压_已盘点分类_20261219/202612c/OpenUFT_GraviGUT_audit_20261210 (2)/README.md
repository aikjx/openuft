# OpenUFT / ROOT — GraviGUT audit, 2026-12-10

Only c=1. Keep hbar and G dimensionful. This is an incremental research
note, not a proof of unification or a repository update.

## 1. Algebra
Use eta=diag(+,+,+,-,...,-), with three positive and eleven negative
directions. First four form Lorentz space; last ten are internal.
so(3,11) = so(3,1) + so(10) + (4,10) as a module.
Dimensions 91=6+45+40. Trace form on generators J_ij is diagonal,
tr(J_ij^2)=-2 eta_i eta_j. Its signature is (33,58).
A plain Yang-Mills kinetic term using this form on an independent
connection over a fixed Lorentzian background cannot give all generators
the same healthy transverse kinetic sign. This is not a no-go for
constrained or symmetry-broken gravitational theories.

## 2. Fermions
The complex 14D Weyl spinor has dimension 64; in signature (3,11)
the Majorana-Weyl real condition gives 64 real components.
Under the Lorentz/internal subgroup one can obtain a single
4D chiral 16 of Spin(10) (32 complex components), as in Nesti-Percacci.
This does not predict three families or their masses.

## 3. Projected action
Introduce an eta-self-adjoint rank-4 projector P with Lorentzian image,
Q=1-P. Introduce an invertible soldering form e in im(P). Use the induced
connections P D P and Q D Q on the respective subbundles (notation means
P D restricted to sections in im P, similarly Q). Their curvatures
R_P and F_Q are not generally equal to P F P and Q F Q.
In a local adapted frame write D=d+[[omega,X],[Y,B]].
Full diagonal curvatures are R(omega)+X wedge Y and F(B)+Y wedge X.
The mixed blocks are covariant derivatives of X,Y.
The reduced action may include independently:
(1/(32 pi G)) integral eps_abcd e^a wedge e^b wedge R_P^cd
and -(hbar/(2 g_U^2)) integral sum_I F_Q^I wedge *F_Q^I.
The orientation and internal positive norm must be chosen; the Hodge
star uses the metric built from e. P and Q transform covariantly under
the enlarged group; both terms are separately invariant, so symmetry
alone does not fix their coefficient ratio. Missing: dynamics for P,e,
mixed fields, constraints and full Hamiltonian/quantum analysis.

## 4. MacDowell-Mansouri illustrative gravity sector
Separately consider a de Sitter Cartan extension of Lorentz gravity.
F^ab=R^ab-e^a wedge e^b/ell^2,
S=-ell^2/(64 pi G) integral eps_abcd F^ab wedge F^cd.
Expanding yields Euler term, EH coefficient 1/(32 pi G), and
cosmological term -Lambda/(192 pi G) times eps eeee, Lambda=3/ell^2.
This extension is not asserted to be derived from Spin(3,11).
For Lambda=1.1e-52 m^-2 and lp=1.616255e-35 m,
abs(C)/hbar=5.19e119. This illustrates the coefficient hierarchy
in this restricted normalization, not a universal prediction.

## 5. Status
Verified: algebra signature and illustrative action coefficient expansion
(numerical regression). Not verified: full propagator/constraints,
dynamical symmetry breaking, independent G/alpha/hbar, families/masses,
quantum gravity, experimental new predictions.
Run `python verify.py` (standard library only). See validation.txt.

## References
- Nesti & Percacci, Chirality in unified theories of gravity,
  Phys Rev D 81, 025010 (2010), https://doi.org/10.1103/PhysRevD.81.025010
- MacDowell-Mansouri / Cartan gravity overview:
  https://doi.org/10.1088/1361-6382/ad1c84
- Pre-geometric symmetry-breaking research:
  https://arxiv.org/abs/2512.20681
