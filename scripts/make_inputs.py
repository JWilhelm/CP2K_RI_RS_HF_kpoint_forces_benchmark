#!/usr/bin/env python3
"""HSE06 energy + forces + stress with RI-RS exchange (analytic d_lP) for the benchmark of cp2k/cp2k#7344.
Each case folder gets pbe.inp (writes the k-point restart) and hse.inp (started from it).
Usage: make_inputs.py <output folder>"""
import os
import sys

FCC = lambda a: [[0, a / 2, a / 2], [a / 2, 0, a / 2], [a / 2, a / 2, 0]]
Q = dict(Si=4, C=4, Mg=10, O=6, Na=9, Cl=7, Al=3, N=5, Ga=13, As=5, Zn=12)


def zincblende(a, x, y, d):
    return FCC(a), [(x, [0, 0, 0]), (y, [a / 4 + d] * 3)]


def rocksalt(a, x, y, d):
    return FCC(a), [(x, [0, 0, 0]), (y, [a / 2 + d] * 3)]


def wurtzite(a, c, u, x, y, d):
    s = 3**0.5
    cell = [[a, 0, 0], [-a / 2, a * s / 2, 0], [0, 0, c]]
    p, q = [0, a / s, 0], [a / 2, a / (2 * s), c / 2]
    # one atom moved along all three axes: no space-group operation is left except the identity
    return cell, [(x, p), (x, q), (y, [p[0], p[1], u * c]), (y, [q[0] + d, q[1] + d / 2, c / 2 + u * c + d])]


def co2(a, x):
    """Cubic phase I of solid CO2 (space group Pa-3), 4 molecules."""
    frac = [("C", c) for c in ([0, 0, 0], [0.5, 0, 0.5], [0, 0.5, 0.5], [0.5, 0.5, 0])]
    for o in ([x, x, x], [0.5 - x, -x, 0.5 + x], [-x, 0.5 + x, 0.5 - x], [0.5 + x, 0.5 - x, -x]):
        frac += [("O", o), ("O", [-v for v in o])]
    return [[a, 0, 0], [0, a, 0], [0, 0, a]], [(e, [a * v for v in r]) for e, r in frac]


def corundum(a, c, z, x):
    """Al2O3 (space group R-3c), rhombohedral primitive cell with 10 atoms."""
    s = 3**0.5
    cell = [[a / 2, a / (2 * s), c / 3], [-a / 2, a / (2 * s), c / 3], [0, -a / s, c / 3]]
    u = x + 0.25
    frac = [("Al", [v] * 3) for v in (z, 0.5 - z, -z, 0.5 + z)]
    for o in ([u, 0.5 - u, 0.25], [0.25, u, 0.5 - u], [0.5 - u, 0.25, u]):
        frac += [("O", o), ("O", [-v for v in o])]
    return cell, [(e, [sum(r[i] * cell[i][j] for i in range(3)) for j in range(3)]) for e, r in frac]


def si64(a, d):
    base = [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]
    pos = [[a * (b[i] + s + n[i]) for i in range(3)] for n in
           [(i, j, k) for i in range(2) for j in range(2) for k in range(2)] for b in base for s in (0, 0.25)]
    pos[1] = [v + d for v in pos[1]]
    return [[2 * a, 0, 0], [0, 2 * a, 0], [0, 0, 2 * a]], [("Si", r) for r in pos]


D = 0.05  # displacement in Angstrom, gives nonzero forces
CASES = {
    # name: (structure, basis, tier, mesh, Gamma-centred)
    "Si_aug-DZVP_k8": (zincblende(5.445, "Si", "Si", D), "DZVP", 2, (8, 8, 8), False),
    "MgO_aug-DZVP_k8": (rocksalt(4.208, "Mg", "O", D), "DZVP", 2, (8, 8, 8), False),
    "NaCl_aug-DZVP_k8_gamma": (rocksalt(5.643, "Na", "Cl", D), "DZVP", 2, (8, 8, 8), True),
    "AlN_wurtzite_aug-DZVP_k8": (wurtzite(3.103, 4.97, 0.3818, "Al", "N", D), "DZVP", 2, (8, 8, 8), False),
    "GaAs_aug-TZVP_k8": (zincblende(5.695, "Ga", "As", D), "TZVP", 2, (8, 8, 8), False),
    # unfavourable but realistic cases
    # no diffuse functions: with aug-DZVP tier 2 / tier 1 the d_lP forces of diamond take more than 10 h on one node
    "C_diamond_TZV2P_k8": (zincblende(3.548, "C", "C", D), "TZV2P-MOLOPT-GTH", 0, (8, 8, 8), False),
    "SiC_aug-DZVP_k7": (zincblende(4.348, "Si", "C", D), "DZVP", 2, (7, 7, 7), False),
    "Si_aug-DZVP_t1_k16": (zincblende(5.445, "Si", "Si", D), "DZVP", 1, (16, 16, 16), False),
    "CO2_solid_aug-DZVP_t1_k4": (co2(5.624, 0.1185), "DZVP", 1, (4, 4, 4), False),
    "Al2O3_aug-DZVP_k5": (corundum(4.759, 12.991, 0.35216, 0.30624), "DZVP", 2, (5, 5, 5), False),
    "Si64_aug-DZVP_t1_k4": (si64(5.445, D), "DZVP", 1, (4, 4, 4), False),
    "Si64_aug-DZVP_t1_k3": (si64(5.445, D), "DZVP", 1, (3, 3, 3), False),
}


