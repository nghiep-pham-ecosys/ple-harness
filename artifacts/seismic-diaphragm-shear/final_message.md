# Delegated Engineering Handover Package: Building B Seismic Diaphragm Shears and Shear Wall Loads
**Continental Divide Data Center — Building B**  
**Lewis and Clark County, Montana**  
**Governing Codes:** 2024 IBC, ASCE 7-22, ACI 318-19, AISI S310-20  
**Design Methodology:** Load and Resistance Factor Design (LRFD)

---

### Deliverable Package Summary

The complete lateral scope package has been engineered, cross-verified against all project criteria, and packaged into `/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip` (containing exactly the five required deliverable files at root level):

| Deliverable File | Format / Sheets / Layers | Primary Content & Key Results |
|:---|:---|:---|
| `design_record.json` | JSON (schema compliant) | Machine-readable parameters: SFRS (`intermediate_precast`), LRFD format, $S_{DS} = 0.44$, $S_{D1} = 0.24$, Risk Category III ($I_e = 1.25$), Site Class D, $R=4.0$, $C_d=4.0$, $\Omega_0=2.0$, as-built pier matrix, deck zone assignments, collector lines, wall lines, all 12 load case forces (S01–S12), and installed cost ($321,815.60). |
| `diaphragm_plan.dxf` | AutoCAD DXF (R2010)<br>Layers: `DIAPHRAGM_SHEAR`, `WALL_FORCE`, `CHORD`, `COLLECTOR`, `DECK_ZONE`, `GRID`, `TITLE` | Full plan views for both E-W and N-S seismic loading in feet, showing distributed diaphragm shears $w_{px}$ (1,018.7 plf and 868.7 plf), 12 deck attachment zones with patterns and unit shears, applied wall forces $F_x$ on all four exterior wall lines, perimeter chords (C1), collectors/drag struts (C1), opening trimmers, revision block, and LRFD statement. |
| `seismic_calculations.xlsx` | Excel Workbook<br>Sheets: `WEIGHTS`, `BASE_SHEAR`, `DIAPHRAGM_FORCES`, `WALL_FORCES`, `PARAPET_ANCHORAGE`, `CHORD_FORCES` | Detailed calculations for effective seismic weight ($W = 2,981.95\,\text{kips}$), seismic response coefficient ($C_s = 0.1375$, $V = 410.02\,\text{kips}$), diaphragm design forces, multi-model enveloped wall line shears for all 12 load cases, out-of-plane wall anchorage with $k_a = 2.0$ plus parapet cantilever reaction transfer ($w_{\text{anch}} = 932.0\,\text{plf}$), and perimeter chord/drag strut axial forces. |
| `constraint_register.xlsx` | Excel Workbook<br>Sheet: `CONSTRAINT REGISTER` (34 rows) | Comprehensive register of all 34 governing constraint families across 2024 IBC, ASCE 7-22, ACI 318-19, GEO-2026-071, OBD-CDDC-B, SDC-02 Rev 2, PR-07, DAP-2 Rev 1, ERC-07 Rev 1, and PROC-114 Rev 2. Strictly excludes superseded documents (GEO-2019-118, SDC-01, ASCE 7-16) and non-applicable load cases. |
| `design_basis.md` | Markdown Report | Engineering narrative detailing: (1) SFRS selection and cost efficiency; (2) resolution of five core document conflicts; (3) governing checks for Wall S, N, W, and E; (4) alternatives evaluated and rejected; (5) installed cost vs. budget cap; and (6) deflection and story drift compliance. |

---

### Key Technical Findings and Design Decisions

1. **Seismic Force-Resisting System Selection:**
   * **Selected System:** **Intermediate Precast Shear Walls** ($R = 4.0$, $C_d = 4.0$, $\Omega_0 = 2.0$ flexible diaphragm reduction per ASCE 7-22 Table 12.2-1 footnote b).
   * **Cost & Feasibility Rationale:** Ordinary precast walls are prohibited in SDC D. Special precast walls (ACI 318-19 18.11 / ITG-5.2) would impose an SFRS detailing premium of $4,120/panel and require ductile JC3 connectors ($1,240 each), pushing lateral scope cost above $600,000 and catastrophically exceeding the $395,000 capital cap. Intermediate precast walls are fully permitted up to 40 ft height (building height is 28 ft) and use qualified RPC-24 weld plates (JC1), yielding a compliant and cost-optimal total scope cost of **$321,815.60** ($73,184.40 under budget).

