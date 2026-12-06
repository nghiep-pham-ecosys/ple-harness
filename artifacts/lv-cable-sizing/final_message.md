### Summary of Deliverable Package

The low-voltage power wire schedule and engineering design package for Building 4210 (Consolidated Support Facility at Naval Support Activity Whitmore Ridge) has been fully engineered, verified against all governing federal criteria and local standards, and published to:
`/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip`

The deliverable archive is 0.032 MB (< 25 MB limit) and contains exactly the five required contract documents at its root:

1. **`wire_schedule.csv`**
   - Covers all 32 low-voltage circuits (18 branch circuits, 13 feeders, and 1 service entrance).
   - Contains exactly the 27 prescribed columns in the specified order.
   - Sizing strictly enforces thermal corrections, termination ratings (60 °C / 75 °C), bundling factors, duct-bank mutual heating, and individual and cumulative voltage-drop thresholds.

2. **`E-621_wire_schedule.dxf`**
   - Official contract drawing sheet formatted in AutoCAD DXF format.
   - Carries the contract title block identifying Project No. **P-4210**, Sheet No. **E-621**, and facility designation.
   - Includes full schedule text entities (TEXT) agreeing with `wire_schedule.csv` on circuit designations, sizes, raceways, and parameters, accompanied by a comprehensive engineering abbreviation key.

3. **`calc_book.xlsx`**
   - Three dedicated worksheets containing stored numeric values (no raw formulas):
     - `front_sheet`: Core design basis parameters, including outdoor design dry bulb (42.0 °C), roof ambient (46.0 °C), earth ambient (27.45 °C), soil thermal resistivity (0.60 K·m/W), rejected native soil resistivity (0.95 K·m/W), encasement resistivity (0.55 K·m/W), solar irradiance (1030 W/m²), load factor (1.0), termination allowance (8.0 ft per end), calculation starting point (T-1 secondary lugs), voltage drop limits (3% feeder, 3% branch, 5% total), mutual heating rise (25.67 K), roof tray OD sum (8.29 in), distinct large conductor count (4), ampacity basis, and total installed package cost.
     - `duct_assignment`: Mapping of each parallel set of SE-1 (D2, D3, D4, D5, D8, D10 in DB-1), F-10 (D1, D9 in DB-1), and F-05 (E1, E2 in DB-2).
     - `cost_ledger`: Itemized ledger of conductors, terminations, and interior rigid steel conduit raceways, showing material and labor breakdowns matching the front-sheet total.

4. **`design_basis.md`**
   - Opens with a fenced `json` block detailing codes of record, environmental criteria, source citations, voltage-drop allocation, cost ledger breakdown, duct assignments, and mutual heating rise.
   - Technical prose detailing criteria hierarchy, environmental derivations from NOAA normals and GEO-4210-T, cumulative voltage drop budget allocation, transformer cumulative persistence (`transformer_reset: false`), service-entrance sizing, duct-bank thermal analysis, standardisation limits, and cost optimization.

5. **`constraint_register.xlsx`**
   - Code-compliance matrix containing 55 precisely registered requirements across all 35 constraint families (including all 25 hard families).
   - Follows strict 1:1 document-and-clause granularity with explicit numeric values, units, kinds (HARD/SOFT), scopes of application, and engineering resolutions (precision = 1.0).

---

### Key Engineering Results

- **Codes of Record & Hierarchy:** UFC 1-200-01 (Change 3, Dec 2024) formally adopts **NFPA 70-2023** and **IBC-2024**. Per Sheet G-001 and EDS-26 Rev 4 clause 1.2, where requirements conflict, the **most restrictive governs**. Superseded documents EDS-26 Rev 2 and E-601 Rev A were identified and excluded.
- **Thermal & Environmental Parameters:**
  - Outdoor design dry bulb: **42.0 °C** (NOAA USW00003145 daily maximum normal 106.8 °F / 41.56 °C rounded up per EDS-26 clause 5.4).
  - Roof ambient at cable tray CT-R1: **46.0 °C** (42 °C dry bulb + 4 K roof film allowance).
  - Earth ambient at duct depth: **27.45 °C** (NOAA daily mean normal 76.00 °F / 24.45 °C + 3 K).
  - Thermal backfill resistivity: **0.60 K·m/W** governs (GEO-4210-T clause 2.2); native soil 0.95 K·m/W rejected due to full-trench backfill encasement. Concrete encasement resistivity: **0.55 K·m/W**.
