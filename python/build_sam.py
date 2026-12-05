"""
Build a prototype 2024 macro Social Accounting Matrix (SAM) for Kenya.

Units: KSh billion, current prices, calendar year 2024.

Production side: KNBS Economic Survey 2025, Table 2.6 (output and intermediate
consumption by industry), aggregated to 8 sectors exactly as in the author's
Kenya input-output model (github.com/wnwamalwa/kenya-io-model).

Macro side: calibrated to official 2024 aggregates (GDP, revenue, deficit,
remittances) listed in data/sources.md. Where KNBS does not publish a split
(for example labour vs capital shares, or the commodity mix of each final
demand category), the value is an explicit, documented ASSUMPTION in
data/assumptions.csv. The SAM is then balanced with the RAS method so that
every account's receipts equal its expenditures.

This is a prototype for multiplier analysis. Replace the assumptions with a
KNBS Supply-Use Table or the IFPRI Kenya SAM when available.
"""
import csv
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

# ---------------------------------------------------------------- production
SEC = ["agr", "man", "con", "trd", "trn", "fin", "ict", "pub"]
SEC_NAMES = {
    "agr": "Agriculture, forestry & fishing",
    "man": "Manufacturing, mining & utilities",
    "con": "Construction",
    "trd": "Wholesale & retail trade",
    "trn": "Transport & storage",
    "fin": "Financial & insurance",
    "ict": "Information & communication",
    "pub": "Public, real estate & other services",
}
# KNBS Economic Survey 2025, Table 2.6, 2024 provisional, KSh million -> billion
X = np.array([4476418, 4435186, 2171266, 2412339, 3484863, 1614214, 701267, 5758435]) / 1e3
IC = np.array([830316, 2831010, 1144143, 1192628, 1423903, 329373, 336724, 1784770]) / 1e3
VA = X - IC                                   # value added at basic prices

# ---------------------------------------------------------------- macro (sources.md)
GDP = 16200.0                                 # KNBS: GDP 2024 = KSh 16.2 trillion
TPROD = GDP - VA.sum()                        # net taxes on products (GDP mp - GVA bp)
C_SH, G_SH, E_SH, M_SH = 0.769, 0.135, 0.12, 0.19   # shares of GDP (see sources.md)
C, G, E, M = C_SH * GDP, G_SH * GDP, E_SH * GDP, M_SH * GDP
I = GDP - C - G - E + M                       # investment (GFCF + inventories) as residual

REMIT = 640.7      # CBK: diaspora remittances 2024 (USD 4.945 bn)
TAX_CORP = 280.0   # KRA corporation tax FY2023/24 (KSh 278.2 bn), rounded
TAX_INC = 1105.4   # National Treasury: taxes on income, profits & capital gains FY2023/24
TAX_HH = TAX_INC - TAX_CORP

# ---------------------------------------------------------------- assumptions
A = {
    # commodity composition of final demand and imports (shares sum to 1)
    "c_mix":  [0.30, 0.25, 0.00, 0.12, 0.08, 0.05, 0.04, 0.16],
    "g_mix":  [0.00, 0.05, 0.02, 0.00, 0.03, 0.02, 0.03, 0.85],
    "i_mix":  [0.02, 0.25, 0.65, 0.03, 0.00, 0.00, 0.03, 0.02],
    "e_mix":  [0.30, 0.25, 0.00, 0.03, 0.25, 0.02, 0.05, 0.10],
    "m_mix":  [0.06, 0.80, 0.00, 0.00, 0.08, 0.02, 0.02, 0.02],
    # labour share of value added by sector (remainder = capital / mixed income)
    "lab_sh": [0.30, 0.35, 0.40, 0.30, 0.30, 0.40, 0.35, 0.55],
}
CAP_TO_HH = 0.50        # share of capital income received directly by households (mixed income)
GOV_TRF_HH = 200.0      # social protection and pension transfers
GOV_INT_DOM = 300.0     # domestic interest paid to enterprises (banks, pension funds)
GOV_INT_ROW = 150.0     # external interest
ENT_NONTAX = 300.0      # non-tax revenue to government (A-I-A, fees, dividends)
ENT_ROW = 100.0         # profits and interest paid abroad by enterprises
ROW_GOV = 50.0          # grants
ENT_SAVE = 1200.0       # retained earnings (enterprise savings)

