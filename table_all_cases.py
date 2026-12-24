"""table_all_cases.py [runs folder]: table of all test cases, from the .bs.gz files.

Γ lies between the points of the shifted 6x6x6 mesh and on the 7x7x7 mesh, where the bands are those of the SCF.
Error of a case: largest |E_n(Γ, 6x6x6) - E_n(Γ, 7x7x7)| over the occupied bands and the lowest empty band. For ADMM, the
largest difference of these bands on the whole band path from the same calculation without ADMM (6x6x6, with the pull request).
Change: largest change of these bands by the pull request on the points of the 6x6x6 mesh and on the whole band path.
A case is wrong if its error exceeds THRESHOLD (fixed before the runs were evaluated)."""
import gzip, os, sys

THRESHOLD = 100.0  # meV
RUNS = sys.argv[1] if len(sys.argv) > 1 else "runs"
MASTER, PR = "current_CP2K_master", "with_pull_request"


def read_sets(path):
    """{set: [(k point, [(energy in eV, occupation), ...]), ...]}, set 1 the band path, set 2 the k mesh of the SCF"""
    sets, points = {}, None
    for line in gzip.open(path, "rt"):
        if line.startswith("# Set"):
            points = sets.setdefault(int(line.split()[2].rstrip(":")), [])
        elif line.startswith("#  Point"):
            points.append((tuple(float(x) for x in line.split()[5:8]), []))
        elif line.strip() and not line.startswith("#"):
            points[-1][1].append((float(line.split()[1]), float(line.split()[2])))
    return sets


def error(points, reference):
    """largest difference (meV) of the occupied bands and the lowest empty band over all k points"""
    worst = 0.0
    for (_, bands), (_, ref) in zip(points, reference, strict=True):
        n_occupied = sum(o > 1.0 for _, o in ref)
        worst = max([worst] + [1000 * abs(bands[i][0] - ref[i][0]) for i in range(n_occupied + 1)])
    return worst


def gap(point):
    n_occupied = sum(o > 1.0 for _, o in point[1])
    return point[1][n_occupied][0] - point[1][n_occupied - 1][0]


def load(crystal, name):
    path = f"{RUNS}/{crystal}/{name}.bs.gz"
    return read_sets(path) if os.path.exists(path) else None


crystals = sorted(os.listdir(RUNS))
MESHES = {"odd": (5, 7, 9, 11), "even": (6, 8, 10)}
print("\n### PBE0, gap at Γ (eV) for denser k meshes, with pull request\n\nΓ is a point of the odd N x N x N meshes and lies between the points of the even ones. Limit: straight line in 1/N² through the two densest meshes.\n")
print("| crystal | " + " | ".join(f"{n}x{n}x{n}" for m in MESHES.values() for n in m) + " | limit, odd | limit, even |\n|---" + "|---:" * 9 + "|")
for c in crystals:
    gaps = {n: gap(load(c, f"PBE0_{n}x{n}x{n}_{PR}")[1][0]) for m in MESHES.values() for n in m if load(c, f"PBE0_{n}x{n}x{n}_{PR}")}
    if 9 not in gaps:
        continue
    limits = []
    for m in MESHES.values():
        a, b = [n for n in m if n in gaps][-2:]
        limits.append((gaps[b] * b**2 - gaps[a] * a**2) / (b**2 - a**2))
    print(f"| {c} | " + " | ".join(f"{gaps[n]:.3f}" if n in gaps else "" for m in MESHES.values() for n in m) + f" | {limits[0]:.3f} | {limits[1]:.3f} |")
for functional in ("PBE0", "HSE06"):
    print(f"\n### {functional}, Γ point\n\n| crystal | gap, {MASTER.replace('_', ' ')}, 6x6x6 (eV) | gap, with pull request, 6x6x6 (eV) | gap, 7x7x7 (eV) | error, current CP2K master (meV) | error, with pull request (meV) | change on the k mesh (meV) | change on the band path (meV) |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    errors, not_run = [], []
    for c in crystals:
        old, new, ref = (load(c, f"{functional}_{x}") for x in (f"6x6x6_{MASTER}", f"6x6x6_{PR}", f"7x7x7_{PR}"))
        if None in (old, new, ref):
            not_run.append(c)
            continue
        e = [error(x[1][:1], ref[1][:1]) for x in (old, new)]
        e += [error(new[2], old[2]), error(new[1], old[1])]
        errors.append(e)
        print(f"| {c} | {gap(old[1][0]):.3f} | {gap(new[1][0]):.3f} | {gap(ref[1][0]):.3f} | {e[0]:.0f} | {e[1]:.0f} | {e[2]:.2f} | {e[3]:.0f} |")
    print(f"\nError above {THRESHOLD:.0f} meV: current CP2K master {sum(e[0] > THRESHOLD for e in errors)} of {len(crystals)}, with pull request {sum(e[1] > THRESHOLD for e in errors)} of {len(crystals)}. Largest change on the k mesh {max([e[2] for e in errors], default=0):.2f} meV. Crystals with a change of more than {THRESHOLD:.0f} meV on the band path: {sum(e[3] > THRESHOLD for e in errors)} of {len(crystals)}. Without result: {', '.join(not_run) or 'none'}.")
print("\n### HSE06 with ADMM (auxiliary basis admm-tz2p), whole band path, reference: without ADMM\n\n| crystal | error, current CP2K master (meV) | error, with pull request (meV) |\n|---|---:|---:|")
errors, not_run = [], []
for c in crystals:
    old, new, ref = (load(c, f"HSE06_{x}") for x in (f"ADMM_6x6x6_{MASTER}", f"ADMM_6x6x6_{PR}", f"6x6x6_{PR}"))
    if None in (old, new, ref):
        not_run.append(c)
        continue
    e = [error(x[1], ref[1]) for x in (old, new)]
    errors.append(e)
    print(f"| {c} | {e[0]:.0f} | {e[1]:.0f} |")
print(f"\nError above {THRESHOLD:.0f} meV: current CP2K master {sum(e[0] > THRESHOLD for e in errors)} of {len(crystals)}, with pull request {sum(e[1] > THRESHOLD for e in errors)} of {len(crystals)}. Without result: {', '.join(not_run) or 'none'}.")