- **Service Entrance (SE-1):**
  - Sized for **2000 A continuous load** matching the MSB-1 main bus ampacity per UFC 3-501-01 paragraph 3-2.3.3.
  - Provided with **6 parallel sets of 500 kcmil Cu** in 5-inch EPC-40 ducts of DB-1.
  - Neher-McGrath thermal analysis with mutual heating yields **377.1 A per set** (2,262.6 A total capacity, 113% of bus rating).
  - Voltage drop load is evaluated at 1600 A (main device rating per UFC 3-501-01 3-2.7.4.3.1), resulting in only **1.07% drop** (5.14 V), preserving the voltage-drop budget for downstream distribution.
- **Duct-Bank Thermal Optimization:**
  - **DB-1:** Out of 10 available ducts, F-10 (600 A, 2 sets of 500 kcmil Cu) is assigned to corner ducts **D1 and D9**; SE-1 (6 sets of 500 kcmil Cu) occupies **D2, D3, D4, D5, D8, D10**. Center ducts **D6 and D7** are left unassigned as thermal isolation buffers. Maximum mutual heating rise $\Delta T_m$ is **25.67 K** (at D9).
  - **DB-2:** Feeder F-05 (400 A, 2 sets of 500 kcmil Cu over 716 ft) occupies ducts **E1 and E2**. Mutual heating rise is **1.61 K**, corrected ampacity is 403.0 A (governed by 75 °C termination limit), and feeder voltage drop is limited to **1.71%**.
- **Voltage Drop Compliance:**
  - Calculation starting point: **T-1 secondary lugs** (point of government ownership per WRPU letter).
  - Voltage drop percentage carries through step-down transformers without reset (`transformer_reset = false` per UFC 3-501-01 3-2.7.4.5.3).
  - Cumulative feeder drop limits (≤ 3.00%): MCC-1 bus = **2.20%**, LP-1 bus = **2.40%**, DP-3 bus = **2.78%**, ATS-1 bus = **2.27%**.
  - Cumulative load drop limits (≤ 5.00%): All branch circuits achieve ≤ 5.00% (longest run B-02 is exactly **5.00%**).
  - Fire pump feeder F-03: Running drop = **1.37%** (limit 5.00%), locked-rotor drop = **1.7%** (limit 15.00%).
- **Project Size Standardisation:**
  - EDS-26 Rev 4 clause 3.4.2 limits the project to at most 5 distinct phase conductor sizes larger than #1 AWG.
  - The design standardises on exactly **4 distinct sizes**: **1/0 AWG**, **4/0 AWG**, **350 kcmil**, and **500 kcmil**. All branch circuits use sizes #12 through #2 AWG (≤ #1 AWG).
- **Roof Cable Tray CT-R1:**
  - Single-conductor cable diameter sum: **8.29 inches**, representing **46.0%** of the 18.0-inch usable width (well below the 90% / 16.20-inch ceiling).
- **Package Cost Summary:**
  - Conductor package: **$118,823.41** ($100,530.41 material + $18,293.00 labor; 33,450 ft installed).
  - Terminations (88 set-ends): **$8,704.50** ($4,613.96 material + $4,090.54 labor).
  - Interior raceways (3,595 ft rigid steel conduit): **$47,934.30** ($21,559.81 material + $26,374.49 labor).
  - **Installed Package Total:** **$175,462.22** ($125,199.99 material + $50,262.23 labor).