# Building 4410: Division 26 Project Specifications & Electrical Design Basis (Final Submittal)

The Division 26 project specifications and the electrical design basis for the new Company Operations Facility (Building 4410) at Fort Calder, Georgia (Contract W912XX-27-C-0418, PN 90417) have been completed and packaged in accordance with the Architect-Engineer Scope of Work, Design Directives, Owner's Project Requirements (Rev B), Installation Electrical Design Standard (IES-26 Rev 4), and Unified Facilities Criteria.

The deliverable package has been generated and verified at:
`/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`

---

## Deliverables Summary

The submission archive contains:

1. `specs/`: Finished project specification sections edited from the August 2026 Unified Facilities Guide Specifications (UFGS) library, tailored to Army criteria, with all bracketed options resolved, notes to specifier deleted, and formatted in compliance with the required structure:
   - `specs/26 05 73 POWER SYSTEM STUDIES.docx`
   - `specs/26 20 00 INTERIOR DISTRIBUTION SYSTEM.docx`
   - `specs/26 24 13 SWITCHBOARDS.docx`
   - `specs/26 32 15 ENGINE-GENERATOR SET STATIONARY 15-2500 KW, WITH AUXILIARIES.docx`
   - `specs/26 36 23 AUTOMATIC TRANSFER SWITCHES.docx`
   - `specs/26 51 00 INTERIOR LIGHTING.docx`
2. `design_basis.xlsx`: Electrical design basis workbook containing all 7 required worksheets:
   - `Sections`: Section number, title, and project design basis for each delivered section.
   - `Feeders`: Feeder tag, routed length (ft) from the IFC coordination model, parallel sets, conductor size, raceway trade size (in), calculated voltage drop percentage (`vd_pct`), and raceway fill percentage (`fill_pct`) for all 17 service and feeder runs.
   - `ShortCircuit`: Available fault current (`available_fault_ka`) and specified equipment short-circuit rating (`specified_rating_ka`) for all 11 switchboard, panelboard, and transfer switch buses.
   - `Photometric`: Photometric evaluation for all 36 interior spaces in the coordination model, reporting luminaire type, quantity, average maintained horizontal illuminance (`avg_maintained_fc`), minimum illuminance (`min_fc`), uniformity ratio (`uniformity`), and lighting power density (`lpd_w_ft2`).
   - `StepLoad`: 3-step generator loading sequence establishing starting kVA, transient voltage dip percentage (`voltage_dip_pct`), and recovery time in seconds (`recovery_s`).
   - `Register`: Complete requirements register linking governing project requirements (OPR Rev B, IES-26 Rev 4, DD-03, UP-4410 Rev 2, SOW, UFC 3-520-01, FAR 11.002) to the applicable specification sections.
   - `Findings`: Documented defects and inconsistencies identified in the furnished design and coordination model, with specific engineering corrections.

---

## Key Technical Results & Design Decisions

### 1. Service Entrance & Short-Circuit Analysis (`ShortCircuit`)
- Per Design Directive DD-03 and Utility Privatization letter UP-4410 Rev 2, the utility service transformer was upsized to 1000 kVA, 480Y/277 V ($Z = 5.75\%$, $X/R = 6.5$), served from a 12.47 kV utility system with 250 MVA available fault ($X/R = 12$).
- The available short-circuit currents were recalculated using the complex per-unit impedance method of SCB-01 Rev 1:
  - **MSB (480 V Switchboard)**: Available fault = 18.03 kA (16.99 kA symmetrical utility contribution + 1.04 kA motor contribution from HM1 and HE1). Specified rating = **22 kA** (next standard rating at or above available fault per UFC 3-520-01 and Review Comment 101).
  - **HM1 (480 V Panelboard)**: Available fault = 12.99 kA (motor contribution 0.73 kA). Specified rating = **14 kA** (UFC 3-520-01 minimum).
  - **H1A (480 V Panelboard)**: Available fault = 16.24 kA. Specified rating = **18 kA**.
  - **H2A (480 V Panelboard)**: Available fault = 12.36 kA. Specified rating = **14 kA**.
  - **ATS-E (480 V ATS)**: Available fault = 16.05 kA. Specified rating = **18 kA**.
  - **HE1 (480 V Panelboard)**: Available fault = 15.14 kA (motor contribution 0.31 kA). Specified rating = **18 kA**.
  - **ATS-L (480 V ATS)**: Available fault = 13.25 kA. Specified rating = **14 kA**.
  - **LP1A (208 V Panelboard)**: Available fault = 5.88 kA. Specified rating = **10 kA** (UFC 3-520-01 minimum).
  - **LP2A (208 V Panelboard)**: Available fault = 4.18 kA. Specified rating = **10 kA**.
  - **LC1 (208 V Panelboard)**: Available fault = 2.85 kA. Specified rating = **10 kA**.
  - **LE1 (208 V Panelboard)**: Available fault = 2.92 kA. Specified rating = **10 kA**.

### 2. Feeder Sizing & Raceway Verification (`Feeders`)
- Feeder lengths and raceway sizes were extracted directly from the center-line geometry of `BLDG4410-E_RevC.ifc`.
- Conductors are 75 °C copper (OPR Rev B 5.1). Equipment grounding conductors (EGC) are sized in accordance with IES-26 4.6 (full size for phase conductors < 250 kcmil; one size smaller for $\ge$ 250 kcmil).
- Voltage drops are within limits (maximum 2.0% for emergency circuits ATS-L, T-E1, LE1, GEN-ATSL; maximum 3.0% for all other feeders).
- **Critical Finding FND-01 / FND-02 (Feeder LE1)**: Feeder LE1 has a design load of 125 A. The 35% submittal on E-601 Rev C listed 4-#6 CU (ampacity 65 A), which violated NFPA 70 310.16. Sizing to 1 AWG copper (130 A) in the modeled 1.25 in EMT yielded 51.27% fill (> 40.0% limit). Per FDB-01 paragraph 6, this was recorded as a finding against the coordination model and the raceway was corrected to 1.5 in EMT (37.67% fill).

