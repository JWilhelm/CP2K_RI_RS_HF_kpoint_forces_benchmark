#!/usr/bin/env python3
"""Energy, forces, stress, times and memory of current CP2K master and pull request 7344 for all finished cases."""
import glob
import os
import re

import numpy as np

ROUTINES = ["CP2K", "hfx_ri_rs_kp_forces_stress", "forces_stress_from_d_lP_analytic", "B_lattice_of_own_ri_columns"]


def read(path):
    text = open(path, errors="replace").read()
    r = {"done": "PROGRAM ENDED AT" in text}
    e = re.findall(r"ENERGY\| Total FORCE_EVAL.*?(-?\d+\.\d+)\s*$", text, re.M)
    r["E"] = float(e[-1]) if e else None
    r["F"] = np.array([[float(x) for x in m] for m in re.findall(
        r"^ FORCES\|\s+\d+\s+(-?\d\S+)\s+(-?\d\S+)\s+(-?\d\S+)\s+\d\S+\s*$", text, re.M)])
    s = re.findall(r"^ STRESS\|\s+[xyz]\s+(-?\d\S+)\s+(-?\d\S+)\s+(-?\d\S+)\s*$", text, re.M)
    r["S"] = np.array([[float(x) for x in m] for m in s[:3]])
    r["unit"] = "".join(re.findall(r"STRESS\| Analytical stress tensor \[(\w+)\]", text)[:1])
    r["scf"] = len(re.findall(r"^\s+\d+ Broy", text, re.M))
    r["t"] = {}
    for n in ROUTINES:
        m = re.findall(r"^ " + n[:30] + r"\S*\s+\d+\s+[\d.]+\s+[\d.]+\s+[\d.]+\s+[\d.]+\s+([\d.]+)\s*$", text, re.M)
        if m:
            r["t"][n] = float(m[-1])
    g = re.findall(r"holding B\(q\) of all q:\s+(\d+)", text)
    r["group"] = int(g[-1]) if g else None
    b = re.findall(r"derivative B\(T\) of rank 0 \[GB\]:\s+(\S+)", text)
    r["B"] = b[-1] if b else None
    return r


if __name__ == "__main__":
    for m in sorted(glob.glob("cases/*/master_*/hse.out")):
        p = m.replace("/master_", "/pr7344_")
        a = read(m)
        b = read(p) if os.path.exists(p) else {"done": False}
        name = "/".join(m.split("/")[1:3]).replace("master_", "")
        if not (a["done"] and b["done"]):
            print(f"{name}: not finished (master {a['done']}, PR {b['done']})")
            continue
        print(f"{name}: SCF {a['scf']}/{b['scf']}  dE {b['E'] - a['E']:.1e} Ha  max|F| {abs(a['F']).max():.2e} "
              f"max|dF| {abs(a['F'] - b['F']).max():.1e} Ha/bohr  max|S| {abs(a['S']).max():.3e} "
              f"max|dS| {abs(a['S'] - b['S']).max():.1e} {a['unit']}  ranks/group {a['group']}/{b['group']}  B(T) {a['B']}/{b['B']} GB")
        for n in ROUTINES:
            x, y = a["t"].get(n), b["t"].get(n)
            if x and y:
                print(f"    {n:34s} {x:10.1f} {y:10.1f} s  {100 * (y / x - 1):+6.1f} %")
