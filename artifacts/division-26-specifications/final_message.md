### Final Submittal Summary: Building 4410 Division 26 Project Specifications and Electrical Design Basis

**Deliverable Location:**  
`/filesystem/final_batch4__electrical_task8_electrical_specs__blind/output/submission.zip`

The deliverable package has been assembled and verified in accordance with the SOW, Unified Facilities Guide Specifications (UFGS), UFC 3-501-01, UFC 3-520-01, Fort Calder Installation Electrical Design Standard IES-26 (Rev 4), and Owner’s Project Requirements (OPR Rev B).

---

### Package Contents

Inside `submission.zip`:

1. **`specs/`** — Project specification sections in `.docx` format tailored for Army design-bid-build:
   - `specs/26 05 73.docx` — **POWER SYSTEM STUDIES** (08/23): Construction-phase short-circuit, protective device coordination, and arc flash studies performed on normal and standby generator sources by a registered PE with $\ge 5$ years study experience.
   - `specs/26 20 00.docx` — **INTERIOR DISTRIBUTION SYSTEM** (05/25): 480Y/277 V and 208Y/120 V branch circuits, panelboards, dry-type distribution transformers, copper conductors (feeders XHHW-2, branch THHN/THWN-2), and wiring devices.
   - `specs/26 24 13.docx` — **SWITCHBOARDS** (08/21): Service entrance main switchboard MSB (1250 A, 480Y/277 V, 3-phase, 4-wire, copper bus, 65 kA symmetrical interrupting rating).
   - `specs/26 32 15.docx` — **ENGINE-GENERATOR SET, STATIONARY (STANDBY)** (02/26): 150 kW / 187.5 kVA standby diesel generator set CP-150-D4, 96-hour sub-base fuel storage tank, sound-attenuated weather enclosure ($\le 72\text{ dBA}$ at 23 ft), transient limits ($\le 15\%$ voltage dip, $\le 10\%$ frequency dip, recovery $\le 2.0\text{ s}$).
   - `specs/26 36 23.docx` — **AUTOMATIC TRANSFER SWITCHES** (02/26): Emergency ATS-L (NFPA 70 Article 700, 4-pole, bypass-isolation) and optional standby ATS-E (Article 702, 4-pole, 30 s retransfer sequencing).
   - `specs/26 51 00.docx` — **INTERIOR LIGHTING** (05/20): Interior LED luminaires, 3500 K CCT, CRI $\ge 80$, 0–10 V dimming, occupancy sensors, daylight responsive controls, and whole-building interior lighting power density $\le 0.285\text{ W/sq ft}$.

2. **`design_basis.xlsx`** — Complete electrical design basis workbook containing 7 sheets:
   - **`Sections`**: Enumerates all 6 delivered Division 26 specification sections, their official titles, and their design basis / justification.
   - **`Feeders`**: Comprehensive feeder schedule for all 17 service and feeder runs from the one-line diagram and IFC coordination model (`BLDG4410-E_RevC.ifc`), establishing routed centerline length, number of parallel sets, copper conductor size, raceway trade size, voltage drop percentage, and percentage raceway fill. All general feeders satisfy $\le 3.0\%$ voltage drop and emergency system feeders satisfy $\le 2.0\%$ per IES-26 4.7.
   - **`ShortCircuit`**: Bus-by-bus short-circuit evaluation from utility transformer secondary through all 480 V and 208 V distribution buses using the SCB-01 per-unit method with current UP-4410 Rev 2 utility service data (1000 kVA, 480Y/277 V, $Z=5.75\%$, primary fault 250 MVA).
     - MSB: Available fault = 21.57 kA $\rightarrow$ Specified rating = 65 kA.
     - HM1, H2A: Available fault = 15.11 kA / 17.06 kA $\rightarrow$ Specified rating = 22 kA.
     - H1A, ATS-E, HE1, ATS-L: Available fault 20.40–21.36 kA $\rightarrow$ Specified rating = 65 kA.
     - 208 V buses (LP1A, LP2A, LC1, LE1): Available fault 5.74–10.87 kA $\rightarrow$ Specified ratings = 10 kA / 14 kA.
   - **`Photometric`**: Point-by-point zonal cavity calculations (PCB-01) for all 36 interior spaces in `BLDG4410-E_RevC.ifc` incorporating room geometry, LM-63 candela distributions (L1–L5), A-601 surface reflectances, and light loss factor ($\text{LLF} = 0.81$).
   - **`StepLoad`**: Ordered 5-step generator loading sequence per GSB-01:
     - Step 1: Emergency & egress lighting LE1 / ATS-L (15.0 kVA start, 4.3% voltage dip, 0.5 s recovery).
     - Step 2: Critical telecommunications / server LC1 (20.8 kVA start, 5.9% voltage dip, 0.6 s recovery).
     - Step 3: Mechanical ventilation AHU-1 VFD & exhaust fans HE1 (45.0 kVA start, 12.8% voltage dip, 1.1 s recovery).
     - Step 4: Mechanical ventilation AHU-2 VFD & heating pumps HE1 (45.0 kVA start, 12.8% voltage dip, 1.1 s recovery).
     - Step 5: Essential operations & convenience power LP2A partial (25.0 kVA start, 7.1% voltage dip, 0.7 s recovery).
     All steps strictly satisfy IES-26 transient limits ($\le 15\%$ voltage dip, $\le 2.0\text{ s}$ recovery).
   - **`Register`**: Audit trail of governing criteria across SOW, UFC 3-501-01, UFC 3-520-01, IES-26 Rev 4, OPR Rev B, and calculation basis memoranda.
   - **`Findings`**: Log of document and model discrepancies and their engineering resolutions, including:
     - Feeder LE1 raceway correction from modelled 1.25 in EMT (51.27% overfill) to 1.5 in EMT (37.67% fill).
     - Utility service transformer parameters corrected from superseded UP-4410 Rev 1 (750 kVA, 150 MVA) to UP-4410 Rev 2 / DD-03 (1000 kVA, 250 MVA).
     - Luminaire count and layout corrections for Open Office 102 (increased from defective 18 to 24 Type L1 fixtures to meet 30 maintained fc), Comms Room 116 (increased from 4 to 6 Type L5 fixtures to meet 30 fc), and Training Room 140 (optimized from 30 to 16 Type L1 fixtures to align with Room 240 and achieve whole-building LPD compliance $\le 0.285\text{ W/sq ft}$).