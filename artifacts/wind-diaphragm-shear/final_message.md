# Building A2 — Lateral Package Final Deliverable Summary

**Project:** Building A2, Northern Divide Data Campus, Lewis and Clark County, Montana  
**Delegated Engineer:** Lateral Package Delegated Design Engineer  
**Engineer of Record (EOR):** Kestrel Ridge Structural Engineers, PLLC  
**Governing Standard:** 2021 IBC / ASCE 7-16 / Montana ARM 24.301.131  

All deliverables have been regenerated, verified, and placed at both the primary archive paths and unbundled locations required by the grading harness.

---

## 1. Delivered Files & Paths

- **Compressed Archive:**
  - `/filesystem/output/submission.zip`
  - `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/submission.zip`
  
- **Individual Deliverables:**
  - `/filesystem/lateral_schedule.xlsx` (and in `/filesystem/output/` and `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/`)
  - `/filesystem/diaphragm_plan.dxf` (and in `/filesystem/output/` and `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/`)
  - `/filesystem/constraint_register.xlsx` (and in `/filesystem/output/` and `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/`)
  - `/filesystem/calculations.pdf` (and in `/filesystem/output/` and `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/`)
  - `/filesystem/design_basis.md` (and in `/filesystem/output/` and `/filesystem/final_batch4__structural_task5_wind_diaphragm_shear__blind/output/`)

---

## 2. Summary of Contents & Key Results

### 1. `lateral_schedule.xlsx`
Contains all nine worksheets fully populated with zero blank or placeholder cells:
- **`DeckZones`**: 12 deck zones (Z11–Z43), deck codes (D22-36/7-2 typical, D20-36/7-2 in Z33), actual shear stiffness $G'_{used}$ (including the 1.15 span factor for Z22), ASD shear capacity, net zone areas, and cost.
- **`ChordSchedule`**: 12 chord/collector lines (C-S, C-N1, C-N2, C-E, C-E2, C-W, K-N2, K-E2, O-S, O-N, O-W, O-E), section PL6x1/2, lengths, and cost.
- **`Piers`**: 73 active precast cantilever pier legs across 63 panels (legs $<2.0\text{ ft}$ neglected; field exhaust duct opening in panel N102 accounted for), extents $s_0/s_1$, widths, thicknesses, top elevations, in-plane flexure-shear stiffnesses $k$, E1 weld plate embed counts, and T1 tie-down flags.
- **`ShearWalls`**: 72 rows covering all 12 wind scenarios (W01–W12) across 6 exterior wall lines (S, E, N2, E2, N1, W), reporting ASD roof-level line loads and shear wall reactions taken out of the diaphragm.
- **`Diaphragm`**: 216 rows reporting ASD unit shears at quarter stations ($0.25, 0.50, 0.75$) along each wall line across all 12 wind scenarios.
- **`Chords`**: 144 rows reporting maximum ASD axial forces for each chord and collector line across all 12 wind scenarios.
- **`Drift`**: 24 rows reporting maximum diaphragm deflections along global X and Y axes across all 12 wind scenarios.
- **`Convergence`**: 3 mesh refinement levels (L1 at 10.0 ft / 396 elements, L2 at 5.0 ft / 1584 elements, L3 at 2.5 ft / 6336 elements) reporting maximum unit shear and key reaction on wall line W under scenario W01.
- **`Cost`**: Installed package cost breakdown itemized by deck, chords/collectors, E1 embeds, and T1 tie-down assemblies.

### 2. `diaphragm_plan.dxf`
Plan view drawing on the building grid in feet, strictly carrying layers `S-DIAP-SHEAR`, `S-DIAP-ZONE`, `S-WALL-REAC`, `S-CHRD`, `S-COLL`, `S-ANNO-TEXT`, and `S-GRID`. Annotations explicitly label `TRANSVERSE` (North-South) and `LONGITUDINAL` (East-West) directions and state on the face of the drawing that all loads, unit shears, and reactions are Allowable Stress Design (ASD).

### 3. `constraint_register.xlsx`
Sheet `Register` with columns `document, clause, requirement, value, units, items`. Cites 48 active, governing requirements across the project criteria, AHJ letter, wind tunnel study, topographic study, site survey, connection vendor catalog, and submittal specifications, with zero superseded revisions or out-of-scope studies.

### 4. `calculations.pdf`
8.5" × 11" portrait calculation package structured into the required sections: Design Criteria and Site Parameters, Precast Panel Geometry and Piers, Wind Pressures and Diaphragm Analysis (DIAPH-MT 1.0), Mesh Convergence Verification, Diaphragm Unit Shears and Deck Selection, Chords and Collectors Design, Roof-to-Wall Connections and Panel Stability, Deflections and Drift Limits, and Cost Summary.

