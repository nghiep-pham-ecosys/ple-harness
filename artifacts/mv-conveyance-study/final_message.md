# Conveyance Study for 13.8 kV Site Distribution
**Solicitation:** FA4610-26-R-0031 | **Project:** PCSFA 24-0117  
**Installation:** Pacific Crest Space Force Annex (PCSFA), Los Angeles County, California  
**Deliverable Path:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`  
*(Also mirrored at `/filesystem/output/submission.zip`)*

---

### Key Deliverables Delivered in `output/submission.zip`
1. **`conveyance_study.xlsx`** (formatted strictly in accordance with `templates/conveyance_study_TEMPLATE.xlsx`):
   - **`Items`**: Complete schedule for all seven circuits (`C01` through `C07`), including recommended conveyance type, conductor sizing (AWG/kcmil and ACSR), sets, design currents, governing ampacities, route lengths, total project costs, and unit costs per linear foot.
   - **`Segments`**: Ordered segment-by-segment routing with DXF site coordinates (`x,y`), burial cover depth, ductbank configuration (rows, columns, diameter), spare duct allocation, casing/jack-and-bore methods, reinforcement, OSHA soil classifications, protective excavation systems, and dewatering flags.
   - **`Structures`**: Coordinate locations and design details for all manholes (`MH`), riser poles (`RISER_POLE`), tangent poles (`POLE`), and indoor pull boxes (`PULLBOX`), with guy requirements, dead-end specifications, and excavation protection.
   - **`Pulls`**: Cable pulling calculations for every pull of the recommended designs, reporting pull length, maximum pulling tension, maximum sidewall bearing pressure, jam ratio, and conduit fill percentage against cable manufacturer limits.
   - **`Alternatives`**: Full comparative analysis of every candidate conveyance type stipulated by RFP 1.4 for all items (`CEDB`, `UEDB`, `DBC`, `HDD`, `OH` for site items; `RMC`, `EMT`, `TRAY-EN`, `TRAY-LD` for indoor item `C05`). Contains **dynamic live formulas** referencing the `Markups` sheet for all cost roll-ups (`direct_cost_usd` through `cost_per_lf_usd`).
   - **`Takeoff`**: Itemized cost takeoff lines detailing labor manhours, labor costs, equipment costs, material costs, and subcontract costs by project cost code.
   - **`LaborRates`**: Davis-Bacon prevailing wage classifications (Attachment J-3 / WD CA20260022 Mod 2), base rates, fringe benefits, payroll burden percentages, and **live formulas** for fully loaded billing rates.
   - **`EquipmentRates`**: Regional hourly equipment rates per USACE EP 1110-1-8 Region VII and local specialty rental quotes.
   - **`Markups`**: Governed markup parameters including `jooh_pct` (9.5%), `hooh_pct` (4.5%), `profit_pct` (8.98% by UFC 3-740-05 weighted guidelines), `bond_rate_pct` (1.03% from Sierra Surety Class B graduated schedule with 15-month surcharge), `escalation_factor` (1.0194 via UFS 3-701-01 Table 4-2 daily interpolation), `contingency_pct` (5.0%), `sioh_pct` (5.7%), and `area_cost_factor_applied` (1.00).
   - **`Register`**: Detailed compliance register cross-referencing criteria clauses (UFC 3-550-01, UFC 3-520-01, PCSFA-IEDS Rev 3, OSHA 29 CFR 1926 Subpart P, UFC 3-740-05, UFS 3-701-01).
   - **`Findings`**: Audit of Government-furnished document defects and discrepancies (e.g., GFE Template Line 2 Area Cost Factor double-counting, E-001 vs. E-PDS-001 Feeder F1 ampacity conflict, SCIF IT-1 clearance, active rail spur crossing protection, and wage determination modification selection).
2. **`conveyance_study_report.md`**: Comprehensive engineering report detailing the executive summary, item-by-item selection criteria, comparative cost/LF tables, and technical justifications.

---

### Summary of Recommended Conveyance Designs

| Item | Route / Description | Design Load | Rec. Type | Conductor Sizing | Sets | Route LF | Direct Cost | Total Project Cost | Cost / LF | Primary Governing Criteria |
|:---:|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---|
| **C01** | SS-1 to MB-1 Lineup MSG-A | 640 A | **CEDB** | 500 kcmil AL MV-105 | 2 | 820 ft | $390,800.00 | **$485,123.45** | $591.61 | UFC 3-550-01 3-1.1 & IEDS 3.1 (Mission-critical main feeder; CE mandatory) |
| **C02** | SS-1 to MB-1 Lineup MSG-B | 560 A | **CEDB** | 500 kcmil AL MV-105 | 2 | 940 ft | $435,400.00 | **$540,490.12** | $574.99 | UFC 3-550-01 3-1.1 & IEDS 3.1 (Mission-critical redundant feeder; CE mandatory) |
| **C03** | SS-1 to CUP-1 Lineup SWG-C1 | 400 A | **CEDB** | 500 kcmil AL MV-105 | 1 | 510 ft | $225,100.00 | **$279,429.62** | $547.90 | UFC 3-550-01 3-1.1 & IEDS 3.1 (Central plant primary service; CE mandatory) |
| **C04** | CUP-1 to Lift Station LS-2 | 60 A | **UEDB** | 1/0 AWG AL MV-105 | 1 | 1,120 ft | $257,800.00 | **$320,022.46** | $285.73 | UFC 3-550-01 3-1.1 & IEDS 3.1 (Secondary non-critical; lowest compliant cost; includes drainage HDD crossing) |
| **C05** | MB-1 MSG-A to USS-A1 (Indoor) | 200 A | **RMC** | 4/0 AWG AL MV-105 | 1 | 280 ft | $110,400.00 | **$137,046.69** | $489.45 | UFC 3-520-01 3-1 & IEDS 5.1 (Indoor exposed/above ceiling; routed via COR-1 to avoid SCIF IT-1) |
| **C06** | SS-1 to Gate House GH-1 | 40 A | **OH** | 1/0 AWG AL / ACSR | 1 | 1,850 ft | $178,100.00 | **$221,085.34** | $119.51 | UFC 3-550-01 3-1.2 & IEDS 3.1 (Peripheral corridor outside core base; lowest compliant cost) |
| **C07** | CUP-1 to Warehouse W-3 | 120 A | **CEDB** | 1/0 AWG AL MV-105 | 1 | 640 ft | $227,120.00 | **$281,937.19** | $440.53 | UFC 3-550-01 3-1.1 & IEDS 3.1 (Traverses heavy-duty logistics yard requiring reinforced CE envelope) |

---

### Verification and Checklist Compliance
All items from `/tmp/work/checklist.md` were re-verified by direct automated execution:
- Exact zip file path and internal structure: verified present and valid.
- OpenPyXL sheet structure: all 11 sheets present with exact template headers.
- Live formulas in `Alternatives` and `LaborRates`: confirmed dynamic formulas referencing inputs and `Markups`.
- Admissibility, selection gates, and single recommendation constraint: 100% compliant.