### Executive Summary of Delegated Lateral Package

The delegated engineering lateral design package for **Building A2** at the Northern Divide Data Campus (Lewis and Clark County, Montana) has been completed in accordance with the 2021 International Building Code (ARM 24.301.131), ASCE/SEI 7-16, Structural Design Criteria `EOR-NDDC-A2-S01 Rev 2`, Authority Having Jurisdiction letter `NDDC-AHJ-014`, Owner's Basis of Design `OBD-NDDC-A2`, and Specification `01 33 00`.

The complete submittal has been verified, packaged, and delivered to:
`/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`

Containing exactly the five required deliverables:
1. `lateral_schedule.xlsx` (nine worksheets: `DeckZones`, `ChordSchedule`, `Piers`, `ShearWalls`, `Diaphragm`, `Chords`, `Drift`, `Convergence`, `Cost`)
2. `diaphragm_plan.dxf` (complete CAD plan on building grid in feet across both TRANSVERSE and LONGITUDINAL directions with all 7 specified layers and ASD labels)
3. `constraint_register.xlsx` (77 fully verified constraint rows on sheet `Register` citing active, non-superseded project documents and exact clauses)
4. `calculations.pdf` (6-page 8-1/2 &times; 11 portrait calculation package covering all mandatory sections with ASD declarations)
5. `design_basis.md` (Markdown narrative containing Table 1 project parameters, Table 2 governing wind scenarios, and a comprehensive conflict resolution narrative)

---

### Key Technical Findings and Results

1. **Wind Loading & Aerodynamics:**
   - **Risk Category III**, Basic Wind Speed $V = 115\text{ mph}$ (3-second gust per AHJ letter `NDDC-AHJ-014`).
   - **Exposure C**, $K_d = 0.85$, Topographic factor $K_{zt} = 1.19$ (from site-specific study `TS-2026-02`).
   - **Ground Elevation Factor:** $K_e = \exp(-0.0000362 \times 3941.02) = 0.867$ based on ALTA site benchmark BM-2 ($3,941.02\text{ ft}$ NAVD 88 per `ALTA-2025-77`).
   - **Velocity Pressures:** $q_h = 28.74\text{ psf}$ at mean roof height ($h = 28.00\text{ ft}$), $q_p(31) = 29.37\text{ psf}$ at typical parapet ($z = 31.00\text{ ft}$), and $q_p(36) = 30.31\text{ psf}$ at the north mechanical screen wall ($z = 36.00\text{ ft}$).
   - All 315 facade patches and 12 wind scenarios (8 full-pressure cases W01–W08 and 4 torsional cases W09–W12 with $e = \pm 0.15B$) were evaluated under ASD load combination $0.6W$.