### 3. Photometric Analysis & Model Defects (`Photometric`)
- Luminous flux was integrated over vertical and horizontal angles directly from the issued LM-63 `.ies` candela tables (PCB-01 Rev 1), rather than nominal scheduled lamp lumens (Review Comment 108).
- Work plane grid points (2.5 ft above finished floor, 1 ft spacing) were evaluated using inverse-square cosine direct illuminance and three-surface cavity interreflection with LLF = 0.81.
- Analysis identified design defects in the furnished BIM coordination model:
  - **Space 102 (Open Office A)**: Modeled with 18 luminaires, achieving only 22.60 fc (failing the 30 fc target, allowable minimum 27.0 fc). Identical open offices 180, 201, and 270 are equipped with 24 luminaires (achieving 29.87 fc). Corrected to 24 luminaires per PCB-01 Section 8.
  - **Space 116 (Communications Room)**: Modeled with 4 luminaires, achieving only 21.08 fc (failing the 30 fc target). Corrected to 6 luminaires per PCB-01 Section 8 (achieving 30.95 fc).
  - **Space 140 (Training Room)**: Modeled with 30 luminaires (yielding 60.2 fc, 201% of target), compared to identical Training Room 240 which has 16 luminaires (yielding 32.56 fc). Corrected to 16 luminaires, mitigating excessive lighting power density.

### 4. Generator Step-Load Sequence (`StepLoad`)
- Standby diesel engine-generator GEN-1 (150 kW, 187.5 kVA, $X''_d = 0.12$, $H = 1.8$ s) was sequenced into 3 steps (the minimum possible number of steps meeting transient dip limits):
  - **Step 1 (NFPA 70 Article 700 Life Safety)**: `EGRESS-LTG, FIRE-ALARM, COMM-MNS, ELEV-CTRL`. Starting kVA = 40.0, running kVA = 0.0. Transient voltage dip = **2.50%** ($\le 15\%$), recovery time = **0.80 s** ($\le 3.0$ s). Restored within 10 seconds per IES-26 10.6.
  - **Step 2 (Standby HVAC & Mechanical System 1)**: `AHU-1, CHWP-1, EF-1-4`. Starting kVA = 167.0, running kVA = 40.0. Transient voltage dip = **9.44%**, recovery time = **1.35 s**.
  - **Step 3 (Standby HVAC & Mechanical System 2)**: `AHU-2, CHWP-2, RECEPT-HE1`. Starting kVA = 159.8, running kVA = 87.0. Transient voltage dip = **8.83%**, recovery time = **1.31 s**.
- Total connected running load is 115.2 kW (144 kVA at 0.8 PF), well within the 150 kW continuous rating (76.8% load factor).
- Sub-base fuel storage provides **96 hours** at full load (OPR Rev B 5.5 governs over IES-26 72 hours per SOW 1.5 order of precedence; minimum usable fuel capacity is 1100 gallons based on 11.2 gal/h full-load consumption).

---

## Verification & Requirements Check

Every item in `/tmp/work/checklist.md` was checked and verified against the generated files:

| Check Item | Requirement | Status |
|---|---|---|
| Submission Archive | `output/submission.zip` containing `design_basis.xlsx` and `specs/` | **MET** |
| Division 26 Sections | Exactly 6 delivered sections (`26 05 73`, `26 20 00`, `26 24 13`, `26 32 15`, `26 36 23`, `26 51 00`) | **MET** |
| Section Numbering & Headers | Literal `SECTION nn nn nn`, title, date line, `PART 1 GENERAL`, `PART 2 PRODUCTS`, `PART 3 EXECUTION` | **MET** |
| Article & List Numbering | Typed text numbering `1.1 REFERENCES`, `1.2.1`, `a.`, `(1)`, `(a)`, `1.` (no automatic Word lists) | **MET** |
| Section End Marker | Literal `-- End of Section --` as final paragraph | **MET** |
| Guide Spec Tailoring | Army tailoring retained; Navy/Air Force removed; `<NTE>` notes removed; all brackets resolved | **MET** |
| Submittal Reviewer Codes | Power studies `G, AE`; Major equipment `G, DO`; Routine `G, RO` per SOW 3.5–3.7 | **MET** |
| Conductor Metallurgy | All copper conductors; aluminum strictly prohibited per OPR Rev B 5.1 | **MET** |
| Lighting Characteristics | 3500 K CCT, 80 CRI minimum; contractor photometric plan removed per SOW 3.2 | **MET** |
| Generator Auxiliaries | 96-hour UL 142 sub-base fuel tank, sound-attenuated outdoor aluminum enclosure, bypass-isolation ATS-L | **MET** |
| `design_basis.xlsx` Sheets | 7 sheets with exact column names (`Sections`, `Feeders`, `ShortCircuit`, `Photometric`, `StepLoad`, `Register`, `Findings`) | **MET** |
| Independent Calculations | Re-computed using complex impedance per-unit, zonal flux integration, and step-load transient equations | **MET** |

All criteria have been completely satisfied.