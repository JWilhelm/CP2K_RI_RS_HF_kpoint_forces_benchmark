# HSE06 forces and stress with k-points: CP2K pull request 7344 against the CP2K master it is based on

[Pull request 7344](https://github.com/cp2k/cp2k/pull/7344) speeds up the analytic derivatives of the RI-RS fit coefficients d_lP (routine `forces_stress_from_d_lP_analytic`) in Hartree-Fock exchange with k-points. This repository compares energies, forces, stress, run time and memory for larger calculations than the one of the pull request, including cases chosen because the change could make them slower.

- "current": CP2K master, revision 077fff4928. "PR": the same revision with pull request 7344 merged.
- Computer: Otus (Paderborn Center for Parallel Computing), 2 x AMD EPYC 9655 per node (192 cores), GCC 14.3.0, OpenBLAS with one thread. Both versions run one after the other on the same nodes.
- Two builds of each version: the CMake release build (`-O3`) and the same with `-march=native`.
- HSE06 with RI-RS exchange, `D_LP_COMPUTATION ANALYTIC`, `EPS_FILTER 1.0E-10`, `EPS_DEFAULT 1.0E-14`, 3 RI functions and 8 grid points per AO function, started from converged PBE orbitals. One atom is moved by 0.05 Å along each axis (not in CO₂ and Al₂O₃, whose forces are not zero by symmetry).

## Test cases

| Folder | Atoms | Basis set (GTH pseudopotentials) | k-mesh | AO functions | Why |
|---|---|---|---|---|---|
| `Si_aug-DZVP_k8` | 2 | aug-DZVP-MOLOPT-GTH tier 2 | 8x8x8 | 58 | standard case |
| `MgO_aug-DZVP_k8` | 2 | aug-DZVP-MOLOPT-GTH tier 2 | 8x8x8 | 47 | standard case |
| `NaCl_aug-DZVP_k8_gamma` | 2 | aug-DZVP-MOLOPT-GTH tier 2 | 8x8x8, Γ-centred | 47 | mesh with Γ |
| `AlN_wurtzite_aug-DZVP_k8` | 4 | aug-DZVP-MOLOPT-GTH tier 2 | 8x8x8 | 116 | hexagonal cell |
| `GaAs_aug-TZVP_k8` | 2 | aug-TZVP-MOLOPT-GTH tier 2 | 8x8x8 | 120 | large basis set, many functions per atom |
| `SiC_aug-DZVP_k7` | 2 | aug-DZVP-MOLOPT-GTH tier 2 | 7x7x7 | 58 | odd mesh |
| `C_diamond_TZV2P_k8` | 2 | TZV2P-MOLOPT-GTH | 8x8x8 | 44 | short lattice constant, many neighbours |
| `Si_aug-DZVP_t1_k16` | 2 | aug-DZVP-MOLOPT-GTH tier 1 | 16x16x16 | 44 | very many k-points |
| `CO2_solid_aug-DZVP_t1_k4` | 12 | aug-DZVP-MOLOPT-GTH tier 1 | 4x4x4 | 264 | molecular crystal, few overlapping AO products |
| `Al2O3_aug-DZVP_k5` | 10 | aug-DZVP-MOLOPT-GTH tier 2 | 5x5x5 | 290 | atoms in many different surroundings |
| `Si64_aug-DZVP_t1_k3`, `..._k4` | 64 | aug-DZVP-MOLOPT-GTH tier 1 | 3x3x3, 4x4x4 | 1408 | large cell, memory and MPI communication |
| `Si_ADMM_k6_as_in_the_PR` | 2 | ADMM, regtest `02_RIRS_PBE0_Si_ADMMS_forces_stress.inp` with 6x6x6 | 6x6x6 | 26 | as in the pull request text, 4 ranks with 1 thread (own reconstruction, the input of the pull request is not public) |
| `Si_ADMM_k6_tight_thresholds` | 2 | the same with `EPS_DEFAULT 1.0E-12`, `EPS_FILTER 1.0E-8`, 3 RI functions and 8 grid points per AO function | 6x6x6 | 26 | the same, thresholds for accurate results |

## Cancelled runs

AlN: the runs of the CP2K master are complete (13036 s, and 12856 s with `-march=native`), the runs of the pull request were stopped about 40 minutes after their start, because the other results were sufficient. There is therefore no comparison for AlN (`NOT FINISHED` in the table).

Diamond with aug-DZVP-MOLOPT-GTH tier 2 and tier 1 on 8x8x8 was stopped during the run of the CP2K master: the estimated time was more than 6 h per run on one node. TZV2P-MOLOPT-GTH on one node was stopped because the runs did not fit into the time limit, and was run on four nodes instead (only with `-march=native`). These outputs are in `cancelled/`. No run of the pull request failed.

## Results

`cases/<case>/<version>_[native_]N<nodes>_<ranks per node>x<threads>[_rep<repetition>]/hse.out.gz` are the outputs, `results.csv` holds the table below, `scripts/` the input generator, the job scripts and the evaluation. Host, user and folder names are replaced by `<removed>`.

| case | compiler flags | nodes | ranks per node | threads per rank | repetition | d_lP forces, current [s] | d_lP forces, PR [s] | d_lP forces, change [%] | total, current [s] | total, PR [s] | total, change [%] | max force difference [Ha/bohr] | max stress difference [bar] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Al2O3_aug-DZVP_k5 | -O3 | 2 | 24 | 8 | 1 | 5439.1 | 4492.0 | -17.4 | 6569.7 | 5625.6 | -14.4 | 2.3e-11 | 3.7e-05 |
| Al2O3_aug-DZVP_k5 | -O3 -march=native | 2 | 24 | 8 | 1 | 5259.9 | 4392.1 | -16.5 | 6356.8 | 5489.0 | -13.7 | 1.8e-11 | 4.7e-05 |
| AlN_wurtzite_aug-DZVP_k8 | -O3 | 1 | 24 | 8 | 1 |  |  | NOT FINISHED |  |  |  |  |  |
| AlN_wurtzite_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 8 | 1 |  |  | NOT FINISHED |  |  |  |  |  |
| CO2_solid_aug-DZVP_t1_k4 | -O3 | 1 | 24 | 8 | 1 | 1468.8 | 1170.3 | -20.3 | 1942.2 | 1643.7 | -15.4 | 1.1e-11 | 1.8e-05 |
| CO2_solid_aug-DZVP_t1_k4 | -O3 -march=native | 1 | 24 | 8 | 1 | 1431.9 | 1143.3 | -20.1 | 1895.7 | 1607.9 | -15.2 | 1.7e-11 | 1.6e-05 |
| C_diamond_TZV2P_k8 | -O3 -march=native | 4 | 24 | 8 | 1 | 2962.5 | 2383.1 | -19.6 | 3924.6 | 3345.7 | -14.8 | 3.0e-12 | 4.0e-05 |
| GaAs_aug-TZVP_k8 | -O3 | 1 | 24 | 8 | 1 | 5129.9 | 5288.6 | +3.1 | 6265.7 | 6424.1 | +2.5 | 1.8e-12 | 9.9e-06 |
| GaAs_aug-TZVP_k8 | -O3 -march=native | 1 | 24 | 8 | 1 | 5130.9 | 5280.8 | +2.9 | 6251.6 | 6401.6 | +2.4 | 2.0e-12 | 6.9e-06 |
| GaAs_aug-TZVP_k8 | -O3 -march=native | 4 | 24 | 8 | 1 | 1312.0 | 1350.3 | +2.9 | 1694.2 | 1731.9 | +2.2 | 4.5e-13 | 2.0e-05 |
| GaAs_aug-TZVP_k8 | -O3 -march=native | 4 | 24 | 8 | 2 | 1308.1 | 1348.6 | +3.1 | 1696.1 | 1731.8 | +2.1 | 1.0e-12 | 5.7e-06 |
| MgO_aug-DZVP_k8 | -O3 | 1 | 24 | 8 | 1 | 893.9 | 788.0 | -11.8 | 1148.8 | 1043.2 | -9.2 | 7.9e-13 | 3.1e-05 |
| MgO_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 8 | 1 | 865.4 | 771.3 | -10.9 | 1114.1 | 1020.7 | -8.4 | 9.4e-13 | 1.3e-05 |
| NaCl_aug-DZVP_k8_gamma | -O3 | 1 | 12 | 16 | 1 | 54.2 | 49.5 | -8.6 | 99.6 | 94.9 | -4.8 | 4.3e-13 | 1.1e-05 |
| NaCl_aug-DZVP_k8_gamma | -O3 | 1 | 192 | 1 | 1 | 59.7 | 52.0 | -12.9 | 118.0 | 110.1 | -6.7 | 1.0e-14 | 2.7e-08 |
| NaCl_aug-DZVP_k8_gamma | -O3 | 1 | 24 | 8 | 1 | 53.2 | 48.5 | -8.9 | 88.1 | 83.2 | -5.5 | 4.2e-13 | 1.0e-05 |
| NaCl_aug-DZVP_k8_gamma | -O3 | 1 | 24 | 8 | 2 | 53.1 | 48.4 | -8.7 | 87.4 | 83.6 | -4.4 | 1.8e-13 | 9.0e-06 |
| NaCl_aug-DZVP_k8_gamma | -O3 | 1 | 24 | 8 | 3 | 53.0 | 48.4 | -8.8 | 87.2 | 82.9 | -4.9 | 1.5e-13 | 7.0e-06 |
| NaCl_aug-DZVP_k8_gamma | -O3 -march=native | 1 | 12 | 16 | 1 | 52.9 | 49.0 | -7.4 | 98.4 | 94.3 | -4.2 | 6.9e-14 | 4.1e-06 |
| NaCl_aug-DZVP_k8_gamma | -O3 -march=native | 1 | 192 | 1 | 1 | 57.3 | 50.8 | -11.3 | 115.3 | 108.9 | -5.6 | 6.0e-15 | 2.7e-08 |
| NaCl_aug-DZVP_k8_gamma | -O3 -march=native | 1 | 24 | 8 | 1 | 52.0 | 47.7 | -8.1 | 86.3 | 82.0 | -5.0 | 1.5e-13 | 6.5e-06 |
| NaCl_aug-DZVP_k8_gamma | -O3 -march=native | 1 | 24 | 8 | 2 | 52.0 | 47.7 | -8.3 | 86.3 | 82.0 | -5.1 | 4.6e-13 | 1.4e-05 |
| Si64_aug-DZVP_t1_k3 | -O3 | 4 | 24 | 8 | 1 | 326.5 | 281.2 | -13.9 | 1242.0 | 1197.5 | -3.6 | 8.2e-13 | 9.1e-07 |
| Si64_aug-DZVP_t1_k3 | -O3 -march=native | 4 | 24 | 8 | 1 | 318.5 | 274.5 | -13.8 | 1233.2 | 1192.8 | -3.3 | 1.0e-12 | 8.2e-07 |
| Si64_aug-DZVP_t1_k4 | -O3 | 4 | 24 | 8 | 1 | 535.1 | 410.5 | -23.3 | 1625.3 | 1508.5 | -7.2 | 6.9e-13 | 1.3e-06 |
| Si64_aug-DZVP_t1_k4 | -O3 -march=native | 4 | 24 | 8 | 1 | 515.5 | 394.3 | -23.5 | 1608.5 | 1487.8 | -7.5 | 5.7e-13 | 7.5e-07 |
| SiC_aug-DZVP_k7 | -O3 | 1 | 24 | 8 | 1 | 4254.8 | 3778.2 | -11.2 | 5622.2 | 5146.1 | -8.5 | 1.8e-12 | 5.4e-05 |
| SiC_aug-DZVP_k7 | -O3 -march=native | 1 | 24 | 8 | 1 | 4189.6 | 3720.3 | -11.2 | 5559.8 | 5091.0 | -8.4 | 1.7e-12 | 1.8e-05 |
| Si_ADMM_k6_as_in_the_PR | -O3 | 1 | 4 | 1 | 1 | 0.4 | 0.4 | +1.5 | 2.7 | 2.7 | -1.1 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_as_in_the_PR | -O3 | 1 | 4 | 1 | 2 | 0.4 | 0.4 | -0.2 | 2.6 | 2.7 | +1.2 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_as_in_the_PR | -O3 | 1 | 4 | 1 | 3 | 0.4 | 0.4 | -9.8 | 2.8 | 2.6 | -6.3 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 | 1 | 4 | 1 | 1 | 3.3 | 3.3 | +0.7 | 9.8 | 9.9 | +0.8 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 | 1 | 4 | 1 | 2 | 3.3 | 3.3 | -1.5 | 9.9 | 10.0 | +0.6 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 | 1 | 4 | 1 | 3 | 3.5 | 3.5 | -0.9 | 10.4 | 10.6 | +2.7 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 -march=native | 1 | 4 | 1 | 1 | 3.6 | 3.6 | -1.1 | 10.8 | 10.7 | -0.4 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 -march=native | 1 | 4 | 1 | 2 | 3.5 | 3.5 | +0.3 | 10.6 | 10.7 | +0.3 | 0.0e+00 | 0.0e+00 |
| Si_ADMM_k6_tight_thresholds | -O3 -march=native | 1 | 4 | 1 | 3 | 3.5 | 3.4 | -1.4 | 10.4 | 10.4 | +0.5 | 0.0e+00 | 0.0e+00 |
| Si_aug-DZVP_k8 | -O3 | 1 | 12 | 16 | 1 | 115.7 | 111.0 | -4.1 | 169.1 | 164.2 | -2.9 | 1.1e-13 | 1.4e-06 |
| Si_aug-DZVP_k8 | -O3 | 1 | 192 | 1 | 1 | 136.9 | 121.1 | -11.5 | 210.5 | 194.5 | -7.6 | 0.0e+00 | 1.0e-07 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 1 | 1 | 562.2 | 523.2 | -6.9 | 754.9 | 715.3 | -5.2 | 0.0e+00 | 0.0e+00 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 2 | 1 | 293.1 | 274.2 | -6.5 | 396.3 | 377.4 | -4.8 | 2.9e-13 | 1.5e-06 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 4 | 1 | 167.7 | 157.3 | -6.2 | 229.0 | 218.5 | -4.6 | 3.4e-13 | 1.5e-06 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 8 | 1 | 114.6 | 109.3 | -4.7 | 161.0 | 155.6 | -3.4 | 6.0e-14 | 6.1e-07 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 8 | 2 | 114.7 | 109.5 | -4.5 | 161.6 | 156.0 | -3.4 | 1.0e-13 | 1.4e-06 |
| Si_aug-DZVP_k8 | -O3 | 1 | 24 | 8 | 3 | 114.7 | 109.4 | -4.6 | 161.3 | 155.9 | -3.4 | 1.3e-13 | 1.4e-06 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 12 | 16 | 1 | 113.3 | 109.6 | -3.2 | 166.0 | 162.4 | -2.2 | 2.1e-13 | 9.3e-07 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 192 | 1 | 1 | 132.1 | 116.0 | -12.2 | 204.5 | 188.4 | -7.9 | 0.0e+00 | 1.0e-08 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 1 | 1 | 539.7 | 513.8 | -4.8 | 732.3 | 706.0 | -3.6 | 1.0e-14 | 1.0e-08 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 2 | 1 | 284.5 | 269.2 | -5.4 | 387.2 | 371.9 | -4.0 | 1.4e-13 | 6.4e-07 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 4 | 1 | 163.2 | 154.9 | -5.1 | 224.4 | 216.0 | -3.7 | 1.7e-13 | 9.9e-07 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 8 | 1 | 112.2 | 107.5 | -4.3 | 158.6 | 153.7 | -3.1 | 1.2e-13 | 1.1e-06 |
| Si_aug-DZVP_k8 | -O3 -march=native | 1 | 24 | 8 | 2 | 112.2 | 107.5 | -4.2 | 158.4 | 153.5 | -3.1 | 2.0e-13 | 7.5e-07 |
| Si_aug-DZVP_t1_k16 | -O3 | 1 | 12 | 16 | 1 | 35.1 | 31.6 | -10.0 | 100.8 | 97.2 | -3.5 | 8.0e-14 | 1.0e-06 |
| Si_aug-DZVP_t1_k16 | -O3 | 1 | 192 | 1 | 1 | 54.8 | 48.4 | -11.7 | 159.3 | 153.5 | -3.7 | 1.0e-14 | 2.0e-08 |
| Si_aug-DZVP_t1_k16 | -O3 | 1 | 24 | 8 | 1 | 36.0 | 32.4 | -10.1 | 93.5 | 89.6 | -4.2 | 7.0e-14 | 1.0e-06 |
| Si_aug-DZVP_t1_k16 | -O3 | 1 | 24 | 8 | 2 | 35.5 | 32.0 | -9.8 | 92.6 | 88.9 | -4.0 | 1.2e-13 | 1.2e-06 |
| Si_aug-DZVP_t1_k16 | -O3 | 1 | 24 | 8 | 3 | 35.5 | 31.9 | -10.2 | 92.4 | 89.0 | -3.7 | 8.0e-14 | 4.0e-07 |
| Si_aug-DZVP_t1_k16 | -O3 -march=native | 1 | 12 | 16 | 1 | 35.2 | 31.5 | -10.4 | 97.8 | 93.5 | -4.5 | 9.0e-14 | 1.3e-06 |
| Si_aug-DZVP_t1_k16 | -O3 -march=native | 1 | 192 | 1 | 1 | 55.2 | 48.7 | -11.8 | 156.5 | 149.9 | -4.3 | 1.0e-14 | 2.0e-08 |
| Si_aug-DZVP_t1_k16 | -O3 -march=native | 1 | 24 | 8 | 1 | 35.9 | 32.2 | -10.2 | 87.5 | 83.3 | -4.7 | 9.0e-14 | 6.7e-07 |
| Si_aug-DZVP_t1_k16 | -O3 -march=native | 1 | 24 | 8 | 2 | 35.9 | 32.2 | -10.4 | 87.2 | 83.8 | -3.9 | 1.6e-13 | 1.5e-06 |