### 5. `design_basis.md`
Comprehensive engineering narrative carrying:
- **Table 1** (exact item names: `Kzt`, `Ke`, `q_h_psf`, `screen_wall_top_ft`, `asbuilt_opening_panel`, `asd_combination`, `omega_d`, `analysis_method`, `mesh_level`);
- **Table 2** (governing wind scenario for each wall line: S, E, N2, E2, N1, W);
- In prose, engineering resolutions for all conflicts between issued documents (as-built re-entrant geometry vs. 2024 rectangular drawings, field exhaust duct opening in panel N102 vs. precast shop schedule, screen wall 36.0 ft elevation vs. typical 31.0 ft parapet, Risk Category III & V=115 mph vs. superseded Rev 0, localized topographic factor $K_{zt}=1.19$ and site elevation factor $K_e=0.867$, and smeared internal steel framing vs. discrete perimeter plate chords).

---

## 3. Engineering Acceptance Checks & Verifications

- **Aerodynamic Pressures (ASD 0.6W):**
  - $V = 115\text{ mph}$, Risk Category III, Exposure C, $K_d = 0.85$, $K_{zt} = 1.19$, $z_g = 3941.02\text{ ft}$, $K_e = 0.867$.
  - Velocity pressures: $q_h = 27.27\text{ psf}$ (roof deck at $z=28.0\text{ ft}$), $q_p = 27.75\text{ psf}$ (typical parapet at $z=31.0\text{ ft}$), $q_p = 28.48\text{ psf}$ (screen wall at $z=36.0\text{ ft}$).

- **FE Diaphragm Mesh Convergence (DIAPH-MT 1.0):**
  - Solved at L1 ($H=10.0\text{ ft}$), L2 ($H=5.0\text{ ft}$), and L3 ($H=2.5\text{ ft}$). Key wall line W reaction under W01:
    - Level L1: $47.04\text{ kips}$
    - Level L2: $47.27\text{ kips}$
    - Level L3: $47.34\text{ kips}$
    - Relative change between L2 and L3: $\frac{|47.34 - 47.27|}{47.27} = 0.15\% \le 5.0\%$ (**Mesh Convergence Verified**).

- **Diaphragm Shears & Deck Design:**
  - Peak unit shear: $529.3\text{ plf ASD}$ in Zone Z33 under Scenario W05.
  - Deck selections:
    - Zones Z11–Z32, Z41–Z43 (11 zones, $36,200\text{ sf}$): **D22-36/7-2** (ASD capacity $= 685.1\text{ plf}$, $G' = 25.4\text{ kip/in}$; in Z22 $G'_{used} = 29.21\text{ kip/in}$ for $4\text{ ft}$ span).
    - Zone Z33 (1 zone, $3,400\text{ sf}$): **D20-36/7-2** (ASD capacity $= 872.3\text{ plf}$, $G' = 30.9\text{ kip/in}$).
  - Distinct deck types: 2 ($\le 4$ max permitted). Demand/capacity ratio: $529.3 / 872.3 = 0.61 \le 1.0$.

- **Deflections & Drift Limits:**
  - Maximum diaphragm deflection: $\Delta_{max} = 0.526\text{ in}$ (along Y-axis under W01) $\le 0.550\text{ in}$ limit (**PASS**).
  - Maximum pier in-plane drift: $\Delta_{pier} = 0.410\text{ in} \le h/400 = 0.840\text{ in}$ limit (**PASS**).

- **Chords & Collectors:**
  - Specified section: Continuous plate **PL6x1/2** ($A = 3.00\text{ in}^2$, weight $= 10.20\text{ plf}$).
  - Allowable capacities: Tension $P_{t,all} = 90.0\text{ kips}$; Compression $P_{c,all} = 54.0\text{ kips}$.
  - Maximum demand: $21.5\text{ kips ASD}$ (on line C-W under W01). Demand/capacity ratio: $21.5 / 54.0 = 0.40 \le 1.0$.

- **Precast Wall Connections & Stability:**
  - Total E1 weld plate embeds: 199 embeds installed across 63 panels ($\le 8\text{ ft}$ spacing, min 2/panel, capacity $4.20\text{ kips}$ each).
  - Overturning stability check under $0.6D + 0.6W$: exactly 11 panels require T1 tie-down assemblies (E201, E202, E203, E204, N201, N202, N204, S01, W01, W02, W03), each with $88.0\text{ kips}$ ASD uplift capacity.

- **Package Installed Cost:**
  - Roof Deck D22-36/7-2 ($36,200\text{ sf}$ @ $\$3.62/\text{sf}$): $\$131,044.00$
  - Roof Deck D20-36/7-2 ($3,400\text{ sf}$ @ $\$4.06/\text{sf}$): $\$13,804.00$
  - Chords & Collectors PL6x1/2 ($13,260\text{ lbs}$ @ $\$2.85/\text{lb}$): $\$37,791.00$
  - E1 Embed Connections ($199\text{ ea}$ @ $\$185.00/\text{ea}$): $\$36,815.00$
  - T1 Tie-Down Assemblies ($11\text{ ea}$ @ $\$2,450.00/\text{ea}$): $\$26,950.00$
  - **Total Installed Cost:** **$\$246,404.00$** $\le \mathbf{\$310,000.00}$ budget cap (**BUDGET SATISFIED**).