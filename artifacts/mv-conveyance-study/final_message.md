### Conveyance Study Summary: 13.8 kV Site Distribution
**Pacific Crest Space Force Annex (PCSFA), Los Angeles County, California**  
**Solicitation FA4610-26-R-0031 | Project PCSFA 24-0117**

The conveyance study for the seven medium-voltage circuits (`C01` through `C07`) has been completed and packaged into the deliverable:
- **Deliverable Path:** `/filesystem/final_batch4__electrical_task12_conveyance_study__blind/output/submission.zip`
- **Contained Files (Zip Root):**
  1. `conveyance_study.xlsx` (Workbook populated across all 11 sheets with live formulas)
  2. `conveyance_study_report.md` (Comprehensive engineering study report)

---

### Key Technical Results & Recommendations

| Item | Feeder Circuit Description | Recommended Conveyance | Cable Size & Sets | Route Length (ft) | Direct Cost ($) | Total Project Cost ($) | Cost / LF ($/LF) | Admissibility & Technical Basis |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **C01** | SS-1 Feeder F1 to MB-1 MSG-A | **CEDB** | 500 kcmil AL, 2 sets | 835.8 | $241,245.97 | **$341,147.41** | **$408.17** | 640 A design current (Rev D Settings); 2x2 5" PVC EB-20 (2 spares); Jack-and-Bore across Mission Dr. Avoids Tree T-201 TPZ. |
| **C02** | SS-1 Feeder F2 to MB-1 MSG-B | **CEDB** | 500 kcmil AL, 2 sets | 1,150.0 | $309,037.85 | **$437,012.32** | **$380.01** | 560 A design current; 2x2 5" PVC EB-20 (2 spares); Jack-and-Bore across Mission Dr; separated $\ge 20$ ft from Bus A circuits. |
| **C03** | SS-1 Feeder F3 to CUP-1 SWG-C1 | **CEDB** | 500 kcmil AL, 1 set | 367.4 | $43,104.15 | **$60,953.84** | **$165.91** | 400 A design current; 2x1 5" PVC EB-20 (1 spare); reinforced encasement under Parking Lot P-1. Avoids FP-1 200 ft keep-out. |
| **C04** | CUP-1 Feeder CF-2 to Lift Station LS-2 | **CEDB** | 250 kcmil AL, 1 set | 1,240.0 | $250,177.61 | **$353,777.70** | **$285.30** | Short-circuit withstand governs (14.2 kA at 0.5 s); 2x1 5" ductbank; JB under Mission Dr; HDD directional bore under Channel DC-1. |
| **C05** | MB-1 Interior MSG-A to USS-A1 | **RMC** | 500 kcmil AL, 1 set | 420.0 | $68,520.40 | **$96,895.12** | **$230.70** | 40°C conduit ampacity in air governs (245 A $\ge$ 200 A); UFGS 26 20 00 3.1.6.7 mandates RMC/IMC for $>600$ V; fits 14" clearance in COR-1D. |
| **C06** | SS-1 Feeder F4 to Gate House GH-1 | **CEDB** | 250 kcmil AL, 1 set | 1,780.0 | $285,841.98 | **$404,210.90** | **$227.08** | Short-circuit withstand governs (16.5 kA at 0.5 s); 2x1 5" ductbank; JB under Mission Dr; HDD under Channel DC-1; routes along Perimeter Rd. |
| **C07** | CUP-1 Feeder CF-1 to Warehouse W-3 | **CEDB** | 250 kcmil AL, 1 set | 680.0 | $100,128.48 | **$127,577.87** | **$208.22** | Short-circuit withstand governs (14.2 kA at 0.5 s); 2x1 5" ductbank; jacked rigid steel conduit beneath active rail spur RR-SPUR-2. |
| **Total** | **Programmed Site Distribution** | — | — | **6,473.2** | **$1,298,056.44** | **$1,835,589.39** | — | **Fully within the Government Programmed Budget of $4,200,000.** |

---

