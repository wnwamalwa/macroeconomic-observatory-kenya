# Data sources (all figures for 2024, KSh billion unless stated)

| Item | Value used | Source |
|---|---|---|
| Output and intermediate consumption, 8 sectors | Table in `python/build_sam.py` | KNBS, *Economic Survey 2025*, Table 2.6 (2024 provisional, current prices), aggregated as in [kenya-io-model](https://github.com/wnwamalwa/kenya-io-model) |
| GDP at market prices | 16,200 | KNBS, *Economic Survey 2025* (GDP of KSh 16.2 trillion in 2024) |
| Net taxes on products | 1,021 | Derived: GDP at market prices minus gross value added at basic prices (Table 2.6) |
| Private consumption | 76.9% of GDP | Summary of KNBS *Economic Survey 2025* (other summaries put it at 72–74%; see note) |
| Government consumption | 13.5% of GDP | Midpoint of the 13–14% range reported for recent years |
| Exports, imports of goods and services | 12% and 19% of GDP | Assumption consistent with Kenya's 2024 trade balance and a current-account deficit of about 4% of GDP |
| Investment (GFCF + inventories) | 16.6% of GDP | Residual from the expenditure identity |
| Diaspora remittances | 640.7 | Central Bank of Kenya: USD 4.945 billion in 2024 |
| Taxes on income, profits and capital gains | 1,105.4 | National Treasury, *Estimates of Revenue, Grants and Loans FY2025/26* (actual receipts FY2023/24) |
| Corporation tax | 280 | KRA, FY2023/24 corporation income tax of KSh 278.2 billion (rounded) |
| Government current deficit | about 363 (derived) | Consistent with an overall FY2023/24 fiscal deficit of KSh 835.1 billion (National Treasury, 2024 Budget Review and Outlook Paper) once capital spending is included |

**Note on fiscal years.** Revenue figures are for FY2023/24 (July–June) and are used as approximations for calendar 2024.

**Note on private consumption.** Published summaries differ (72–77% of GDP). Using a lower share would raise investment or net exports and lower the multipliers slightly. Test this with `python/build_sam.py`.

Assumed parameters (commodity mixes, labour shares, institutional transfers) are listed in `data/assumptions.csv`.