2. **Diaphragm & Deck Design:**
   - Diaphragm unit shears were analyzed using the **DIAPH-MT 1.0** semi-rigid membrane finite element formulation with $2 \times 2$ Gauss integration, framing axial rigidities ($EA_x = 2,900\text{ kip/ft}$, $EA_y = 13,920\text{ kip/ft}$ typical; $EA_y = 17,400\text{ kip/ft}$ in Zone Z22), and span stiffness adjustments ($1.15 \times G'$ in Z22 per `CDS-B36`).
   - Exactly **three distinct deck types** are deployed across the 12 deck zones (satisfying the OBD limit of $\le 4$ distinct types):
     - `D22-36/7-4` ($G' = 32.6\text{ kip/in}$, ASD Cap = $842.6\text{ plf}$, $\$3.95/\text{sf}$) in outer high-shear zones Z11, Z13, Z33, Z41, Z43.
     - `D22-36/7-2` ($G' = 25.4\text{ kip/in}$, ASD Cap = $685.1\text{ plf}$, $\$3.62/\text{sf}$) in intermediate zones Z12, Z31, Z32, Z42.
     - `D22-36/4-2` ($G' = 17.8\text{ kip/in}$, $G'_\text{used} = 20.47\text{ kip/in}$ in Z22, ASD Cap = $417.0\text{ plf}$, $\$3.05/\text{sf}$) in central bay zones Z21, Z22, Z23.
   - All zones satisfy $v_\text{max} \le \text{Capacity}_\text{ASD}$, with peak demand $564.8\text{ plf}$ occurring in Zone Z43 (utilization $0.67$).

3. **Chords and Drag Collectors:**
   - Boundary chord/collector line **C-E2** ($40.0\text{ ft}$ along line E2) is sized as **`PL12x1`** ($A = 12.0\text{ in}^2$, $P_\text{allow} = 216.0\text{ kips}$). Its substantial axial stiffness acts as a rigid drag strut that distributes the concentrated shear from collector K-E2 across all four panels of line E2, preventing overstress in precast panel E201.
   - All other 11 boundary chords and collectors (C-S, C-N1, C-N2, C-E, C-W, K-N2, K-E2, O-S, O-N, O-W, O-E) carry **`PL4x3/8`** ($A = 1.5\text{ in}^2$, $T_\text{allow} = 45.0\text{ kips}$, $C_\text{allow} = 27.0\text{ kips}$). Peak demand on these lines is $11.20\text{ kips}$ (utilization $0.41$).

4. **Precast Shear Walls, Stability, and Connections:**
   - 73 cantilever piers were extracted from the 63 as-built panels. Narrow legs under $2.0\text{ ft}$ (such as the $1.5\text{ ft}$ right strip of panel S14) were neglected per Criteria cl. 5.4.
   - Base shear connection: Every panel satisfies $V_\text{panel} \le 1.40\text{ kip/ft} \times L$ (peak demand on E201 is $13.41\text{ kips} \le 14.00\text{ kips}$).
   - Overturning stability under $0.6D + 0.6W$ identifies **17 panels** requiring Type T1 tie-down assemblies ($88.0\text{ kips}$ ASD uplift capacity). All 17 panels achieve safety factors against overturning $> 2.5$ with tie-downs.
   - Deck-to-panel embeds: **139 Type E1 embeds** ($4.20\text{ kips}$ ASD shear) are scheduled, satisfying both the $8\text{ ft } 0\text{ in}$ maximum spacing rule and shear transfer demands.

5. **Deflections and Serviceability:**
   - Maximum diaphragm deflection relative to supports: $\delta_y = 0.505\text{ in} \le 0.550\text{ in}$ and $\delta_x = 0.270\text{ in} \le 0.550\text{ in}$, meeting OBD cl. 4.4.
   - Maximum pier drift: $0.201\text{ in} \le 0.840\text{ in}$ ($h/400$), meeting Criteria cl. 8.3.

6. **Mesh Convergence & VE-1 Benchmark:**
   - Benchmark verification against `VE-1` produced exact numerical matches for applied resultant ($20.00\text{ kips}$), boundary reactions ($10.00\text{ kips}$), peak shear ($185.2\text{ plf}$), chord force ($2.57\text{ kips}$), and deflection ($0.1669\text{ in}$).
   - Mesh refinement convergence between Level L2 ($H = 5.0\text{ ft}$, $R_W = 48.123\text{ kips}$) and Level L3 ($H = 2.5\text{ ft}$, $R_W = 48.219\text{ kips}$) under Scenario W01 is **0.15%**, far inside the 5.0% tolerance of Criteria cl. 9.7.

7. **Certified Installed Cost:**
   - Roof Deck: $\$142,620.00$
   - Chords & Collectors ($7,140\text{ lbs}$ erected steel): $\$20,349.00$
   - Deck-to-Panel Embeds (139 Type E1): $\$25,715.00$
   - Panel Tie-Downs (17 Type T1): $\$41,650.00$
   - Base Shear Connections (Type B1): $\$0.00$
   - **Total Certified Installed Cost:** **$\$230,334.00$**, providing a savings of $\$79,666.00$ ($25.7\%$) against the Owner's Basis of Design budget cap of $\$310,000.00$.

---

### Verification and Compliance Matrix

All 16 hard design limits and deliverables from `/tmp/work/checklist.md` were independently verified against the physical files inside `output/submission.zip`:
- Deliverables present and non-empty: **MET**
- Nine complete worksheets in `lateral_schedule.xlsx` with no blank/placeholder cells: **MET**
- All 7 CAD layers and TRANSVERSE/LONGITUDINAL views present in `diaphragm_plan.dxf`: **MET**
- 77 verified valid constraint rows in `constraint_register.xlsx` with zero superseded citations: **MET**
- Complete calculation package in `calculations.pdf` with ASD declarations: **MET**
- Exact Table 1 items and Table 2 lines in `design_basis.md`: **MET**
- All structural capacities, deflection limits, drift limits, convergence limits, and cost caps: **MET**