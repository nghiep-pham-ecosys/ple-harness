# Summary of Deliverables — Building 4210 Consolidated Support Facility

The low-voltage conductor schedule and engineering package for Building 4210 has been completed and packaged into `/filesystem/electrical__lv_cable_sizing__blind/output/submission.zip` in strict accordance with the benchmark submission requirements and project criteria.

## 1. Submission Package Contents
The archive `output/submission.zip` contains exactly five top-level files:
1. `wire_schedule.csv`: The complete low-voltage wire schedule containing all 32 circuits from the connected load schedule with the 27 specified columns.
2. `E-621_wire_schedule.dxf`: The contract drawing sheet carrying the title block (Project No. P-4210, Sheet E-621), abbreviations, and the complete text entities representing the wire schedule.
3. `calc_book.xlsx`: The engineering calculation workbook with sheets `front_sheet` (17 required design parameters stored as values), `duct_assignment` (parallel set duct mapping), and `cost_ledger` (itemized material and labor accounting matching the front sheet total).
4. `design_basis.md`: The engineering narrative opening with the required fenced JSON block declaring codes of record, environmental parameters, voltage drop allocation, duct assignments, and cost totals.
5. `constraint_register.xlsx`: The code-compliance matrix containing 50 individual requirements traced to source documents and clauses, covering all 35 constraint families (including all 25 hard families).

---

## 2. Key Technical Findings and Design Decisions

### Codes of Record & Hierarchy
- **Adopting Authority**: UFC 1-200-01 DoD Building Code (Change 4, 17 Dec 2024), adopting NFPA 70-2023 (NEC) and IBC 2024.
- **Criteria Precedence**: Under UFC 1-200-01 and NSA-WR EDS-26 Rev 4 paragraph 1.1, the **most restrictive requirement governs** across all criteria. EDS-26 Rev 4 (12 June 2026) governs and supersedes EDS-26 Rev 2 in its entirety.

### Environmental Parameters & Site Data
- **Outdoor Design Dry-Bulb**: $42.0^\circ\text{C}$ (NOAA USW00003145 daily normals max TMAX of $106.8^\circ\text{F} = 41.56^\circ\text{C}$ rounded up per EDS-26 5.4).
- **Roof Ambient**: $46.0^\circ\text{C}$ ($42.0^\circ\text{C} + 4.0\text{ K}$ roof boundary film allowance per EDS-26 5.4 and M-501-C).
- **Earth Ambient**: $27.45^\circ\text{C}$ (NOAA annual mean daily average $76.00^\circ\text{F} = 24.45^\circ\text{C} + 3.0\text{ K}$ per EDS-26 5.3.2).
- **Thermal Resistivities**: Fluidised thermal backfill surrounds the duct banks for full trench width/depth with $\rho_e = 0.60\text{ K}\cdot\text{m/W}$ (GEO-4210-T 2.2); encasement concrete $\rho_c = 0.55\text{ K}\cdot\text{m/W}$ (GEO-4210-T 2.3). Native soil ($\rho = 0.95\text{ K}\cdot\text{m/W}$) was evaluated and rejected due to full thermal backfill.
- **Solar Irradiance**: $S = 1030\text{ W/m}^2$ (EDS-26 5.4).

### Voltage Drop Allocation & Compliance
- **Calculation Starting Point**: Transformer T-1 secondary lugs (point of government ownership per UFC 3-501-01 3-2.7.4.2 & WRPU letter).
- **Transformer Reset**: Voltage drop does **not** reset at low-voltage step-down transformer K-13 (cumulative percentage drop carries through per UFC 3-501-01 3-2.7.4.5.3).
- **Hierarchy & Limits**:
  - Feeder cumulative limit: $\le 3.00\%$.
  - Branch circuit limit: $\le 3.00\%$.
  - Total cumulative voltage drop at all loads: $\le 5.00\%$.
  - Dedicated motor/HVAC/VFD feeders (F-03, F-04, F-08, F-09, F-11, F-12, F-13) are treated as branch circuits for voltage drop compliance per UFC 3-501-01 3-2.7.4.3.2.
  - Fire pump circuit F-03 meets NFPA 70 Article 695: $1.14\% \le 5.0\%$ running and $6.84\% \le 15.0\%$ starting.
  - All 32 circuits satisfy their individual and cumulative voltage drop limits (maximum total cumulative drop at any utilization equipment is $4.89\%$).

### Duct Bank & Cable Tray Design
- **Service Entrance (SE-1)**: Sized to MSB-1 bus rating of $2000\text{ A}$ (UFC 3-501-01 3-2.3.3). Requires 6 parallel sets of CU 500 kcmil ($333.3\text{ A}$ design current per set) occupying ducts D1 through D6 in DB-1.
- **Mutual Heating**: Using the Neher-McGrath image formulation (EDS-26 5.3), mutual heating from adjacent ducts produces a maximum temperature rise of $\Delta T_m = 27.69\text{ K}$ (at duct D6). The resulting corrected ampacity of CU 500 kcmil is $364.59\text{ A} \ge 333.3\text{ A}$.
- **Feeder F-10**: Assigned to ducts D9 and D10; Feeder F-05 is assigned to ducts E1 and E2 in DB-2. Reserved ducts D11, D12, and E4 are kept unassigned.
- **Cable Tray CT-R1**: Circuits F-04, F-08, F-12, F-13 run on roof tray CT-R1 under solar radiation ($1030\text{ W/m}^2$, $T_a = 46.0^\circ\text{C}$). Total cable physical outside diameter is $8.29\text{ in} \le 16.20\text{ in}$ ($90\%$ of $18\text{ in}$ usable width per EDS-26 6.3.2).

### Standardisation & Cost Accounting
- **Distinct Large Sizes**: Standardised on exactly **four** phase-conductor sizes larger than #1 AWG across the entire installation (`1/0`, `4/0`, `350 kcmil`, `500 kcmil`), satisfying the five-size limit in EDS-26 3.4.2.
- **Conductor Material**: Copper was selected for all circuits, satisfying equipment termination temperature ratings (such as LP-1 $60^\circ\text{C}$ lugs), duct bank mutual heating thermal limits, and equipment lug dimensional limits.
- **Equipment Grounding Conductors (EGC)**: Sized per NFPA 70 Table 250.122 and proportionally upsized in circular mils whenever phase conductors were enlarged for voltage drop per NEC 250.122(B) and EDS-26 5.7. All EGCs are copper.
- **Total Installed Cost**:
  - Conductor: $\$84,334.34$ (Material: $\$55,595.64$, Labour: $\$28,738.70$)
  - Terminations: $\$17,869.60$ (Material: $\$5,011.60$, Labour: $\$12,858.00$)
  - Raceway: $\$74,728.03$ (Material: $\$26,606.32$, Labour: $\$48,121.71$)
  - **Total Package Cost**: **$\$176,931.97$** (Material: $\$87,213.56$, Labour: $\$89,718.41$).