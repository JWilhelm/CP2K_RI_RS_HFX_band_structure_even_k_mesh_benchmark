# RI-RS Hartree-Fock exchange with k-points in CP2K: band energies between the points of the k mesh

Inputs, outputs and scripts of the benchmark for the CP2K pull request "RI-RS HFX with k-points: fix band energies between the points of the k mesh".

## What is tested

Hybrid functionals with k-points can use RI-RS exchange (`DFT%XC%HF%RI_RS`). For a band structure, the exchange matrix K(k′) is computed at every k point k′ of the band path. On the points of the k mesh of the SCF, the bands of the current CP2K master (23 December 2026) are those of the SCF. Between these points they are wrong, because the term for the momentum transfer q = 0, which is proportional to S(k′)P(k′)S(k′), uses a Fourier sum of the density matrix P(R), and P(R) decays slowly in a diffuse basis. The pull request computes this term with charges of the RI-RS grid points and the density matrix on the grid.

The Γ point lies between the points of a `6x6x6` Monkhorst-Pack mesh, but it is a point of the `7x7x7` mesh. So the bands at Γ from `6x6x6` are compared with those from `7x7x7`.

- Test set, fixed before the runs: 33 cubic crystals (Si, C, SiC, BN, BP, BAs, AlP, AlAs, AlSb, GaN, GaP, GaAs, GaSb, InP, InAs, InSb, Ge, MgO, MgS, MgSe, MgTe, BaS, BaSe, BaTe, LiF, LiCl, NaCl, ZnS, ZnSe, ZnTe, CdS, CdSe, CdTe). No crystal was left out.
- Functionals: PBE0 and HSE06; basis set aug-DZVP-MOLOPT-GTH tier 1; `RI_AO_RATIO` 3, `RS_AO_RATIO` 8.
- A crystal counts as wrong if one of the occupied bands or the lowest empty band at Γ differs by more than 0.1 eV from the `7x7x7` mesh. This threshold was fixed before the results were evaluated.
- ADMM: HSE06 with the auxiliary basis admm-tz2p; here the bands on the whole band path are compared with those of the calculation without ADMM.

## Programs