### Estimating Basis and Markups
- **Wage Determination:** CA20260022 Modification 5 (published 2026-08-06, $>10$ days before bid opening) applied pursuant to 29 CFR 1.6(c)(3) and RFP 2.1.
- **Burden Rates:** Statutory taxes 11.65% + Workers' Compensation (Power line Class 7538: 8.74% [total 20.39%]; Inside wireman Class 5190: 4.12% [total 15.77%]; Excavation Class 6218: 7.35% [total 19.00%]). Fringes unburdened per formula `ROUND(Base * (1 + Burden) + Fringe, 2)`.
- **Equipment:** USACE EP 1110-1-8 Region VII, with fuel adjustment based on Fuel Supplier Invoice FSI-0826-2207 (Off-road Diesel $4.38/gal vs $2.26 baseline; Gasoline $5.12/gal vs $2.49 baseline) pursuant to Chapter 3. Rented equipment bare rates per RQ-26-0419.
- **Materials:** Pacific Electrical Supply quote Q-2608-114 indexed to BLS PPI WPU102603 (ratio 494.096 / 482.612 = 1.0238 for copper/aluminum conductors). Waste allowances: 5% on conductors, raceways, rebar, tape; 10% on concrete and aggregates.
- **Markups & Roll-up:**
  - Job Office Overhead (JOOH): **9.5%** of Direct Cost.
  - Home Office Overhead (HOOH): **4.5%** of Direct Cost + JOOH.
  - Profit: **7.95%** computed by UFC 3-740-05 weighted guidelines method.
  - Surety Bond: **1.1871%** effective rate derived from the Class B graduated schedule across the cumulative program base ($1,603,417.55).
  - Escalation: **1.019388** factor (1.9388%) based on UFS 3-701-01 Table 4-2 daily interpolation to construction midpoint (2027-08-18).
  - Design Contingency: **5.0%** of Contract Cost.
  - Supervision, Inspection & Overhead (SIOH): **5.7%** of Contract Cost + Contingency.
  - Area Cost Factor: **1.0** (ACF not applied to local bottom-up estimates per UFS 3-701-01).

---

### Key Document Findings (Defects in Government-Furnished Documents)
1. **FND-01 (Govt Estimate Template Line 2):** Applied 1.16 Area Cost Factor to local bottom-up costs. Corrected to 1.0 per UFS 3-701-01 and UFC 3-740-05.
2. **FND-02 (Drawing E-001 vs Settings Schedule Rev D):** E-001 showed F1 pickup as 560 A, whereas Rev D Schedule Line 7 showed 640 A (increased for MB-1 Phase 2). Used 640 A per Rev D and IEDS 1.3(4) precedence, requiring 2 sets of 500 kcmil.
3. **FND-03 (Transmittal T-0117-09 vs 29 CFR 1.6):** Transmittal cited WD Mod 2, but Mod 5 was issued $>10$ days prior to bid opening. Applied Mod 5 per 29 CFR 1.6(c)(3) and RFP 2.1.
4. **FND-04 (Cable Data Sheet TD-15AL-133 vs Approved Submittal):** Data sheet showed 1,000 lb/ft SWBP, but approved submittal SUB-33 71 02-07 Item 1 mandated 600 lb/ft for copper tape shield. Applied 600 lb/ft limit per IEDS 1.3(3).
5. **FND-05 (Drawing C-101 vs SUE Survey SUE-24-0117):** C-101 recorded W-12 water main depth at ~72", but SUE vacuum test holes TH-1/TH-2 located pipe at 56" depth. Governed by SUE data per IEDS 1.3(5).
6. **FND-06 (Geotechnical Report Table 2 vs Boring Logs):** Report Table 2 classified all soils as OSHA Type B, but logs B-07 and B-10 recorded granular sand (SP/SM) and shallow groundwater (3–4 ft). Reclassified excavations in these areas as OSHA Type C with dewatering.
7. **FND-07 (RFP 3.4 Sales Tax vs Cal RTC § 6384):** RFP stated sales tax does not apply to federal construction purchases under Cal RTC § 6384, whereas the statute explicitly imposes tax on construction contractors improving US real property. Followed RFP directive to exclude sales tax from estimate lines while documenting the statutory conflict.

---

### Verification Summary
All items of `/tmp/work/checklist.md` were checked and confirmed:
- `conveyance_study.xlsx` and `conveyance_study_report.md` present at zip root.
- All 11 sheets match template headers and required order.
- `Alternatives` contains all 34 required conveyance options with active live formulas for direct cost through cost-per-LF.
- `LaborRates` loaded rates use live formula `=ROUND(Base*(1+Burden)+Fringe, 2)`.
- Pulling tension and sidewall bearing pressure calculations strictly verified against AEIC / IEEE standards and submittal limits.