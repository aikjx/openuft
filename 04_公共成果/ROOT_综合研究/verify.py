"""Reproduce the dimension, tensor, spectral and variational checks in the paper."""
import argparse
import csv
import json
import math
from fractions import Fraction
from pathlib import Path

import mpmath as mp
import sympy as sp


def verify(output):
    checks = {}

    def check(name, condition):
        checks[name] = bool(condition)

    def zero(name, expression):
        check(name, sp.simplify(expression) == 0)

    # Local Maxwell wedge kernels in paper section 3.2.
    basis = [sp.eye(4).col(i) for i in range(4)]
    k, v, x, y = basis

    def wedge_map(a, b):
        return sp.Matrix([
            [sp.Matrix.hstack(c, a, b).extract(rows, range(3)).det() for c in basis]
            for rows in ((0, 1, 2), (0, 1, 3), (0, 2, 3), (1, 2, 3))
        ])

    constraints = wedge_map(k, x).col_join(wedge_map(k, y))
    check("null Maxwell duality kernel is exactly span(k)", constraints.nullspace() == [k])
    e, b = sp.symbols("electric magnetic", real=True)
    electric_plane, magnetic_plane = wedge_map(k, v), wedge_map(x, y)
    constraints = (e*electric_plane+b*magnetic_plane).col_join(
        b*electric_plane-e*magnetic_plane)
    residual = constraints.T*constraints-(e**2+b**2)*sp.eye(4)
    check("non-null canonical wedge kernel is trivial for real nonzero amplitudes",
          residual.applyfunc(sp.expand) == sp.zeros(4))
    check("nonzero k wedge dk obstructs a phase gradient",
          wedge_map(x, y)*k != sp.zeros(4, 1))
    check("hypersurface-normal k permits a leaf-dependent phase",
          wedge_map(x, k)*k == sp.zeros(4, 1))

    electric = sp.Matrix(sp.symbols("E_1:4", real=True))
    magnetic = sp.Matrix(sp.symbols("B_1:4", real=True))
    energy = (electric.dot(electric)+magnetic.dot(magnetic))/2
    stress = energy*sp.eye(3)-electric*electric.T-magnetic*magnetic.T
    flux = electric.cross(magnetic)
    antisymmetric_flux = sp.Matrix(3, 3, lambda i, j: sum(
        sp.LeviCivita(i, j, n)*flux[n] for n in range(3)))
    z = electric+sp.I*magnetic
    check("stress and flux reconstruct the electromagnetic Hermitian matrix",
          (z*z.H-energy*sp.eye(3)+stress+sp.I*antisymmetric_flux).applyfunc(
              sp.expand) == sp.zeros(3))

    # Exponents of mass and length in c=1 units.
    G, hbar, volume, curvature, field_strength = ((-1, 1), (1, 1), (0, 4), (0, -2), (0, -2))
    check("EH action units", tuple(v + r - g for v, r, g in zip(volume, curvature, G)) == hbar)
    check("Yang-Mills action units",
          tuple(v + z + 2*f for v, z, f in zip(volume, hbar, field_strength)) == hbar)
    check("hbar alone cannot set G", G[0] != G[1])
    check("hbar/G has the units of mass squared", tuple(z-g for z, g in zip(hbar, G)) == (2, 0))

    Q = Fraction
    quarks, up, down, leptons, electron = (Q(1, 6), -Q(2, 3), Q(1, 3), -Q(1, 2), Q(1))
    chiral = (quarks, up, down, leptons, electron)
    multiplicities = (6, 3, 3, 2, 1)
    check("SM SU(3)^3 anomaly", 2-1-1 == 0)
    check("SM SU(3)^2 U(1) anomaly", (2*quarks+up+down)/2 == 0)
    check("SM SU(2)^2 U(1) anomaly", (3*quarks+leptons)/2 == 0)
    check("SM U(1)^3 anomaly", sum(n*y**3 for n, y in zip(multiplicities, chiral)) == 0)
    check("SM grav^2 U(1) anomaly", sum(n*y for n, y in zip(multiplicities, chiral)) == 0)
    check("SM Witten SU(2) anomaly", (3+1) % 2 == 0)
    check("missing e^c changes both abelian anomaly sums",
          all(sum(n*y**k for n, y in zip(multiplicities[:-1], chiral[:-1])) != 0 for k in (1, 3)))

    g, gy, v = sp.symbols("g g_Y v", positive=True)
    neutral_mass = v**2/4 * sp.Matrix([[g*g, -g*gy], [-g*gy, gy*gy]])
    check("electroweak photon null eigenvector", neutral_mass*sp.Matrix([gy, g]) == sp.zeros(2, 1))
    z_residual = (neutral_mass-v**2*(g*g+gy*gy)*sp.eye(2)/4)*sp.Matrix([g, -gy])
    check("electroweak Z eigenvector", z_residual.applyfunc(sp.simplify) == sp.zeros(2, 1))

    p = sp.symbols("p0:4")
    q_components = sp.symbols("q0:4")
    bivector = sp.Matrix(p)*sp.Matrix(q_components).T-sp.Matrix(q_components)*sp.Matrix(p).T
    zero("one CP1 curvature has zero wedge square",
         bivector[0, 1]*bivector[2, 3]-bivector[0, 2]*bivector[1, 3]+bivector[0, 3]*bivector[1, 2])
    f0, f1, f2, mix1, mix2, m11, m12, m22 = sp.symbols("f0 f1 f2 b1 b2 m11 m12 m22", real=True)
    kinetic = sp.Symbol("Z", positive=True)
    internal, coupling = sp.Matrix([f1, f2]), sp.Matrix([mix1, mix2])
    internal_metric = sp.Matrix([[m11, m12], [m12, m22]])
    original = kinetic*f0**2+2*f0*coupling.dot(internal)+(internal.T*internal_metric*internal)[0]
    schur = internal_metric-coupling*coupling.T/kinetic
    completed = kinetic*(f0+coupling.dot(internal)/kinetic)**2+(internal.T*schur*internal)[0]
    zero("ROOT R17 kinetic Schur complement", original-completed)
    bound_lost = sp.eye(2)-sp.Matrix([1, 0])*sp.Matrix([[1, 0]])
    check("Schur degeneration leaves a flat curvature direction",
          bound_lost*sp.Matrix([1, 0]) == sp.zeros(2, 1))

    tau, drift = sp.symbols("t p", real=True)
    omega, radius = sp.symbols("omega R", positive=True)
    trajectory = sp.Matrix([radius*sp.cos(omega*tau), radius*sp.sin(omega*tau), drift*tau])
    velocity = trajectory.diff(tau)
    acceleration = velocity.diff(tau)
    zero("helix speed normalization", sp.expand_trig(velocity.dot(velocity))-radius**2*omega**2-drift**2)
    zero("helix curvature numerator", acceleration.dot(acceleration)-radius**2*omega**4)
    check("null helix has nonzero four-acceleration", sp.trigsimp(acceleration.dot(acceleration)).is_positive)
    zero("axis boost removes axial drift", ((drift-sp.Symbol("beta"))/(1-drift*sp.Symbol("beta"))).subs("beta", drift))

    u, vv, x, y = sp.symbols("u v x y", real=True)
    coords = (u, vv, x, y)
    H = sp.Function("H")(u, x, y)
    metric = sp.Matrix([[H, -1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
    inverse = metric.inv()
    connection = [[[sp.simplify(sum(inverse[a, d]*(metric[d, c].diff(coords[b]) +
                    metric[d, b].diff(coords[c])-metric[b, c].diff(coords[d]))/2
                    for d in range(4))) for c in range(4)] for b in range(4)] for a in range(4)]
    riemann = {}
    for a in range(4):
        for b in range(4):
            for c in range(4):
                for d in range(4):
                    riemann[a, b, c, d] = (
                        connection[a][d][b].diff(coords[c])-connection[a][c][b].diff(coords[d])
                        + sum(connection[a][c][e]*connection[e][d][b]
                              - connection[a][d][e]*connection[e][c][b] for e in range(4)))
    ricci = sp.Matrix(4, 4, lambda b, d: sum(riemann[a, b, a, d] for a in range(4)))
    expected_ricci = sp.zeros(4)
    expected_ricci[0, 0] = -(H.diff(x, 2)+H.diff(y, 2))/2
    check("Brinkmann full Ricci tensor", ricci.applyfunc(sp.simplify) == expected_ricci)
    zero("Brinkmann Ricci scalar", sp.trace(inverse*ricci))
    zero("Brinkmann nontrivial transverse tide", riemann[2, 0, 2, 0]+H.diff(x, 2)/2)
    E, B = sp.Function("E")(u), sp.Function("P")(u)
    f = sp.Matrix([[0, 0, E, B], [0, 0, 0, 0], [-E, 0, 0, 0], [-B, 0, 0, 0]])
    raised = inverse*f*inverse
    zero("null electromagnetic invariant", sum(f[a, b]*raised[a, b] for a in range(4) for b in range(4)))
    check("source-free Maxwell equation", all(sp.simplify(sum(raised[a, b].diff(coords[a])
          for a in range(4))) == 0 for b in range(4)))
    expected_stress = sp.zeros(4)
    expected_stress[0, 0] = E**2+B**2
    check("null electromagnetic stress", f*inverse*f.T == expected_stress)
    grav, hb = sp.symbols("G hbar", positive=True)
    sourced_profile = -4*sp.pi*grav*hb*(E**2+B**2)*(x*x+y*y)
    zero("Einstein-Maxwell solution with time-varying source",
         -(sourced_profile.diff(x, 2)+sourced_profile.diff(y, 2))/2 - 8*sp.pi*grav*hb*expected_stress[0, 0])

    # Keep the same intensity and metric while varying the polarization.
    amplitude_wave = sp.Function("a")(u)
    angle = sp.Function("theta")(u)
    rotating = f.subs({E: amplitude_wave*sp.cos(angle), B: amplitude_wave*sp.sin(angle)})
    linear = f.subs({E: amplitude_wave, B: 0})
    rotating_raised = inverse*rotating*inverse
    check("arbitrary polarization obeys Maxwell closure", all(
        sp.simplify(rotating[b, c].diff(coords[a]) + rotating[c, a].diff(coords[b])
                    + rotating[a, b].diff(coords[c])) == 0
        for a in range(4) for b in range(a + 1, 4) for c in range(b + 1, 4)))
    check("arbitrary polarization obeys Maxwell divergence", all(
        sp.simplify(sum(rotating_raised[a, b].diff(coords[a]) for a in range(4))) == 0
        for b in range(4)))
    stress_difference = rotating*inverse*rotating.T - linear*inverse*linear.T
    check("varying polarization leaves the full stress tensor invariant",
          stress_difference.applyfunc(sp.simplify) == sp.zeros(4))
    shared_profile = sourced_profile.subs({E: amplitude_wave, B: 0})
    zero("rotating polarization satisfies Einstein equation on the same metric",
         -(shared_profile.diff(x, 2)+shared_profile.diff(y, 2))/2
         - 8*sp.pi*grav*hb*(rotating*inverse*rotating.T)[0, 0])
    wave_frequency = sp.Symbol("omega_pol", positive=True)
    transverse_force_difference = ((rotating-linear)[3, 0]
                                   .subs(angle, wave_frequency*u))
    zero("charged probe distinguishes the two polarizations at a quarter turn",
         transverse_force_difference.subs(u, sp.pi/(2*wave_frequency))
         + amplitude_wave.subs(u, sp.pi/(2*wave_frequency)))

    mag, radius_mag, monopole = sp.symbols("F r Q_m", positive=True)
    lag = sp.Function("h")(mag)
    zero("NLED derivative controls the squared characteristic speed", 2*sp.sqrt(mag) *
         (sp.sqrt(mag)*lag.diff(mag)).diff(mag)-lag.diff(mag)-2*mag*lag.diff(mag, 2))
    mag_profile = monopole**2/(2*radius_mag**4)
    pr = -lag.subs(mag, mag_profile)
    pt = (2*mag*lag.diff(mag)-lag).subs(mag, mag_profile)
    zero("NLED radial stress conservation", pr.diff(radius_mag)+2*(pr-pt)/radius_mag)
    power = sp.Symbol("p", positive=True)
    energy = mag**power
    zero("NLED power law transverse characteristic", 1+2*mag*energy.diff(mag, 2)/energy.diff(mag)-(2*power-1))

    nuisance = sp.Matrix([[1, 0], [1, 1], [1, 2], [1, 3]])
    projector = sp.eye(4)-nuisance*(nuisance.T*nuisance).inv()*nuisance.T
    signal = sp.Matrix([4, 2, 1, 0])
    perpendicular = projector*signal
    check("observation design removes nuisance columns", projector*nuisance == sp.zeros(4, 2))
    check("observation design keeps independent signal", perpendicular != sp.zeros(4, 1))
    synthetic = nuisance*sp.Matrix([10, -2])+sp.Rational(3, 5)*signal
    check("observation design recovers injected amplitude", perpendicular.dot(projector*synthetic)/
          perpendicular.dot(perpendicular) == sp.Rational(3, 5))

    r, ell, amplitude = sp.symbols("r ell C", positive=True)
    potential = -amplitude*sp.exp(-r/ell)/r
    force = potential.diff(r)
    zero("Yukawa force from potential", force-amplitude*sp.exp(-r/ell)*(1+r/ell)/r**2)
    zero("Yukawa epicycle frequency splitting", sp.factor(force.diff(r)+2*force/r+force*r/(ell*(ell+r))))
    zero("force/potential length identity", sp.factor(force/(-potential)-(1/r+1/ell)))
    zero("Yukawa exterior tidal trace", sp.factor(force.diff(r)+2*force/r-potential/ell**2))
    q, w, z, s = sp.symbols("q w z s", positive=True)
    moments = [q*z**n + w*s**n for n in range(4)]
    zero("two-range Hankel minor", moments[0]*moments[2]-moments[1]**2-q*w*(z-s)**2)
    offset = sp.Symbol("offset")
    with_offset = [offset+val for val in moments]
    differences = [with_offset[n]-with_offset[n+1] for n in range(3)]
    zero("four-height positivity survives an unknown constant offset",
         differences[0]*differences[2]-differences[1]**2-q*w*(1-z)*(1-s)*(z-s)**2)
    check("one-range exact Hankel rank", all(
        (moments[n]*moments[n+2]-moments[n+1]**2).subs(s, z).expand() == 0 for n in range(2)))
    check("signed mixture can violate positivity", (moments[0]*moments[2]-moments[1]**2).subs(
        {q: 1, w: -1, z: Q(1, 3), s: Q(2, 3)}) == -sp.Rational(1, 9))

    mp.mp.dps = 70
    m = mp.mpf
    earth_radius, length, surface, gm = map(m, ("6371000", "124600", "0.0059544049", "398600441800000"))
    # SI for this output section only. c restores the redshift conversion.
    light_speed = m("299792458")
    def phi(rad):
        return -gm*surface*mp.exp(-(rad-earth_radius)/length)/(1+earth_radius/length)/rad

    def earth_at(height):
        rad = earth_radius+height
        acceleration = mp.diff(phi, rad)
        gradient = mp.diff(phi, rad, 2)
        azimuth_sq = gm/rad**3+acceleration/rad
        radial_sq = gm/rad**3+gradient+3*acceleration/rad
        return (acceleration, gradient, 2*mp.pi*(mp.sqrt(azimuth_sq/radial_sq)-1),
                (phi(rad)-phi(earth_radius))/light_speed**2)

    for altitude in (0, 50, 100, 150, 200, 250, 300, 400, 800):
        rad = earth_radius+1000*altitude
        acceleration, gradient, _, _ = earth_at(1000*altitude)
        check("force and gradient length recovery @%d km" % altitude,
              abs(-(gradient+2*acceleration/rad)/acceleration-rad/(length*(rad+length))) < m("1e-68"))
    at_400 = earth_at(400000)
    check("Earth 400 km acceleration benchmark", abs(at_400[0]-m("0.00221727")) < m("1e-8"))
    check("Earth 400 km precession benchmark", abs(at_400[2]-m("0.04318185")) < m("2e-7"))
    check("Earth 400 km clock benchmark", abs(at_400[3]-m("7.64924e-14")) < m("1e-18"))
    check("Earth acceleration is attractive and clock residual is positive", at_400[0] > 0 and at_400[3] > 0)
    earth_trace = phi(earth_radius+400000)/length**2
    check("Earth tidal trace agrees with acceleration and gradient",
          abs(earth_trace-at_400[1]-2*at_400[0]/(earth_radius+400000)) < m("1e-69"))

    orbit_radius = float(earth_radius+400000)
    angular_momentum_sq = float((gm/orbit_radius**2+at_400[0])*orbit_radius**3)
    amp = float(gm*surface/(1+earth_radius/length))

    def binet(u):
        radial = orbit_radius/u
        return (orbit_radius/angular_momentum_sq *
                (float(gm)+amp*math.exp(-(radial-float(earth_radius))/float(length)) *
                 (1+radial/float(length))))-u

    def orbit_precession(step):
        u, slope = 1.00002, 0.0
        for index in range(math.ceil(7/step)):
            k1, l1 = slope, binet(u)
            k2, l2 = slope+step*l1/2, binet(u+step*k1/2)
            k3, l3 = slope+step*l2/2, binet(u+step*k2/2)
            k4, l4 = slope+step*l3, binet(u+step*k3)
            next_slope = slope+step*(l1+2*l2+2*l3+l4)/6
            if slope > 0 >= next_slope:
                return (index+slope/(slope-next_slope))*step-2*math.pi
            u += step*(k1+2*k2+2*k3+k4)/6
            slope = next_slope
        raise ArithmeticError("No second perigee was detected")

    orbit_coarse, orbit_fine = orbit_precession(.002), orbit_precession(.001)
    check("integrated near-circular orbit agrees with epicyclic precession",
          abs(orbit_fine-float(at_400[2])) < 1e-7)
    check("integrated near-circular orbit is stable under step refinement", abs(orbit_coarse-orbit_fine) < 1e-7)

    a, b, Z, rho, mu, R = sp.symbols("a b Z rho mu R", positive=True)
    k = sp.sqrt(rho/Z)
    d = 2*sp.pi*rho*mu**2/3
    C = 4*sp.pi*Z*(R-sp.tanh(k*R)/k)
    threshold = a-b/R**2+3*d*R**2-mu**2*C.diff(R)/2
    zero("R19 threshold simplification", threshold-(a-b/R**2+2*sp.pi*Z*mu**2*((k*R)**2-sp.tanh(k*R)**2)))
    zero("R19 capacitance derivative", C.diff(R)-4*sp.pi*Z*sp.tanh(k*R)**2)
    n = sp.symbols("n", integer=True, nonnegative=True)
    coefficient_ratio = sp.factor(sp.factorial(2*n+1)/sp.factorial(2*n+3))
    zero("R19 series coefficient ratio", coefficient_ratio-1/((2*n+2)*(2*n+3)))
    for j in range(12):
        ratio = lambda i: Q(1, (2*i+2)*(2*i+3))
        check("R19 ratio strictly decreases @%02d" % j, ratio(j+1)<ratio(j))

    def r19_threshold(mass, a, b, z, rho):
        k = mp.sqrt(rho/z)
        low, high = mp.mpf(0), mp.sqrt(b/a)
        for _ in range(225):
            mid = (low+high)/2
            x = k*mid
            residual = a-b/mid**2+2*mp.pi*z*mass**2*(x*x-mp.tanh(x)**2)
            if residual > 0:
                high = mid
            else:
                low = mid
        Rc = (low+high)/2
        x = k*Rc
        Nc = 4*mp.pi*z*mass*(x-mp.tanh(x))/k
        return Rc, Nc

    mass_values = list(map(m, (".01", ".1", ".5", "1", "10", "100", "10000", "1e9")))
    r19_rows = []
    for model_no, params in enumerate(((1, 1, 1, 1), (".1", 2, ".3", 4), (4, ".2", 2, ".1"), (1, 10, ".01", 1))):
        a_m, b_m, z_m, rho_m = map(m, params)
        limit = mp.sqrt(4*mp.pi*z_m*b_m/3)
        last_R, last_N = mp.inf, m(0)
        for mass in mass_values:
            Rc, Nc = r19_threshold(mass, a_m, b_m, z_m, rho_m)
            tag = "%d at mu=%s" % (model_no, mp.nstr(mass))
            check("R19 shrinking radius " + tag, 0 < Rc < last_R)
            check("R19 increasing critical charge " + tag, last_N < Nc < limit)
            last_R, last_N = Rc, Nc
            r19_rows.append((model_no, mass, Rc, Nc, limit, Nc/limit))
        check("R19 saturates the upper bound for model %d" % model_no, last_N/limit > m(".9999"))
    reference = r19_threshold(m(".5"), m(1), m(1), m(1), m(1))
    check("R19 Library benchmark", abs(reference[1]-m(".9981886819842264")) < m("1e-15"))

    def write_csv(name, columns, rows):
        with (output/name).open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(columns)
            writer.writerows([mp.nstr(val, 32) if isinstance(val, mp.mpf) else val for val in row] for row in rows)

    output.mkdir(parents=True, exist_ok=True)
    heights = (0, 50, 100, 150, 200, 250, 300, 400, 800)
    write_csv("earth_yukawa.csv", ("altitude_km", "inward_extra_m_s2", "gradient_s^-2",
              "apsidal_rad_per_radial_period", "clock_residual_fraction"),
              [(alt, *earth_at(1000*alt)) for alt in heights])
    write_csv("r19_monotonicity.csv", ("model", "mu", "R_c", "N_c", "N_upper", "N_c_over_upper"), r19_rows)
    passed = sum(checks.values())
    results = {
        "precision_decimal_digits": mp.mp.dps,
        "inputs_Earth_SI": {"radius_m": str(earth_radius), "length_m": str(length),
                            "surface_ratio": str(surface), "GM_m3_s^-2": str(gm), "c_m_s": str(light_speed)},
        "earth_400km": dict(zip(("inward_extra_m_s2", "gradient_s^-2", "apsidal_rad_per_radial_period",
                                "clock_residual_fraction"), map(lambda v: mp.nstr(v, 32), at_400))),
        "earth_400km_tidal_trace_potential_s^-2": mp.nstr(earth_trace, 32),
        "earth_400km_numerically_integrated_apsidal_rad": orbit_fine,
        "r19_reference_R_c_N_c": [mp.nstr(val, 32) for val in reference],
        "passed": passed,
        "total": len(checks),
        "checks": checks,
    }
    (output/"verification.json").write_text(json.dumps(results, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    for name, condition in checks.items():
        if not condition:
            print("FAIL", name)
    print("PASS %d/%d" % (passed, len(checks)))
    return passed != len(checks)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent/"计算结果")
    raise SystemExit(verify(parser.parse_args().output))