def write(folder, name, case, hse):
    (cell, atoms), zeta, tier, mesh, gamma = case
    k = " ".join(map(str, mesh))
    if gamma:
        # Gamma-centred even mesh: shift of half a mesh spacing, 1/(2n)
        kp = f"SCHEME MACDONALD {k} " + " ".join(f"{0.5 / n if n % 2 == 0 else 0.0:.10f}" for n in mesh)
    else:
        kp = f"SCHEME MONKHORST-PACK {k}"
    xc = """      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL""" if not hse else """      &HF
        FRACTION 0.25
        &INTERACTION_POTENTIAL
          OMEGA 0.11
          POTENTIAL_TYPE SHORTRANGE
        &END INTERACTION_POTENTIAL
        &RI_RS
          D_LP_COMPUTATION ANALYTIC
          EPS_FILTER 1.0E-10
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &GRID_OPTIMIZATION
            MAX_ITER 20
            RS_AO_RATIO 8
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END HF
      &XC_FUNCTIONAL
        &PBE
          SCALE_C 1.0
          SCALE_X 0.0
        &END PBE
        &XWPBE
          OMEGA 0.11
          SCALE_X -0.25
          SCALE_X0 1.0
        &END XWPBE
      &END XC_FUNCTIONAL"""
    basis = lambda e: f"aug-{zeta}-MOLOPT-GTH-q{Q[e]}-tier-{tier}" if tier else f"{zeta}-q{Q[e]}"
    kinds = "".join(f"""    &KIND {e}
      BASIS_SET {basis(e)}
      POTENTIAL GTH-PBE0-q{Q[e]}
    &END KIND
""" for e in dict.fromkeys(a[0] for a in atoms))
    vec = "".join("      %s %.8f %.8f %.8f\n" % (l, *v) for l, v in zip("ABC", cell))
    xyz = "".join("      %s %.8f %.8f %.8f\n" % (e, *r) for e, r in atoms)
    restart = "" if not hse else "    WFN_RESTART_FILE_NAME ../pbe-RESTART.kp\n"
    printout = "" if not hse else """  &PRINT
    &FORCES ON
      NDIGITS 12
    &END FORCES
    &STRESS_TENSOR ON
    &END STRESS_TENSOR
  &END PRINT
  STRESS_TENSOR ANALYTICAL
"""
    text = f"""&GLOBAL
  PRINT_LEVEL MEDIUM
  PROJECT {'hse' if hse else 'pbe'}
  RUN_TYPE {'ENERGY_FORCE' if hse else 'ENERGY'}
  &TIMINGS
    THRESHOLD 0.0001
  &END TIMINGS
&END GLOBAL

&FORCE_EVAL
  METHOD Quickstep
{printout}  &DFT
    BASIS_SET_FILE_NAME BASIS_AUG_MOLOPT_GTH
    BASIS_SET_FILE_NAME BASIS_MOLOPT
    POTENTIAL_FILE_NAME POTENTIAL_UZH
    SORT_BASIS EXP
{restart}    &KPOINTS
      {kp}
      SYMMETRY F
    &END KPOINTS
    &MGRID
      CUTOFF 600
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-14
      METHOD GPW
    &END QS
    &SCF
      ADDED_MOS 8
      EPS_EIGVAL 1.0E-11
      EPS_SCF 1.0E-7
      MAX_SCF 200
      SCF_GUESS {'RESTART' if hse else 'ATOMIC'}
      &MIXING
        ALPHA 0.2
        BETA 0.5
        METHOD BROYDEN_MIXING
      &END MIXING
    &END SCF
    &XC
{xc}
    &END XC
  &END DFT
  &SUBSYS
    &CELL
{vec}    &END CELL
    &COORD
{xyz}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""
    os.makedirs(f"{folder}/{name}", exist_ok=True)
    with open(f"{folder}/{name}/{'hse' if hse else 'pbe'}.inp", "w") as f:
        f.write(text)


if __name__ == "__main__":
    for name, case in CASES.items():
        for hse in (False, True):
            write(sys.argv[1], name, case, hse)