with open(DATA / "assumptions.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["parameter", "value", "note"])
    for k, v in A.items():
        w.writerow([k, " ".join(f"{x:.2f}" for x in v), "by sector: " + " ".join(SEC)])
    for k, v, n in [
        ("CAP_TO_HH", CAP_TO_HH, "share of capital income paid to households (mixed income)"),
        ("GOV_TRF_HH", GOV_TRF_HH, "KSh bn, government transfers to households"),
        ("GOV_INT_DOM", GOV_INT_DOM, "KSh bn, domestic interest paid to enterprises"),
        ("GOV_INT_ROW", GOV_INT_ROW, "KSh bn, external interest"),
        ("ENT_NONTAX", ENT_NONTAX, "KSh bn, non-tax revenue"),
        ("ENT_ROW", ENT_ROW, "KSh bn, enterprise factor payments abroad"),
        ("ROW_GOV", ROW_GOV, "KSh bn, grants"),
        ("ENT_SAVE", ENT_SAVE, "KSh bn, enterprise retained earnings"),
    ]:
        w.writerow([k, v, n])

# ---------------------------------------------------------------- unbalanced SAM
ACC = SEC + ["lab", "cap", "hh", "ent", "gov", "si", "row"]
ix = {a: i for i, a in enumerate(ACC)}
n = len(ACC)
S = np.zeros((n, n))           # S[row receipt, column expenditure]
ns = len(SEC)

# intermediate flows: proportionality assumption, as in the IO model
out_sh = X / X.sum()
S[:ns, :ns] = np.outer(out_sh, IC)

# value added
lab = VA * np.array(A["lab_sh"])
S[ix["lab"], :ns] = lab
S[ix["cap"], :ns] = VA - lab

# imports and product taxes, paid by commodity accounts
S[ix["row"], :ns] = M * np.array(A["m_mix"])
c_dem = C * np.array(A["c_mix"])
S[ix["gov"], :ns] = TPROD * c_dem / c_dem.sum()   # taxes follow household consumption

# final demand: commodity totals come from the supply side (exact), and the
# split across C, G, I, E is balanced to the macro totals with RAS, starting
# from the assumed commodity mixes.
supply = X + S[ix["row"], :ns] + S[ix["gov"], :ns]
fd_tot = supply - S[:ns, :ns].sum(axis=1)
assert (fd_tot > 0).all(), fd_tot
prior = np.column_stack([C * np.array(A["c_mix"]), G * np.array(A["g_mix"]),
                         I * np.array(A["i_mix"]), E * np.array(A["e_mix"])])
macro = np.array([C, G, I, E])
assert abs(fd_tot.sum() - macro.sum()) < 1e-6, (fd_tot.sum(), macro.sum())


def ras2(m, rt, ct, iters=10000, tol=1e-10):
    m = m.copy()
    for _ in range(iters):
        m *= (rt / m.sum(axis=1))[:, None]
        m *= (ct / m.sum(axis=0))[None, :]
        if np.max(np.abs(m.sum(axis=1) - rt)) < tol:
            break
    return m


FD = ras2(prior + 1e-9 * (prior == 0) * 0, fd_tot, macro)
S[:ns, ix["hh"]] = FD[:, 0]
S[:ns, ix["gov"]] = FD[:, 1]
S[:ns, ix["si"]] = FD[:, 2]
S[:ns, ix["row"]] = FD[:, 3]
FD_PRIOR = prior

# factor income distribution
S[ix["hh"], ix["lab"]] = lab.sum()
S[ix["hh"], ix["cap"]] = CAP_TO_HH * (VA - lab).sum()
S[ix["ent"], ix["cap"]] = (1 - CAP_TO_HH) * (VA - lab).sum()

# government
S[ix["gov"], ix["hh"]] = TAX_HH
S[ix["gov"], ix["ent"]] = TAX_CORP + ENT_NONTAX
S[ix["gov"], ix["row"]] = ROW_GOV
S[ix["hh"], ix["gov"]] = GOV_TRF_HH
S[ix["ent"], ix["gov"]] = GOV_INT_DOM
S[ix["row"], ix["gov"]] = GOV_INT_ROW
gov_in = S[ix["gov"], :].sum()
gov_out = S[:, ix["gov"]].sum()
S[ix["gov"], ix["si"]] = gov_out - gov_in          # government borrowing (current deficit)

# rest of world
S[ix["hh"], ix["row"]] = REMIT
S[ix["row"], ix["ent"]] = ENT_ROW
S[ix["si"], ix["row"]] = S[ix["row"], :].sum() - S[:, ix["row"]].sum()   # foreign savings

# enterprises and households
S[ix["si"], ix["ent"]] = ENT_SAVE
S[ix["hh"], ix["ent"]] = S[ix["ent"], :].sum() - S[:, ix["ent"]].sum()   # distributed income
S[ix["si"], ix["hh"]] = S[ix["hh"], :].sum() - S[:, ix["hh"]].sum()       # household savings

# ---------------------------------------------------------------- targets and RAS
# Commodity totals are fixed at supply = output + imports + product taxes,
# which equals each commodity column. Institution totals use the larger of
# row/column sums before balancing, averaged.
col = S.sum(axis=0)
row = S.sum(axis=1)
target = (row + col) / 2
target[:ns] = col[:ns]                 # keep production-side supply exact


def ras(mat, t, iters=5000, tol=1e-9):
    m = mat.copy()
    for _ in range(iters):
        r = m.sum(axis=1)
        m *= np.where(r > 0, t / np.where(r > 0, r, 1), 1)[:, None]
        c = m.sum(axis=0)
        m *= np.where(c > 0, t / np.where(c > 0, c, 1), 1)[None, :]
        if np.max(np.abs(m.sum(axis=1) - t)) < tol:
            break
    return m


assert (S >= 0).all(), "negative cell before RAS"
B = ras(S, target)
gap = np.max(np.abs(B.sum(axis=0) - B.sum(axis=1)))
assert gap < 1e-6, gap

with open(DATA / "kenya_sam_2024.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row/col"] + ACC)
    for a, r in zip(ACC, B):
        w.writerow([a] + [f"{x:.3f}" for x in r])

