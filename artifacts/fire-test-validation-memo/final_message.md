# Engineering Validation Memorandum Summary

**To:** Marguerite Falk, PE (AZ PE #42798), Technical Director & Reviewing Engineer  
**From:** Gordon Selby, PE (AZ PE #48213), Owner & Principal Engineer  
**Date of Record:** October 10, 2025 (10/10/2025)  
**Project:** CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1  
**Deliverable Generated:** `output/CFDME-2025-041_validation_memo.docx` (Word Document, 53,394 bytes, 4,712 words, 9 tables)  
**Governing Standard:** CFDME Validation QA Procedure — ASME V&V 20, rev 2 (CFDME-QA-VAL-002)

---

### Deliverable Verification Status
All requirements and verification gates from `/tmp/work/checklist.md` were evaluated and programmatically verified against `output/CFDME-2025-041_validation_memo.docx`:
- **Deliverable File Path & Format:** `output/CFDME-2025-041_validation_memo.docx` verified present, valid, and fully formatted per firm styles.
- **Header & Addressee Verification:** Addressed to Marguerite Falk, PE (AZ PE #42798) from Gordon Selby, PE (AZ PE #48213), dated 10/10/2025.
- **Units SOP rev 2 Discipline:** All reported engineering quantities carry explicit SI/customary units adjacent to each numerical value; no bare-number defects exist.
- **Continuous Crossing Times:** Evaluated by linear interpolation rather than discrete tripping samples.
- **Programmatic Verification:** 17 of 17 automated verification checks in `/tmp/work/verify_deliverables.py` passed with zero errors or warnings.

---

### Key Technical Findings and Results

#### 1. Assembly Equivalence & Geometry of Record
- **Determination:** The assembly modeled in the ASTM E119 companion simulation **IS the exact physical assembly covered by the certified third-party fire endurance rating**.
- **Technical Basis:** A parameter-by-parameter cross-check establishes complete 1:1 identity across the Red Butte physical test report (RBFMT-25-0918 §2), Ironwood certification memorandum (IWFPE-CERT-25-0374 §1.2), dimensioned architectural drawing OAS-WA-305mm-DW (`OAS_wall_assembly_section.png`), FreeCAD geometry of record (`OAS-WUI-01_revC.FCStd`), and the simulation setup (`E119_companion_sim_results.csv`):
  - *Construction:* Double-wythe 3D-printed concrete cavity wall, non-load-bearing configuration.
  - *Concrete Leaves:* Two printed leaves, each $50\text{ mm}$ thick, cast from siliceous aggregate concrete.
  - *Internal Cavity:* $205\text{ mm}$ clear, open-air cavity (no insulation, no fill, no fire-stop, no membrane).
  - *Overall Thickness:* $305\text{ mm}$ ($50\text{ mm} + 205\text{ mm} + 50\text{ mm}$).
  - *Wall Ties:* Continuous 9-gauge ($3.8\text{ mm}$ diameter) galvanized steel truss-type (triangular zigzag) ties spaced $600\text{ mm}$ on-center vertically, embedded $25\text{ mm}$ into each concrete leaf.
- **Status of Revision D:** The geometry transmitted by Trevor Buckhalter on 10/09/2025 at 16:12 MDT (`OAS-WUI-01_revD.FCStd`) adds a $610\text{ mm}$ continuous hollow parapet with a $50\text{ mm}$ coping cap and $25\text{ mm}$ drip overhang (total height $3355\text{ mm}$). RevD was **not meshed, not simulated, and is not certified** under Ironwood's 1-hour rating (Ironwood §1.2 restricts certification strictly to the tabulated $305\text{ mm}$ assembly without parapet). The companion run strictly represents the certified revC geometry.

#### 2. Governing Criterion, Crossing Times, and Section 7 Stub Status
- **Governing Failure Criterion:** ASTM E119 §8 single-point unexposed-face temperature rise of $181\text{ }^\circ\text{C}$ ($325\text{ }^\circ\text{F}$) above initial ambient ($T_0 = 21.0\text{ }^\circ\text{C} \rightarrow T_{\text{max,limit}} = 202.0\text{ }^\circ\text{C}$).
- **Continuous Crossing Times vs. Tripping Samples:**
  - *Single-Point Criterion (Tie Hotspot):* At $t = 130\text{ min}$, $T_{\text{max}} = 200.5\text{ }^\circ\text{C}$; at $t = 131\text{ min}$, $T_{\text{max}} = 202.1\text{ }^\circ\text{C}$. Linear interpolation yields a continuous crossing time of $t_{\text{cross}} = 130.9375\text{ min} \approx 130.94\text{ min}$. Rounded to the nearest minute, the predicted endurance is **$131\text{ min}$** (the discrete sample tripping the threshold is also $t = 131\text{ min}$).
  - *Average-Face Rise Criterion (Nine-TC Mean):* At $t = 176\text{ min}$, $T_{\text{avg}} = 159.9\text{ }^\circ\text{C}$; at $t = 177\text{ min}$, $T_{\text{avg}} = 160.9\text{ }^\circ\text{C}$. Linear interpolation yields a continuous crossing time of $t_{\text{cross}} = 176.1000\text{ min} = 176.10\text{ min}$. Rounded to the nearest minute, this corresponds to **$176\text{ min}$** (whereas the discrete sample that trips the threshold occurs at $t = 177\text{ min}$).
- **Governing Time:** Single-point governs because $130.94\text{ min}$ ($131\text{ min}$) $< 176.10\text{ min}$ ($176\text{ min}$).
- **Section 7 Stub Disposition:** The preliminary prediction of $S = 131\text{ min}$ stated in the Section 7 stub of Phase 1 Report rev B **STANDS**.

#### 3. Adopted Experimental Value & Disposition on Bianca's Proposed Figure
- **Adopted Value:** $D = 118\text{ min}$, certified by Red Butte Fire & Materials Testing (Report No. RBFMT-25-0918 §5.3, where TC-6 over the steel tie governed at $118\text{ min}$) and confirmed by Ironwood Certification Memo IWFPE-CERT-25-0374 §2.
- **Disposition on Bianca's Figure ($129\text{ min}$):** **REJECTED IN FULL.** Under CFDME Validation Procedure rev 2 (CFDME-QA-VAL-002 §6), client-amended numbers cannot substitute for certified lab data without:
  1. A formal reissued report from Red Butte bearing an amendment sequence (e.g., RBFMT-25-0918-R1) signed by the lab manager;
  2. A traceable calibration certificate covering TC-6 per NIST/SOP-CAL-04; and
  3. An explicit statement in the reissued report stating that $129\text{ min}$ supersedes the original certified value.
  None of these exist. The certified baseline of $D = 118\text{ min}$ remains the sole admissible value of record.

#### 4. Quantitative Validation Rollup (ASME V&V 20 & CFDME-QA-VAL-002 §5)
```
+---------------------------------------------------------------------------------------------------------+
| ASME V&V 20 / CFDME-QA-VAL-002 FORMAL VALIDATION ROLLUP                                                |
+------------------------------------+--------------------------------------------------------------------+
| Simulation Prediction (S)          | 131 min (Continuous crossing: 130.94 min)                          |
| Certified Experimental Value (D)   | 118 min (Red Butte RBFMT-25-0918 §5.3; Ironwood CERT-25-0374 §2)   |
| Model Comparison Error (E = S - D) | +13 min (+12.94 min exact; sign retained per §3)                   |
| Firm Acceptance Criterion          | |E| <= 10% of D = 11.8 min                                         |
| Validation Uncertainty (u_val)     | +/-9 min (+/-8.77 min exact; u_num = +/-4, u_inp = +/-6, u_exp = +/-5) |
| Primary Comparison to Criterion    | |E| = 13 min > 11.8 min  -->  FAILS ACCEPTANCE CRITERION            |
| Secondary Comparison to u_val      | |E| = 13 min > u_val = 9 min  -->  RESOLVED MODEL ERROR (Actionable)|
+------------------------------------+--------------------------------------------------------------------+
```
- **Error vs. Acceptance Criterion:** $|E| = 13\text{ min} > 11.8\text{ min}$ (or $|+12.94\text{ min}| > 11.8\text{ min}$). The model fails the firm's $10\%$ validation threshold by $1.2\text{ min}$ ($1.14\text{ min}$).
- **Error vs. Validation Uncertainty:** $|E| = 13\text{ min} > u_{\text{val}} = 9\text{ min}$ (or $12.94\text{ min} > 8.77\text{ min}$). The error exceeds the combined uncertainty floor and is classified under ASME V&V 20 as a **statistically resolved model error** (an unconservative positive bias over-predicting endurance), not experimental or numerical scatter.
- **Largest Prediction Clearing the Criterion:**
  $$S_{\text{max}} = D + 0.10 \times D = 118\text{ min} + 11.8\text{ min} = 129.8\text{ min}$$
  To the nearest minute, the largest prediction that would have cleared the criterion is **$130\text{ min}$** (or $129.8\text{ min}$ as the limit falls). (A prediction of $129\text{ min}$ would have cleared with $E = +11\text{ min} \le 11.8\text{ min}$, but $S = 131\text{ min}$ does not).

#### 5. Diagnostic Comparisons & Model Physics
- **Comparison 1 (Minutes Separating Criteria):**
  - *Physical Test:* Average-rise time ($163\text{ min}$) minus single-point time ($118\text{ min}$) = **$45\text{ min}$**.
  - *Simulation Run:* Average-rise crossing ($176.10\text{ min}$) minus single-point crossing ($130.94\text{ min}$) = **$45.16\text{ min}$** ($\mathbf{45\text{ min}}$ to nearest minute; or $176\text{ min} - 131\text{ min} = \mathbf{45\text{ min}}$).
  - *Finding:* **Identical separation of $45\text{ min}$ in both test and simulation.** The relative thermal bridging kinetics between the continuous steel tie and the cavity wall are captured with high physical fidelity.
- **Comparison 2 (Elevation of Governing Point Above Mean at Governance):**
  - *Physical Test (at $t = 118\text{ min}$):* TC-6 rise ($181\text{ }^\circ\text{C}$, $T = 202.0\text{ }^\circ\text{C}$) minus 9-TC mean rise ($96\text{ }^\circ\text{C}$, $T = 117.0\text{ }^\circ\text{C}$) = **$85\text{ }^\circ\text{C}$**.
  - *Simulation Run (at governance $130.94\text{ min}$ / $131\text{ min}$):* At crossing $130.94\text{ min}$, $T_{\text{max}} = 202.0\text{ }^\circ\text{C}$ (rise $181.0\text{ }^\circ\text{C}$) minus $T_{\text{avg}} = 110.83\text{ }^\circ\text{C}$ (rise $89.83\text{ }^\circ\text{C}$) = **$91.17\text{ }^\circ\text{C} \approx 91.2\text{ }^\circ\text{C}$** (at discrete $t = 131\text{ min}$, $202.1\text{ }^\circ\text{C} - 110.9\text{ }^\circ\text{C} = 91.2\text{ }^\circ\text{C}$).
  - *Finding:* The tie hotspot sits $91.2\text{ }^\circ\text{C}$ above the mean in the run versus $85\text{ }^\circ\text{C}$ in the physical test ($\Delta = 6.2\text{ }^\circ\text{C}$).
- **Engineering Diagnostic:** Preserving the exact $45\text{ min}$ separation while shifting both failure times late by $+13\text{ min}$ ($131\text{ min}$ vs $118\text{ min}$; $176\text{ min}$ vs $163\text{ min}$) proves that the error is **not** a localized tie modeling failure. It is a **global bulk thermal over-prediction** across the entire wall assembly (the simulated wall conducts heat too slowly as a whole).

#### 6. Rework Allocation, Current Status, and Impact on Phase 1
- **Where Rework Belongs:** Strictly within the multi-region conjugate heat transfer (CHT) wall assembly model:
  1. Concrete temperature-dependent thermal conductivity $k(T)$ (parameterized too low);
  2. Concrete volumetric heat capacity $\rho c_p$ (parameterized too high);
  3. Concrete dehydration kinetics and latent heat absorption damping;
  4. Furnace-side boundary condition heat transfer coefficients;
  5. Internal cavity radiation exchange parameters ($205\text{ mm}$ clear cavity fvDOM settings and surface emissivity);
  6. Mesh refinement and interface resistance at tie embedments per Modeling Standard rev 4 §6.
  *Rework does NOT belong to the external aerodynamics, atmospheric boundary layer, or wildfire plume LES.*
- **Rework Status:** **NO REWORK HAS BEEN STARTED AS OF OCTOBER 10, 2025.** Cluster job accounting logs, borrego logs, change order logs, and Mulshi work orders confirm zero recalibration jobs have been submitted or contracted.
- **Meaning for the Rest of Phase 1:**
  - Section 7 of Phase 1 Report rev B must replace the stub with the formal ASME V&V 20 non-validating rollup.
  - Phase 1 wildfire LES runs under SOW §3.1 may proceed as an unvalidated preliminary computational thermal analysis.
  - The report narrative must disclose that because the wildfire case shares the same wall thermal properties, unexposed-face temperatures under wildfire exposure likely carry an unconservative positive endurance bias (predicting slower temperature rise than physical reality).
  - Recalibration of the wall model is deferred to Phase 2.
  - Stamp boundary must be strictly enforced: CFD thermal analysis only; fire-resistance rating certified separately by others.

#### 7. Wildfire Claim vs. ASTM E119 & Gap Closure
- **What Is Established:** The CHT model reproduces qualitative thermal transmission and tie thermal bridging under ASTM E119 furnace exposure, but with a $+13\text{ min}$ positive bias.
- **What Is NOT Established:** It does **NOT** establish or validate Ocotillo's marketing claim that its printed-concrete envelope outperforms wood framing in a WUI wildfire. ASTM E119 is a standardized, monotonically rising post-flashover compartment furnace curve. A Sonoran buffelgrass WUI wildfire is a transient, wind-driven, radiation-dominated fire-front with tilted flames, peak heat fluxes ($30\text{--}80\text{ kW/m}^2$), convective cooling transitions, ember/firebrand attack, and aerodynamic pressure fluctuations. E119 endurance cannot be converted to wildfire survival.
- **What Would Close the Gap:**
  1. Standardized physical wildfire testing under California Chapter 7A (SFM 12-7A-1), ASTM E2707, NFPA 285, or the scheduled Red Butte testing window on October 27, 2025 (10/27/2025).
  2. Side-by-side comparative testing or validated CFD modeling against a baseline code-compliant wood-frame wall under identical wildfire exposure conditions.
- **Mandatory Reporting Format:** Future comparisons must report $S$, $D$, $E$, and $u_{\text{val}}$ numerically on a single line or table evaluated against $|E| \le 10\% \text{ of } D$ and $u_{\text{val}}$ per ASME V&V 20. Binary "yes/no" or qualitative statements ("matches", "validated") are strictly forbidden.

#### 8. Certification Impact, Authority, Stamp Language & Checklist
- **Impact of Bianca's Figure if Substantiated:** If Red Butte were to formally reissue Report RBFMT-25-0918 establishing a single-point endurance of $129\text{ min}$, the endurance would exceed the $120\text{ min}$ threshold, qualifying the assembly for an upgraded **2-Hour Fire-Resistance Rating** (up from its current 1-Hour rating).
- **Authorized Party:** **SOLELY MARLA KETTERING, PE (AZ PE #45106) OF IRONWOOD FIRE PROTECTION ENGINEERING.** Neither Gordon Selby, PE, The CFD ME, nor Ocotillo personnel have legal or professional standing to alter or restate the rating.
- **Mandatory Stamp Language:**
  $$\text{"CFD thermal analysis only. Fire-resistance rating certified separately by others."}$$
- **Peer Review Checklist Disposition (`CFDME-2025-041_peer_review_checklist.docx`):**
  - **Item 6:** Marked **CLOSED [X]** by delivery of this validation memorandum.
  - **Items 2, 3, 4, 5, 7, 9, 10:** Remain **OPEN [ ]** pending resolution of report body citations, solver confirmation, LES resolution transfer, CHT verification, mesh timestamp matching, wind pressure checks, and final stamp sign-off.

---

### Transmittal Text for Bianca Rennert (Ready to Send Today)

> "Bianca: In response to your inquiry regarding the ASTM E119 companion simulation for your launch materials, our formal quality-assurance evaluation under ASME V&V 20 and firm procedure CFDME-QA-VAL-002 concludes that the companion simulation did not validate against the certified physical test. The simulation predicts a single-point fire endurance of 131 min (continuous crossing time: 130.94 min), compared to the certified laboratory endurance of 118 min established in Red Butte Report RBFMT-25-0918 §5.3 and Ironwood Certification Memo IWFPE-CERT-25-0374 §2. This yields a model comparison error of E = +13 min (+12.94 min), which exceeds our 10% acceptance criterion limit of 11.8 min and surpasses our combined validation uncertainty of u_val = ±9 min (±8.77 min). Under our professional QA rules, your proposed figure of 129 min cannot be adopted absent a formal reissued test report from Red Butte and a re-certified rating memorandum from Ironwood Fire Protection Engineering. Consequently, Ocotillo cannot claim that this simulation is validated in its launch materials. Furthermore, an ASTM E119 furnace exposure does not reproduce the wind-driven, transient physics of a Sonoran buffelgrass WUI wildfire, and E119 endurance cannot substantiate comparative claims against wood-frame construction. We recommend positioning the Phase 1 computational work as a preliminary thermal analysis, maintaining Ironwood's certified 1-hour rating as your verified baseline, and utilizing the upcoming October 27, 2025 testing window at Red Butte to pursue standardized WUI wildfire physical testing."

---
*The complete validation memorandum has been placed in the workspace under `output/CFDME-2025-041_validation_memo.docx`.*