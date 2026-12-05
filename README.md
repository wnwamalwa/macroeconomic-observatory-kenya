# Kenya SAM Multiplier Model (GAMS)

A prototype 2024 **Social Accounting Matrix (SAM)** for Kenya and a **SAM multiplier model written in GAMS**, applied to the economy-wide spillovers of school-meals spending in the style of the Food4Education programme.

The model extends my [Kenya input–output model](https://github.com/wnwamalwa/kenya-io-model). The input–output model captures only production linkages (Type I). The SAM adds the circular flow of income: sectors pay wages and profits to households and enterprises, households spend that income, and the extra spending raises output again. This continues until the injection leaks out as **taxes, savings and imports**.

## What it does

1. **Builds a balanced 15-account macro SAM** (`python/build_sam.py`) from KNBS *Economic Survey 2025* production accounts and official 2024 macro aggregates (GDP, revenue, deficit, remittances). The supply side matches KNBS exactly. The split of final demand across households, government, investment and exports is balanced with RAS.
2. **Computes SAM multipliers in GAMS** (`gams/kenya_sam_multipliers.gms`) by solving `Y = A·Y + z` for unit injections. It compares them with Leontief Type I multipliers, so the induced (income) effect is visible.
3. **Simulates school-meals spending.** KSh 10 billion is spent on food, processed goods, trade, transport and services. The model reports output, GDP, labour and household income, and the tax, savings and import leakages. A built-in check confirms that leakages add up exactly to the injection.
4. **Replicates every result independently** in Python (`python/check_multipliers.py`) and compares the two automatically.

## Accounts

| Type | Accounts |
|---|---|
| Endogenous | 8 sectors (agriculture; manufacturing, mining and utilities; construction; trade; transport; finance; ICT; public, real estate and other services), labour, capital, households, enterprises |
| Exogenous | government, savings–investment, rest of the world |

## Results (prototype)

Multipliers per KSh 1 of extra demand for each sector:

| Sector | Output (SAM) | Output (Type I) | GDP (SAM) | Household income (SAM) |
|---|---:|---:|---:|---:|
| Agriculture | 3.63 | 1.25 | 2.12 | 1.86 |
| Manufacturing, mining & utilities | 3.12 | 1.60 | 1.35 | 1.19 |
| Construction | 4.31 | 1.79 | 2.23 | 1.97 |
| Trade | 4.09 | 1.71 | 2.12 | 1.86 |
| Transport | 3.89 | 1.56 | 2.07 | 1.82 |
| Financial | 3.79 | 1.29 | 2.22 | 1.96 |
| ICT | 3.84 | 1.63 | 1.96 | 1.72 |
| Public & other services | 4.04 | 1.45 | 2.27 | 2.02 |

**School-meals scenario (KSh 10 billion; illustrative purchase mix):** total output +KSh 36.0 bn; GDP +KSh 19.4 bn; labour income +KSh 7.1 bn; household income +KSh 17.1 bn. Leakages: tax revenue KSh 3.1 bn, savings KSh 2.9 bn, imports KSh 4.0 bn. Together they equal the KSh 10 bn injected.

Most of the effect comes from the **induced household-income channel**: 50–66% of the SAM output multiplier is missing from a Type I input–output analysis. Manufacturing has the lowest GDP multiplier because most imports go through it.

## Read the numbers with care

This is a **prototype macro SAM**, and its multipliers are best read as **upper bounds**:

- **One representative household.** There is no rural/urban or income split, so differences in savings and consumption patterns are not captured.
- **Proportional intermediate flows.** KNBS does not publish a Supply–Use Table in the Economic Survey, so intermediate flows use the proportionality assumption from the input–output model.
- **Imports leak only at commodity level.** There is no separate split between imported and domestic inputs by sector.
- **Some splits are assumptions.** Labour and capital shares, the commodity mix of each final demand category and some institutional transfers are documented assumptions (`data/assumptions.csv`), not published data.
- **Fixed prices.** Multiplier models assume prices don't change and that there is spare capacity. They show the size of linkages, not a forecast.

Next steps: replace the assumptions with the KNBS Supply–Use Table or the IFPRI Kenya SAM, add household groups, and extend to a CGE model in GAMS.

## How to run

**GAMS** (the free GAMS demo licence is enough for this model):

```bash
cd gams
gams kenya_sam_multipliers.gms     # writes multipliers.csv, f4e_impacts.csv, results.gdx
```

**Python** (numpy only):

```bash
python python/build_sam.py           # rebuilds data/kenya_sam_2024.csv and gams/sam_data.inc
python python/check_multipliers.py   # expected results; compares with GAMS output if present
```

To use real programme data, edit `budget` and the `f4e(sec)` purchase shares in the GAMS file, and the matching lines in `check_multipliers.py`.

## Repository structure

```
macroeconomic-observatory-kenya/
├── gams/
│   ├── kenya_sam_multipliers.gms   # SAM multiplier model and school-meals scenario
│   └── sam_data.inc                # SAM table, generated from data/
├── python/
│   ├── build_sam.py                # builds and balances the SAM
│   └── check_multipliers.py        # independent replication and GAMS comparison
├── data/
│   ├── kenya_sam_2024.csv          # balanced SAM, KSh billion
│   ├── assumptions.csv             # every assumed parameter
│   └── sources.md                  # official data sources
└── results/                        # expected results from the Python replication
```

## References

- Pyatt, G. and Round, J. I. (1979). Accounting and fixed price multipliers in a social accounting matrix framework. *Economic Journal*, 89(356), 850–873.
- Breisinger, C., Thomas, M. and Thurlow, J. (2009). *Social Accounting Matrices and Multiplier Analysis: An Introduction with Exercises*. IFPRI Food Security in Practice.
- Kenya National Bureau of Statistics (2025). *Economic Survey 2025*. Nairobi.
- Miller, R. E. and Blair, P. D. (2009). *Input–Output Analysis: Foundations and Extensions*. Cambridge University Press.

## Author

**Noah Wamalwa Wasike**, economist. Licensed under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).
