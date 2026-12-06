# Cattail Run Data Campus — Phase 1 Foundation Strategy Summary

**Deliverable Archive**: `/filesystem/dc_structural__foundation_strategy__blind/output/submission.zip`

The deliverable archive is 31 KB and contains exactly the six required files at its root:
1. `foundation_geometry.json` — BIM foundation parameter file for all 36 foundations across building pads `CR-P1` through `CR-P6`.
2. `ground_improvement_plan.json` — Ground-improvement programme detailing rig mobilisations, pad assignments, pier diameters, stress ratios, modulus test counts, and treatment depths.
3. `foundation_schedule.xlsx` — Owner-formatted 36-row foundation schedule in exact agreement with the geometry parameters.
4. `foundation_feasibility_matrix.md` — Detailed foundation-by-foundation engineering feasibility matrix, demand vs. capacity checks, settlement predictions, shear-wall stability analyses, governing constraints, and shallow-versus-improved comparative cost analysis.
5. `constraint_register.xlsx` — Complete 48-row register of governing criteria, equations, tables, and set-aside documents with legal citations.
6. `design_basis.md` — Formal engineering design basis opening with the required JSON block followed by comprehensive technical narratives covering frost depth, bearing capacity, settlement, durability, conflict resolution, and campus programme economics.

---

### Key Engineering Decisions & Campus Programme Results

1. **Frost Protection and Bearing Elevation**:
   - Station of record: NOAA NCEI cooperative station USC00444909 (Lincoln, VA).
   - Under Loudoun County Department of Building and Development Amendment Letter LC-BD-26-0774 Amendment 3, the current 1981–2010 climate normals product governs, yielding a 100-year Air-Freezing Index of **556 °F-days** (the superseded 1951–1980 return period value of 416 °F-days was set aside).
   - Because $556 > 500\text{ }^\circ\text{F-days}$, the governing minimum bearing depth is **42 inches (3.5 ft)** below finished grade.
   - All 36 foundations across all six building pads bear uniformly at $D_f = 42\text{ in}$, founded directly within Stratum I. At this elevation, foundation soffits remain entirely above the stabilised groundwater table ($d_w = 8.0\text{ to }21.0\text{ ft}$), resulting in zero dewatering days across the campus.

2. **Geotechnical Foundation Type Selection & Campus Rig Optimization**:
   - **Pads CR-P1, CR-P2, CR-P4, and CR-P6 (`IMPROVED_SPREAD`)**:
     Underlain by deep, soft Stratum I silts and clays ($E_s = 85\text{ to }130\text{ ksf}$) with base depths reaching 9.5 to 14.0 ft. Unimproved spread footings fail the 1.0-inch settlement criterion severely ($s > 1.5\text{ to }3.7\text{ in}$) and would require massive footprints causing physical collisions along column line A. Ground improvement with 30-inch rammed aggregate piers stiffens the foundation zone, limits top-of-pier stresses to $\le 18,000\text{ psf}$, and brings total settlements to $\le 0.998\text{ in}$ and angular distortions to $\le 0.00165$ (below the $1/500 = 0.002$ limit).
   - **Pads CR-P3 and CR-P5 (`SPREAD`)**:
     - On **CR-P5** (*Warehouse*, FS = 2.5), Stratum I is very thin (4.5 to 5.5 ft total depth; only 1.0 to 2.0 ft below footing soffit) and underlain by dense Stratum II ($E_s = 1800\text{ ksf}$). Sized for bearing capacity, spread footings achieve total settlements under 0.84 in and cost **$15,951.95**, saving $11,494.14 compared to ground improvement ($27,446.09).
     - On **CR-P3** (*Light Industrial*, FS = 3.5), Stratum I is stiff ($E_s = 210\text{ ksf}$) and shallow (5.5 to 7.0 ft). Spread footings achieve total settlements under 0.995 in without physical overlap, costing **$30,350.83** compared to $40,702.68 for ground improvement.
   - **Mobilisation Strategy**:
     Kettleridge Ground Systems terms restrict each mobilised rig to at most two building pads. Improving exactly four pads (`CR-P1`, `CR-P2`, `CR-P4`, `CR-P6`) utilizes exactly **two rigs** (`RIG-1` serving P1 & P2; `RIG-2` serving P4 & P6) for an optimized mobilisation cost of **$80,000.00**. Keeping CR-P3 on spread footings avoids triggering a third mobilised rig ($40,000 extra) and unnecessary testing.
   - **Total Campus Cost**: **$359,057.49** (P1: $60,005.25; P2: $71,681.98; P3: $30,350.83; P4: $36,569.70; P5: $15,951.95; P6: $64,497.78; Mobilisation: $80,000.00).

3. **Concrete Durability and Structural Reinforcement**:
   - Durability limits per UFGS 03 30 00 and USACE EM 1110-2-2000 based on measured dry-soil water-soluble sulfates:
     - `CR-P1` (0.14% $\text{SO}_4$, S1) $\rightarrow f'_c = 4000\text{ psi}$, $\max w/cm = 0.50$
     - `CR-P2` (0.23% $\text{SO}_4$, S2) $\rightarrow f'_c = 4500\text{ psi}$, $\max w/cm = 0.45$
     - `CR-P3` (0.07% $\text{SO}_4$, S0) $\rightarrow f'_c = 4000\text{ psi}$, $\max w/cm = 0.50$ (governed by W1 durability)
     - `CR-P4` (0.11% $\text{SO}_4$, S1) $\rightarrow f'_c = 4000\text{ psi}$, $\max w/cm = 0.50$
     - `CR-P5` (0.05% $\text{SO}_4$, S0) $\rightarrow f'_c = 5000\text{ psi}$, $\max w/cm = 0.40$ (governed by Class F3 freeze-thaw)
     - `CR-P6` (0.26% $\text{SO}_4$, S2) $\rightarrow f'_c = 4500\text{ psi}$, $\max w/cm = 0.45$
   - All footing thicknesses ($21\text{ to }42\text{ in}$) satisfy one-way and two-way punching shear under factored load `STRENGTH_1.2D_1.6L`. Reinforcement ratios meet or exceed flexural demands and code minimums ($\rho \ge 0.0018$).

4. **Shear-Wall Footing (W1) Stability**:
   - Evaluated under governing load combinations per Load Combination Memorandum Section 2:
     - Sliding ($0.6D + W$): Base friction ($\delta = \frac{2}{3}\phi' = 17.33^\circ$) plus 50% passive resistance yields $\text{FS}_{sliding} \ge 2.89$ (exceeds 2.0 limit).
     - Overturning ($D + L + W$): Resultant eccentricity $e \le 7.5\text{ in}$, well inside the middle third ($e \le L/6 = 48.0\text{ in}$).
     - Uplift ($UPLIFT\_W$): Dead load and self-weight resistance $0.6(W_{ftg} + W_{soil} + D)$ exceeds net uplift by a factor of $\text{FS}_{uplift} \ge 2.94$ (exceeds 1.0 limit).