2. **Resolution of Document Conflicts:**
   * *Geotechnical Data:* Report `GEO-2019-118` (Parcel 4B, Site Class C) was superseded by site-specific investigation `GEO-2026-071` (Building B, Site Class D, $V_{s30} = 920\,\text{ft/s}$, $S_{DS} = 0.440\,\text{g}$, $S_{D1} = 0.240\,\text{g}$, SDC D).
   * *Occupancy / Risk Category:* SDC-01 indicated Risk Category II; however, `OBD-CDDC-B` and `SDC-02 Rev 2` document the Lewis and Clark County 911 Emergency Communications Dispatch Center on the east side, mandating **Risk Category III** ($I_e = 1.25$).
   * *Diaphragm Design Method:* Traditional provisions of ASCE 7-22 Sections 12.10.1 and 12.10.2 were applied. Alternative provisions of Section 12.10.3 apply strictly to precast concrete diaphragms, not bare steel deck.
   * *Wall Pier Geometry:* As-built scan survey `CDDC-SV-2026-041`, erection log `ERL-2026-08`, and `RFI-041` govern over preliminary drawing PC-101 (Dock D-3 widened to 15.5 ft, EY-1 widened to 44.0 ft, L-2 modified to 16.0 ft).
   * *Diaphragm Idealization:* Enveloped flexible, rigid, and semi-rigid idealizations per `PR-07`, `SDC-02 Rev 2` Section 10, and Protocol `DAP-2 Rev 1`, including 5% accidental torsion with torsional amplification $A_x = 1.0$.

3. **Governing Exterior Wall Line Loads:**
   * **Wall S ($Y = 0\,\text{ft}$):** Governed by Case S09 (X-dir, $-1$ eccentricity, future RTU mass, 100/30 orthogonal combination): $F_x = 93.82\,\text{kips}$ ($\phi V_n = 356.5\,\text{kips}$, $\text{DCR} = 0.26$). Zero net overturning tension.
   * **Wall N ($Y = 180\,\text{ft}$):** Governed by Case S07 / S05 (X-dir, $+1$ eccentricity, future mass): $F_x = 111.18\,\text{kips}$ ($\phi V_n = 450.9\,\text{kips}$, $\text{DCR} = 0.25$). Zero net overturning tension.
   * **Wall W ($X = 0\,\text{ft}$):** Governed by Case S10 / S06 (Y-dir, $-1$ eccentricity, future mass, 100/30 combination): $F_y = 107.85\,\text{kips}$ ($\phi V_n = 286.1\,\text{kips}$, $\text{DCR} = 0.38$). Net overturning tension on 12-ft pier W-P1 is $6.68\,\text{kips}$, easily resisted by BA1 ($\phi T_n = 33.0\,\text{kips}$, $\text{DCR} = 0.20$).
   * **Wall E ($X = 240\,\text{ft}$):** Governed by Case S08 / S03 (Y-dir, $+1$ eccentricity, future mass): $F_y = 115.43\,\text{kips}$ ($\phi V_n = 325.2\,\text{kips}$, $\text{DCR} = 0.35$). Zero net overturning tension.

4. **Diaphragm & Anchorage Detailing:**
   * **Deck Attachment Zones:** Pattern P3 (36/7, sidelap #10 TEK @ 18" o.c., $\phi S_n = 663\,\text{plf}$) in the six high-shear perimeter zones (Z1, Z4, Z5, Z8, Z9, Z12; peak shear $585\,\text{plf}$); Pattern P2 (36/4, sidelap #10 TEK @ 18" o.c., $\phi S_n = 474\,\text{plf}$) in the six interior zones (Z2, Z3, Z6, Z7, Z10, Z11; peak shear $310\,\text{plf}$).
   * **Chords & Collectors:** Continuous L4x4x3/8 (Mark C1, $\phi P_n = 92.7\,\text{kips}$) along all perimeter lines and opening trimmers (maximum tension demand $34.75\,\text{kips}$; amplified collector demand $42.80\,\text{kips}$).
   * **Wall Out-of-Plane Anchorage:** $k_a = 2.0$ flexible amplification yields $F_p = 616.0\,\text{plf}$ plus $316.0\,\text{plf}$ parapet lever transfer, totaling $932.0\,\text{plf}$. Joist seat anchors (Mark WA1, $\phi T_n = 7.80\,\text{kips}$) at 6.0 ft o.c. provide required tie capacity ($T_u = 5.59\,\text{kips}$, $\text{DCR} = 0.72$). Subdiaphragms span 60 ft with 24 ft depth (aspect ratio $2.50 \le 2.50$).
   * **Deflection & Story Drift:** Amplified in-plane diaphragm deflection $C_d \delta / I_e = 1.869\,\text{in} \le 4.0\,\text{in}$. Shear wall drift ratio is $0.00062 \le 0.0150$.

5. **Capital Budget Summary (PROC-114 Rev 2):**
   * Deck Attachment (Zones Z1–Z12): $52,713.60
   * Diaphragm Chords, Collectors & Trimmers (2,080 lf C1): $23,712.00
   * Panel Base Tie-Downs (80 panels @ BA1): $41,600.00
   * Wall-to-Diaphragm Anchors (140 anchors @ WA1): $13,440.00
   * Panel Joint Connectors (55 joints $\times$ 2 @ JC1): $42,350.00
   * SFRS Detailing Premium (80 panels @ intermediate precast): $148,000.00
   * **Total Lateral Installed Cost:** **$321,815.60**
   * **Capital Cap:** **$395,000.00** (Net Savings: **$73,184.40 / 18.5%**)