# GAMS include file: a plain table
with open(ROOT / "gams" / "sam_data.inc", "w") as f:
    f.write("* Kenya prototype macro SAM 2024, KSh billion. Generated by python/build_sam.py\n")
    f.write("Table SAM(ac,acp)\n")
    width = 12
    f.write(" " * 6 + "".join(f"{a:>{width}}" for a in ACC) + "\n")
    for a, r in zip(ACC, B):
        f.write(f"{a:<6}" + "".join(f"{x:>{width}.3f}" for x in r) + "\n")
    f.write(";\n")

# report
max_adj = np.max(np.abs(FD - FD_PRIOR) / np.where(FD_PRIOR > 0, FD_PRIOR, 1))
print(f"GDP check (GVA bp + product taxes): {VA.sum() + TPROD:,.0f}")
print(f"C {C:,.0f}  G {G:,.0f}  I {I:,.0f}  E {E:,.0f}  M {M:,.0f}")
print(f"Gov current deficit financed by SI: {S[ix['gov'], ix['si']]:,.0f}")
print(f"Foreign savings (current account deficit): {S[ix['si'], ix['row']]:,.0f}")
print(f"Household savings: {S[ix['si'], ix['hh']]:,.0f}")
print("Final demand by commodity (C, G, I, E) after RAS vs prior:")
for k, a in enumerate(SEC):
    print(f"  {a}: " + "  ".join(f"{FD[k,j]:7.0f} ({FD_PRIOR[k,j]:7.0f})" for j in range(4)))
print(f"Balance gap after RAS: {gap:.2e}")