Both programs of the 33 crystals are the CP2K master of 23 December 2026 with two further changes that do not concern the band structure (a faster computation of the integrals and the normalisation of the automatically generated RI basis, cp2k/cp2k#7321). They differ only in the change of this pull request. The folder `example_LiF_plain_master` holds LiF computed with the unmodified CP2K master of 24 December 2026 and with this pull request alone.

## Files

- `runs/<crystal>/`: input (`.inp`), output (`.out.gz`) and band energies (`.bs.gz`) of every run. In the `.bs.gz` files, set 1 is the band path and set 2 the points of the k mesh. The orbitals of a PBE calculation were the starting point of the SCF; without the file named in `WFN_RESTART_FILE_NAME`, CP2K starts from atomic densities.
- `default_grid_ratios/`: PBE0 for five crystals with the default `RI_AO_RATIO` and `RS_AO_RATIO`.
- `table_all_cases.py`: makes the tables below.
- `fix.patch`: the change of the pull request.


## Results

The seven crystals with denser k meshes are the five that still differ by more than 0.1 eV between `6x6x6` and `7x7x7` with the pull request (Ge, GaAs, GaSb, InAs, InSb), and Si and MgO.

### PBE0, gap at Γ (eV) for denser k meshes, with pull request

Γ is a point of the odd N x N x N meshes and lies between the points of the even ones. Limit: straight line in 1/N² through the two densest meshes.

| crystal | 5x5x5 | 7x7x7 | 9x9x9 | 11x11x11 | 6x6x6 | 8x8x8 | 10x10x10 | limit, odd | limit, even |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GaAs | 2.008 | 1.922 | 1.884 |  | 1.732 | 1.777 |  | 1.826 | 1.835 |
| GaSb | 1.398 | 1.303 | 1.259 |  | 1.073 | 1.119 |  | 1.192 | 1.178 |
| Ge | 1.445 | 1.329 | 1.276 | 1.246 | 1.048 | 1.102 | 1.131 | 1.188 | 1.181 |
| InAs | 1.077 | 0.986 | 0.940 | 0.915 | 0.753 | 0.785 | 0.805 | 0.863 | 0.840 |
| InSb | 1.111 | 1.022 | 0.979 |  | 0.799 | 0.836 |  | 0.914 | 0.883 |
| MgO | 7.145 | 7.121 | 7.113 |  | 7.088 | 7.104 |  | 7.101 | 7.124 |
| Si | 4.072 | 4.026 | 4.010 |  | 3.928 | 3.977 |  | 3.986 | 4.040 |

### PBE0, Γ point

| crystal | gap, current CP2K master, 6x6x6 (eV) | gap, with pull request, 6x6x6 (eV) | gap, 7x7x7 (eV) | error, current CP2K master (meV) | error, with pull request (meV) | change on the k mesh (meV) | change on the band path (meV) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AlAs | 3.562 | 3.566 | 3.652 | 118 | 55 | 0.06 | 139 |
| AlP | 5.002 | 4.994 | 5.045 | 101 | 33 | 0.09 | 118 |
| AlSb | 3.060 | 3.059 | 3.158 | 81 | 58 | 0.06 | 92 |
| BAs | 4.736 | 4.711 | 4.829 | 82 | 59 | 0.10 | 163 |
| BN | 11.276 | 11.265 | 11.306 | 32 | 23 | 0.17 | 177 |
| BP | 4.999 | 4.972 | 5.077 | 72 | 56 | 0.09 | 113 |
| BaS | 5.113 | 5.209 | 5.217 | 268 | 5 | 0.25 | 265 |
| BaSe | 4.485 | 4.559 | 4.571 | 116 | 8 | 0.27 | 174 |
| BaTe | 4.207 | 4.254 | 4.269 | 102 | 9 | 0.15 | 101 |
| C | 7.674 | 7.648 | 7.753 | 3327 | 63 | 0.28 | 3307 |
| CdS | 2.755 | 2.739 | 2.806 | 39 | 47 | 0.29 | 36 |
| CdSe | 2.002 | 2.018 | 2.117 | 68 | 71 | 0.09 | 41 |
| CdTe | 2.090 | 2.098 | 2.190 | 66 | 64 | 0.16 | 38 |
| GaAs | 1.686 | 1.732 | 1.922 | 140 | 116 | 0.23 | 66 |
| GaN-zb | 3.414 | 3.421 | 3.522 | 72 | 75 | 0.13 | 46 |
| GaP | 3.250 | 3.263 | 3.370 | 79 | 65 | 0.18 | 37 |
| GaSb | 1.026 | 1.073 | 1.303 | 171 | 133 | 0.21 | 75 |
| Ge | 0.990 | 1.048 | 1.329 | 214 | 155 | 0.11 | 88 |
| InAs | 0.682 | 0.753 | 0.986 | 171 | 147 | 0.19 | 86 |
| InP | 1.867 | 1.902 | 2.040 | 101 | 90 | 0.09 | 53 |
| InSb | 0.745 | 0.799 | 1.022 | 166 | 135 | 0.22 | 78 |
| LiCl | 8.230 | 8.323 | 8.331 | 126 | 6 | 0.17 | 202 |
| LiF | 8.253 | 12.115 | 12.117 | 3957 | 2 | 0.30 | 3956 |
| MgO | 7.276 | 7.088 | 7.121 | 249 | 24 | 0.32 | 255 |
| MgS | 5.161 | 5.144 | 5.171 | 15 | 18 | 0.22 | 42 |
| MgSe | 4.415 | 4.284 | 4.345 | 196 | 44 | 0.17 | 211 |
| MgTe | 3.544 | 3.525 | 3.567 | 26 | 29 | 0.11 | 39 |
| NaCl | 7.115 | 7.103 | 7.108 | 14 | 4 | 0.20 | 12 |
| Si | 3.928 | 3.928 | 4.026 | 460 | 53 | 0.11 | 433 |
| SiC | 8.335 | 8.351 | 8.386 | 1154 | 23 | 0.15 | 2332 |
| ZnS | 4.006 | 3.967 | 4.022 | 58 | 37 | 0.23 | 57 |
| ZnSe | 2.885 | 2.868 | 2.953 | 60 | 61 | 0.32 | 52 |
| ZnTe | 2.738 | 2.733 | 2.821 | 65 | 59 | 0.32 | 41 |

Error above 100 meV: current CP2K master 18 of 33, with pull request 5 of 33. Largest change on the k mesh 0.32 meV. Crystals with a change of more than 100 meV on the band path: 15 of 33. Without result: none.

### HSE06, Γ point

| crystal | gap, current CP2K master, 6x6x6 (eV) | gap, with pull request, 6x6x6 (eV) | gap, 7x7x7 (eV) | error, current CP2K master (meV) | error, with pull request (meV) | change on the k mesh (meV) | change on the band path (meV) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AlAs | 2.991 | 2.991 | 2.999 | 6 | 4 | 0.00 | 8 |
| AlP | 4.351 | 4.350 | 4.355 | 5 | 3 | 0.01 | 7 |
| AlSb | 2.519 | 2.519 | 2.529 | 7 | 5 | 0.00 | 4 |
| BAs | 4.132 | 4.130 | 4.144 | 11 | 10 | 0.01 | 13 |
| BN | 10.526 | 10.527 | 10.529 | 4 | 1 | 0.02 | 25 |
| BP | 4.370 | 4.369 | 4.380 | 10 | 8 | 0.01 | 10 |
| BaS | 4.541 | 4.545 | 4.545 | 11 | 0 | 0.01 | 11 |
| BaSe | 3.914 | 3.917 | 3.917 | 5 | 0 | 0.01 | 7 |
| BaTe | 3.630 | 3.631 | 3.632 | 4 | 0 | 0.01 | 4 |
| C | 6.990 | 6.988 | 6.999 | 457 | 6 | 0.04 | 456 |
| CdS | 2.148 | 2.148 | 2.149 | 2 | 1 | 0.01 | 2 |
| CdSe | 1.492 | 1.493 | 1.496 | 3 | 2 | 0.00 | 2 |
| CdTe | 1.574 | 1.575 | 1.578 | 4 | 2 | 0.00 | 2 |
| GaAs | 1.289 | 1.292 | 1.310 | 13 | 9 | 0.00 | 4 |
| GaN-zb | 2.814 | 2.815 | 2.821 | 7 | 3 | 0.01 | 4 |
| GaP | 2.697 | 2.698 | 2.708 | 8 | 5 | 0.00 | 2 |
| GaSb | 0.704 | 0.706 | 0.728 | 15 | 11 | 0.00 | 4 |
| Ge | 0.700 | 0.703 | 0.738 | 24 | 19 | 0.01 | 5 |
| InAs | 0.394 | 0.398 | 0.415 | 12 | 10 | 0.01 | 4 |
| InP | 1.404 | 1.406 | 1.416 | 7 | 5 | 0.00 | 3 |
| InSb | 0.443 | 0.446 | 0.462 | 12 | 9 | 0.00 | 3 |
| LiCl | 7.605 | 7.605 | 7.605 | 0 | 0 | 0.00 | 0 |
| LiF | 10.856 | 11.355 | 11.355 | 498 | 0 | 0.03 | 499 |
| MgO | 6.394 | 6.374 | 6.375 | 26 | 1 | 0.03 | 26 |
| MgS | 4.478 | 4.477 | 4.478 | 1 | 0 | 0.01 | 2 |
| MgSe | 3.665 | 3.658 | 3.660 | 11 | 2 | 0.01 | 13 |
| MgTe | 2.922 | 2.921 | 2.922 | 1 | 1 | 0.00 | 2 |
| NaCl | 6.381 | 6.381 | 6.381 | 1 | 0 | 0.01 | 1 |
| Si | 3.349 | 3.349 | 3.361 | 29 | 8 | 0.01 | 26 |
| SiC | 7.627 | 7.629 | 7.633 | 108 | 3 | 0.01 | 211 |
| ZnS | 3.339 | 3.337 | 3.339 | 3 | 1 | 0.01 | 4 |
| ZnSe | 2.304 | 2.304 | 2.308 | 4 | 2 | 0.01 | 3 |
| ZnTe | 2.186 | 2.186 | 2.191 | 4 | 3 | 0.00 | 2 |

Error above 100 meV: current CP2K master 3 of 33, with pull request 0 of 33. Largest change on the k mesh 0.04 meV. Crystals with a change of more than 100 meV on the band path: 3 of 33. Without result: none.

### HSE06 with ADMM (auxiliary basis admm-tz2p), whole band path, reference: without ADMM

| crystal | error, current CP2K master (meV) | error, with pull request (meV) |
|---|---:|---:|
| AlAs | 60 | 2 |
| AlP | 5 | 5 |
| AlSb | 2589 | 8 |
| BAs | 21 | 2 |
| BN | 63 | 2 |
| BP | 26 | 4 |
| BaS | 64 | 64 |
| BaSe | 65 | 65 |
| BaTe | 84 | 49 |
| C | 75 | 1 |
| CdS | 20 | 19 |
| CdSe | 25 | 23 |
| CdTe | 3299 | 19 |
| GaAs | 14 | 11 |
| GaN-zb | 23 | 12 |
| GaP | 9 | 10 |
| GaSb | 3543 | 12 |
| Ge | 13 | 3 |
| InAs | 5 | 3 |
| InP | 4 | 3 |
| InSb | 186 | 5 |
| LiCl | 7 | 7 |
| LiF | 114828 | 16 |
| MgO | 77 | 79 |
| MgS | 117 | 117 |
| MgSe | 97 | 96 |
| MgTe | 6267 | 97 |
| NaCl | 84 | 84 |
| Si | 15 | 3 |
| SiC | 19 | 4 |
| ZnS | 59 | 60 |
| ZnSe | 51 | 49 |
| ZnTe | 26883 | 25 |

Error above 100 meV: current CP2K master 8 of 33, with pull request 1 of 33. Without result: none.
