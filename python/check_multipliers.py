"""
Independent replication of gams/kenya_sam_multipliers.gms with numpy matrix
algebra. Produces the expected results and, if the GAMS outputs exist,
compares them line by line.

    python python/check_multipliers.py
"""
import csv
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]

with open(ROOT / "data" / "kenya_sam_2024.csv") as f:
    rows = list(csv.reader(f))
ACC = rows[0][1:]
S = np.array([[float(x) for x in r[1:]] for r in rows[1:]])
ix = {a: i for i, a in enumerate(ACC)}

SEC = ["agr", "man", "con", "trd", "trn", "fin", "ict", "pub"]
EN = SEC + ["lab", "cap", "hh", "ent"]
FAC = ["lab", "cap"]
e = [ix[a] for a in EN]
s = [ix[a] for a in SEC]

assert np.allclose(S.sum(0), S.sum(1), atol=1e-3), "SAM not balanced"
A = S / S.sum(axis=0)                                  # column shares

M = np.linalg.inv(np.eye(len(e)) - A[np.ix_(e, e)])    # SAM multipliers
L = np.linalg.inv(np.eye(len(s)) - A[np.ix_(s, s)])    # Leontief Type I
pos = {a: k for k, a in enumerate(EN)}

mult = {}
for j, a in enumerate(SEC):
    out_sam = M[[pos[x] for x in SEC], pos[a]].sum()
    out_io = L[:, j].sum()
    mult[a] = {
        "output_SAM": out_sam,
        "output_IO": out_io,
        "gdp_SAM": M[[pos[x] for x in FAC], pos[a]].sum(),
        "hhinc_SAM": M[pos["hh"], pos[a]],
        "induced_pct": 100 * (out_sam - out_io) / out_sam,
    }

# Food4Education scenario (same as GAMS)
budget = 10.0
f4e = {"agr": 0.50, "man": 0.25, "trd": 0.08, "trn": 0.07, "pub": 0.10}
z = np.array([budget * f4e.get(a, 0.0) for a in EN])
Y = M @ z
lead = {k: sum(A[ix[k], ix[a]] * Y[pos[a]] for a in EN) for k in ["gov", "si", "row"]}
impact = {a: Y[pos[a]] for a in SEC}
impact.update({
    "total_output": sum(Y[pos[a]] for a in SEC),
    "gdp": Y[pos["lab"]] + Y[pos["cap"]],
    "labour_income": Y[pos["lab"]],
    "household_income": Y[pos["hh"]],
    "tax_revenue": lead["gov"],
    "savings": lead["si"],
    "imports": lead["row"],
})
assert abs(sum(lead.values()) - budget) < 1e-6, "leakages must add up to the injection"

out = ROOT / "results"
out.mkdir(exist_ok=True)
with open(out / "multipliers_expected.csv", "w", newline="") as f:
    w = csv.writer(f)
    keys = ["output_SAM", "output_IO", "gdp_SAM", "hhinc_SAM", "induced_pct"]
    w.writerow(["sector"] + keys)
    for a in SEC:
        w.writerow([a] + [f"{mult[a][k]:.4f}" for k in keys])
with open(out / "f4e_impacts_expected.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["item", "ksh_bn"])
    for k, v in impact.items():
        w.writerow([k, f"{v:.4f}"])

print("Multipliers per KSh 1 of extra demand")
print(f"{'sector':6}{'out SAM':>9}{'out IO':>9}{'GDP':>8}{'HH inc':>8}{'induced%':>10}")
for a in SEC:
    m = mult[a]
    print(f"{a:6}{m['output_SAM']:9.3f}{m['output_IO']:9.3f}{m['gdp_SAM']:8.3f}"
          f"{m['hhinc_SAM']:8.3f}{m['induced_pct']:10.1f}")
print(f"\nFood4Education-style spending of KSh {budget:.0f} bn:")
for k in ["total_output", "gdp", "labour_income", "household_income", "tax_revenue", "savings", "imports"]:
    print(f"  {k:18} {impact[k]:8.2f}")

# compare with GAMS outputs when available
for gname, exp in [("multipliers.csv", mult), ("f4e_impacts.csv", impact)]:
    gp = ROOT / "gams" / gname
    if not gp.exists():
        continue
    with open(gp) as f:
        g = list(csv.reader(f))
    worst = 0.0
    if gname == "multipliers.csv":
        hdr = g[0]
        for r in g[1:]:
            for k, v in zip(hdr[1:], r[1:]):
                worst = max(worst, abs(float(v) - exp[r[0].strip()][k.strip()]))
    else:
        for r in g[1:]:
            worst = max(worst, abs(float(r[1]) - exp[r[0].strip()]))
    print(f"GAMS {gname}: max difference from Python = {worst:.2e}")
