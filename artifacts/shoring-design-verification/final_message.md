### Summary of Deliverables

The verification review of Package A Register Item 048 has been completed against the full project record, logged site groundwater conditions, and subsurface exploration data. The resulting formal verification memorandum has been prepared on the project memorandum form (preserving all original template formatting, fonts, headings, and signature blocks) and saved to:
* **Deliverable Path:** `/filesystem/Thelbridge_Verification_Memo_Item048_BlockB.docx`
* **Synchronized Register:** `/filesystem/Birchwood/PackageA/00_Program/Thelbridge_Verification_Register_PkgA.xlsx` (Row 50 updated to reflect the official response, date `07/20/2026`, reviewer `A. Vance (Thelbridge)`, and status `Open`).

---

### Key Technical Findings and Engineering Working

#### 1. Purpose and Register Governance
* **Item Addressed:** Item 048 on the Package A Review Comment and Verification Register, due on **07/20/2026**.
* **Governance Gate:** The Block B plant-room deep excavation planned for **08/10/2026** is governed by a mandatory hold and cannot proceed until Item 048 is formally verified and closed.
* **Review Assignment:** Undertaken directly by **A. Vance, PE**, Thelbridge Lead Verification Engineer / Owner's Representative, addressed to **Rachel Marlbeck** (Capital Projects Director, Thornbury State University).
* **Submittal Context:** Kesterline Engineering, PC originally submitted Submittal 31-SH-B Rev. 1 (sealed 06/11/2026 by Byron A. Halvard, PE), which assumed an unwatered / "dry excavation" based on Dewatering Submittal 31-DW-A. Because 31-DW-A explicitly excluded Block B and the confined aquifer, Kesterline supplemented Rev. 1 with Rev. 2 under transmittal letter **KE-L-2026-0713** (dated 07/13/2026), proposing active depressurization of the confined aquifer down to El. 726.5 ft via four relief wells (RW-B1 to RW-B4).

#### 2. Basis of Review Applied
The evaluation was conducted against:
* **Codes and Standards:** 2024 Ohio Building Code (OBC / IBC 2021) §§1803, 1804, 1805, 1810; ASCE/SEI 7-16 Chapter 2; AISC 360-16; ACI 318-19; FHWA-IF-99-015 (GEC No. 4, Ground Anchors).
* **Project Specifications:** Section 31 20 00 Rev. 3 (Earth Moving, §1.4, §3.4, and §3.6 limiting total settlement to $\le 1.0\text{ in}$ and differential settlement to $\le 0.5\text{ in}$ or angular distortion $\le 1/500$); Section 31 50 00 (Excavation Support and Protection, requiring minimum $\text{FS} \ge 1.50$ for base heave, sliding, overturning, and toe stability); Section 31 62 16 (Driven Piles, requiring accounting for downdrag).
* **Calloway Braddock Design Basis Memorandum (CB-DBM-001 Rev. 2):** §5.3 (lateral earth pressure with $K_0 = 0.50$, hydrostatic water table below El. 742.0 ft, 250 psf uniform surcharge); §6.2 (counteracting dead load factored at $0.9D$, minimum $\text{FS} \ge 1.50$).
* **Kelbrook Geotechnical Investigation Report (KGI-2024-0417 Rev. 2):** Stratigraphy, consolidation parameters (Table 5-1: $C_c = 0.28, C_r = 0.045, e_0 = 0.92, \sigma'_0 = 1,850\text{ psf}, \sigma'_p = 1,900\text{ psf}$), 19 rounds of piezometer monitoring (Appendix A), base heave warnings (§9.4), and mandatory aquitard preservation/Ohio EPA NPDES permitting directives (§9.6).

---

### Detailed Findings with Quantitative Working

1. **Groundwater Regimes & Unpermitted Dewatering (KE-L-2026-0713 §R2.1):**
   * Piezometric monitoring confirms two independent regimes separated by the 18-ft thick low-permeability CL clay aquitard (El. 738.0 to 720.0 ft):
     * *Shallow phreatic surface:* El. 741.6 to 742.4 ft (design water table El. 742.0 ft).
     * *Confined artesian aquifer:* El. 737.7 to 738.3 ft (design piezometric head El. 738.0 ft), exerting 18.0 ft of artesian head above the aquifer top (El. 720.0 ft) and 12.0 ft above the plant-room subgrade (El. 726.0 ft).
   * Kesterline's proposal to actively pump the confined aquifer down by 11.5 ft (to El. 726.5 ft) is unsupported by an approved contractor dewatering submittal, hydrogeologic pumping test, regional settlement model, or an Ohio EPA NPDES effluent discharge permit (mandated by GIR §9.6).

2. **Base Heave Stability & Blow-Out Failure (KE-L-2026-0713 §R2.2):**
   * *Geometry & Dead Weight:* Subgrade El. 726.0 ft; top of aquifer El. 720.0 ft; residual clay plug thickness $t = 6.0\text{ ft}$. Downward saturated plug weight $W = 6.0 \times 120 = 720.0\text{ psf}$; factored resisting load per DBM §6.2 ($0.9D$) is $0.9W = 648.0\text{ psf}$.
   * *Controlled Head (Pumping Active to El. 726.5 ft):* $u_{\text{pumped}} = (726.5 - 720.0) \times 62.4 = 405.6\text{ psf}$. Factored $\text{FS}_{\text{heave}} = 648.0 / 405.6 = 1.60 \ge 1.50$ (nominally acceptable under active pumping only).
   * *Ambient / Unpumped Condition (Pump Failure / Power Outage):* Under ambient head El. 738.0 ft, $u_{\text{ambient}} = (738.0 - 720.0) \times 62.4 = 1,123.2\text{ psf}$.
     $$\text{FS}_{\text{ambient, factored}} = \frac{648.0}{1,123.2} = \mathbf{0.577} \ll 1.0 \quad (\text{Unfactored } \text{FS} = 0.641)$$
     $$\text{Net Uplift Blow-out Pressure} = 1,123.2 - 720.0 = +\mathbf{403.2\text{ psf (unfactored)}} \quad / \quad +\mathbf{475.2\text{ psf (factored)}}$$
   * *Conclusion:* The base has zero passive reserve. Any loss of pumping power triggers an immediate, catastrophic artesian blowout and excavation flooding. Rev. 2 specifies no backup generator, no dual redundancy, and no fail-safe relief valves.

3. **Hydraulic Breach of Clay Aquitard (KE-L-2026-0713 §R2.4):**
   * Sheet-pile embedment $D = 6.5\text{ ft}$ places the tip at **El. 719.5 ft**. The top of the confined aquifer is **El. 720.0 ft**.
   * The sheet-pile toes penetrate **0.5 ft into the artesian sand and gravel aquifer**, directly breaching the aquitard in violation of GIR §9.6. Under 18.5 ft of artesian head (El. 738.0 to 719.5 ft), high-pressure groundwater will exploit sheet interlocks and driving shears, causing severe piping, sand boils, and ground loss.

4. **Toe Embedment Failure & Erroneous Soil Strength (KE-L-2026-0713 §R2.4):**
   * Kesterline used $p_n = 4s_u - \sigma_{v0}$ with $\sigma_{v0} = 250 + 12(118) + 12(120) = 3,106\text{ psf}$ and assumed $s_u = 1,400\text{ psf}$ ($p_n = 2,494\text{ psf}, P_p = 16,211\text{ lb/ft}, M_R = 368,800\text{ ft-lb/ft}, \text{FS} = 1.55$).
   * *Factual Error:* GIR KGI-2024-0417 Rev. 2 §6.3 establishes the site-logged undrained shear strength of Stratum 2 CL clay as **$s_u = 900\text{ to }1,100\text{ psf}$ (mean $1,000\text{ psf}$)**.
   * *Recalculation with Logged Site Values:*
     * At mean $s_u = 1,000\text{ psf}$: $p_n = 4(1,000) - 3,106 = 894\text{ psf}$; $P_p = 5,811\text{ lb/ft}$; $M_R = 132,200\text{ ft-lb/ft}$.
       $$\mathbf{\text{FS}_{\text{toe}} = \frac{132,200}{237,293} = 0.557 \ll 1.50 \quad (\text{Deficient by } 63\%)}$$
     * At lower bound $s_u = 900\text{ psf}$: $p_n = 494\text{ psf}$; $P_p = 3,211\text{ lb/ft}$; $M_R = 73,050\text{ ft-lb/ft}$; $\mathbf{\text{FS}_{\text{toe}} = 0.308 \ll 1.50}$ (Deficient by 79%).
     * At upper bound $s_u = 1,100\text{ psf}$: $p_n = 1,294\text{ psf}$; $P_p = 8,411\text{ lb/ft}$; $M_R = 191,350\text{ ft-lb/ft}$; $\mathbf{\text{FS}_{\text{toe}} = 0.806 \ll 1.50}$ (Deficient by 46%).
   * *Conclusion:* The wall has negative rotational stability and will suffer immediate rotational toe kick-out.

5. **Tieback Anchor Deficiencies & Pile Clash (KE-L-2026-0713 §R2.5):**
   * *Underestimated Tension:* True horizontal anchor demand rises to $T_h = 19,610 - (5,811/1.5) = 15,736\text{ lb/ft}$. True design tension is $T_{\text{design}} = (15,736 \times 6.0) / \cos(20^\circ) = \mathbf{100.5\text{ kips}}$ (79% above Kesterline's 56.2 kip load).
   * *Bond Zone in Clay:* Tiebacks (free length 25 ft, bond length 24 ft at $20^\circ$) place the entire 24-ft bond zone between El. 736.95 and El. 728.74 ft—**100% inside the soft-to-medium CL clay aquitard**.
   * *Invalid Bond Stress:* Kesterline applied $\tau_{\text{bond}} = 20\text{ psi}$ (FHWA sand table). For normally consolidated clay, FHWA Table 6 and adhesion mechanics ($\alpha s_u$) limit ultimate bond to 5–10 psi (typically 8 psi = 1,152 psf).
     $$Q_{\text{ult}} = \pi (0.5)(24)(1,152) = 43.4\text{ kips} \implies \mathbf{\text{FS} = \frac{43.4}{56.2} = 0.77 < 1.0} \quad (\mathbf{\text{FS} = 0.43} \text{ against true } 100.5\text{k demand})$$
   * *Physical Pile Clash:* Tiebacks reach 46.0 ft horizontally behind the shoring line at 6-ft spacing, directly colliding with the **48 closed-end 16-in OD steel pipe piles** driven under Block B in November 2025.

---

### What the Excavation Would Do to Permanent Work Already Built at Block B

Block B permanent work already in place includes: 48 driven pipe piles (16-in OD, 62 ft long, driven 11/2025); reinforced pile caps (cast 12/2025); continuous 3.0-ft thick basement mat (cast 01/12/2026 across Blocks A/B); exterior basement walls (cast 03/2026); and Level-2 podium framing (cast 05–06/2026). The proposed shoring and dewatering would inflict compounding, irreversible damage across four mechanisms:
1. **Clay Consolidation Settlement:** Pumping down the confined aquifer by 11.5 ft reduces pore pressure by 717.6 psf (average $\Delta\sigma' \approx 359\text{ psf}$). Because the clay is normally consolidated ($C_c = 0.28, e_0 = 0.92$, preconsolidation margin only $\approx 50\text{ psf}$), virgin consolidation generates **1.9 to 2.1 inches of settlement**. This exceeds the Spec 31 20 00 §3.6 total settlement limit (1.0 in) by 100% and generates severe differential settlement bowls exceeding the 0.5-inch limit.
2. **Induced Downdrag (Negative Skin Friction) on Existing Piles:** In calculation CB-GEO-004 Rev. 0, the SEOR erroneously included 85 kips of positive shaft friction (10 kips fill + 75 kips clay) in pile capacity. Clay consolidation converts this into an active downward drag load of **$Q_{\text{dd}} \approx 85\text{ to }110\text{ kips per pile}$**.
   * Resisting capacity drops to end bearing + lower sand: $Q_{\text{ult,resisting}} = 260 + 135 = 395\text{ kips}$.
   * Total axial downward load surges from 180 kips service load to $180 + 85 = 265\text{ kips}$ (up to 290 kips).
   * Actual safety factor plunges to **$\text{FS} = 395 / 265 = 1.49$**, violating the OBC §1810 mandatory minimum of **2.0**.
   * Net allowable capacity available for building loads drops to $(395/2.0) - 85 = 112.5\text{ kips}$ vs. 180 kips demand—**an overstress of 60%**, threatening structural plunging of Block B.
3. **Basement Mat and Wall Distress:** Subgrade El. 726.0 ft is 5.5 ft below the underside of the existing 3.0-ft mat (El. 731.5 ft). Loss of lateral soil support, shoring deflection, and differential settlement will cause angular distortion $> 1/500$, inducing severe flexural cracking in the mat and shear cracking in perimeter walls.
4. **Waterproofing Rupture & Flooding:** Differential mat movements will tear the Ordvale Aquastop HD bentonite sheet membrane and rupture waterstops across construction joints B-2, F-2, and K-5 (Sheet A-501), allowing high-pressure groundwater (head at El. 742.0 ft, 7.5 ft above the mat) to flood the finished basement.

---

### Categorization of Design Checks (Carry Forward vs. Reject)

* **Checks That CANNOT Be Carried Forward (Rejected):**
  1. *Rev. 2 §R2.1 (Groundwater Control Basis & Relief Wells):* Unpermitted; lacks contractor dewatering submittal, pump test data, and Ohio EPA NPDES permit.
  2. *Rev. 2 §R2.2 (Base Heave Stability Verification):* Fails under ambient head ($\text{FS} = 0.58 \ll 1.0$); lacks backup mechanical/electrical redundancy.
  3. *Rev. 2 §R2.4 (Sheet-Pile Toe Embedment Check):* Fails under site-logged $s_u = 900\text{–}1,100\text{ psf}$ ($\text{FS} = 0.31\text{–}0.81 \ll 1.50$); breaches confined aquifer at El. 719.5 ft.
  4. *Rev. 2 §R2.5 (Tieback Ground Anchor Design):* Anchor demand underestimated by 79%; bond stress 20 psi invalid in clay ($\text{FS} = 0.43$); physically clashes with 48 driven pipe piles.
  5. *Rev. 2 §R2.7 (Wall Deflection & Monitoring Triggers):* Deflection (1.3 in) relies on unachieved toe/anchor stiffness; triggers omit settlement monitoring of permanent structures.
  6. *Rev. 1 §8 (Global Overturning & Sliding Checks):* Based on obsolete dry excavation and ignores hydrostatic thrust.
  7. *Rev. 1 §§12, 13 (Construction Sequence & Monitoring Notes):* References inapplicable Submittal 31-DW-A; lacks backup power and required hold points.
* **Checks That CAN Be Carried Forward (Conditionally Acceptable / Valid Reference):**
  1. *Rev. 1 §§4.1, 4.2 (Surface Surcharge & Equipment Loads):* Uniform surcharge $q = 250\text{ psf}$ conforms to DBM §5.3 and GIR §3.2.
  2. *Rev. 2 §R2.3 (Layered Earth & Hydrostatic Driving Pressures):* Total driving loads ($P_{\text{total}} = 19,610\text{ lb/ft}, M_D = 237,293\text{ ft-lb/ft}$) correctly incorporate El. 742.0 ft GWT and layered soil stratigraphy above subgrade.
  3. *Rev. 2 §R2.6 (Sheet-Pile Structural Bending Capacity):* PZ-35 Grade 50 section has $S_x = 48.5\text{ in}^3/\text{ft}, M_{\text{allow}} = 121\text{ kip-ft/ft}$. Structurally adequate for $M_{\text{max}} = 62.4\text{ kip-ft/ft}$ ($\text{FS} = 1.94$), contingent upon re-engineered bracing.
  4. *Rev. 1 §§11.3, 11.4 (Waler & Bearing Plate Details):* Structural detailing principles remain sound, subject to re-checking member sizes under updated anchor/strut loads.

---

### Prerequisites Before Excavation Can Start & Responsible Parties

| Responsible Party | Required Deliverable / Action | Governing Standard | Mandatory Content & Acceptance Criteria |
| :--- | :--- | :--- | :--- |
| **Kesterline Engineering, PC** *(Delegated Shoring Designer)* | **Submittal 31-SH-B Rev. 3** (Support of Excavation Resubmittal, sealed by Ohio PE) | Spec 31 50 00; OBC §1804; DBM §6.2; GIR §6.3, §9.6 | 1. Adopt site $s_u = 900\text{–}1,100\text{ psf}$.<br>2. Terminate sheet toes strictly above El. 720.0 ft to preserve aquitard.<br>3. Replace tiebacks with internal bracing/rakers or redesign tiebacks clear of piles.<br>4. Prove global stability $\text{FS} \ge 1.50$. |
| **Rowan Bay Constructors, Inc.** *(General Contractor)* | **Submittal 31-DW-B** (Block B Dewatering Plan, sealed by Ohio PE) & **Ohio EPA NPDES Permit** | Spec 31 20 00; Spec 31 50 00; GIR §9.6; OAC 3745-38 | 1. Hydrogeologic pumping model and pump test data.<br>2. 100% pump redundancy, auto transfer switch, on-site generator.<br>3. Approved Ohio EPA NPDES discharge permit.<br>4. Drawdown settlement impact analysis. |
| **Rowan Bay Constructors, Inc.** *(General Contractor)* | **Adjacent Structure Protection & Settlement Monitoring Plan; 3D Pile Clash Model** | Spec 31 20 00 §3.6; Spec 31 62 16; Sheet S-101 | 1. Real-time optical prisms on mat, walls, columns (total $\le 1.0\text{ in}$, diff $\le 0.5\text{ in}$).<br>2. Piezometers inside/outside shoring + crack gauges at joints B-2, F-2, K-5.<br>3. 3D clash detection proving zero collision with 48 piles. |
| **Calloway Braddock Structural Engineers** *(SEOR - Gregory Nash, PE)* | **Calculation CB-GEO-004 Rev. 1** (Pile Downdrag Re-Evaluation resolving Register Item 049) | OBC §1810; ASCE 7-16; Spec 31 62 16; GIR §8.3, §9.3 | 1. Explicit calculation of negative skin friction from fill and dewatering.<br>2. Verify pile capacity achieves $\text{FS} \ge 2.0$ under service + downdrag.<br>3. Written structural concurrence on mat/wall integrity. |
| **Kelbrook Geotechnical, Inc.** *(Geotechnical Consultant)* | **Geotechnical Concurrence Review** | GIR KGI-2024-0417 Rev. 2 | Formal geotechnical concurrence on hydrogeologic model, drawdown settlement, and shoring parameters. |

---

### Schedule Impact on the 08/10/2026 Excavation Start

* **Start Date Suspended:** The General Contractor's planned start date of **August 10, 2026 CANNOT BE MET and is SUSPENDED under a MANDATORY HOLD**.
* **Reasoning:** Only 21 calendar days remain between 07/20/2026 and 08/10/2026. Performing engineering redesigns (Rev. 3), preparing dewatering calculations (31-DW-B), securing statutory Ohio EPA NPDES permits (30–45 days processing), completing SEOR pile re-evaluations, performing multidisciplinary reviews, mobilizing backup generators/pumps, and conducting a 72-hour drawdown verification test cannot legally or physically occur in 21 days.
* **Realistic Schedule:** The earliest achievable excavation window is **late September to mid-October 2026** (an estimated postponement of 6 to 8 weeks). Rowan Bay Constructors must immediately issue a revised Package A master CPM schedule reflecting this delay, decouple the plant-room excavation from non-dependent Level-3 superstructure operations (including the 07/22/2026 Level-3 pour), and submit a recovery plan.

---

### Register Response and Disposition

* **Item Number:** Item 048 (Package A Verification Register)
* **Response by:** **A. Vance (Thelbridge)**
* **Response Date:** **07/20/2026**
* **Status:** **Open** *(Closing it only if verified; since it is not verified, it CANNOT be closed)*
* **Verification Date:** **—** (Unverified / Open)
* **Verbatim Register Response Text:**
  > "REJECTED / NOT VERIFIED — ITEM REMAINS OPEN. Submittal 31-SH-B Rev. 2 does not comply with project records, specifications (31 20 00, 31 50 00), DBM Rev. 2 §6.2, or GIR KGI-2024-0417 Rev. 2. Major deficiencies: 1. Base Heave: 6-ft clay plug has FS = 0.58 << 1.0 against ambient artesian head (El. 738.0 ft); relies 100% on active pumping with zero mechanical/electrical redundancy, risking immediate catastrophic blow-out. 2. Aquitard Breach: Sheet-pile toe embedment to El. 719.5 ft penetrates 0.5 ft into the confined aquifer (El. 720.0 ft), breaching the clay aquitard in direct violation of GIR §9.6, inducing piping and subgrade boiling. 3. Toe Embedment Failure: Kesterline adopted su = 1,400 psf; actual site-logged strength is su = 900–1,100 psf (GIR §6.3). Recalculation yields actual FS_toe = 0.31 to 0.81 << 1.50, resulting in rotational toe kick-out. 4. Anchor Failure & Clash: Bond zone is 100% in soft/medium clay; bond stress of 20 psi is invalid (sand value). True capacity yields FS = 0.43 against actual 100.5k demand. 49-ft tiebacks clash directly with the 48 installed Block B deep foundation pipe piles. 5. Permanent Works Damage: Proposed 11.5-ft dewatering depressurization induces 1.9–2.1 in of clay consolidation settlement (violating 1.0 in limit per Spec 31 20 00 §3.6), imposes 85–110k downdrag per pile dropping pile FS to 1.49 (violating OBC §1810 min 2.0; 60% allowable overstress), induces severe flexural cracking in the existing 3-ft basement mat, and ruptures below-grade waterproofing at joints B-2, F-2, K-5. 6. Unpermitted Dewatering: Proposed relief well pumping lacks an approved contractor dewatering submittal, hydrogeologic modeling, and Ohio EPA NPDES permit (GIR §9.6). Actions Required: (a) Kesterline to submit Rev. 3 incorporating site su = 900–1,100 psf, terminating toes strictly above El. 720.0 ft, replacing tiebacks with internal rakers/struts, and proving FS >= 1.50; (b) Rowan Bay to submit standalone Block B Dewatering Plan 31-DW-B with 100% pump redundancy, backup generator, Ohio EPA NPDES permit, and adjacent structure monitoring plan; (c) Calloway Braddock to re-evaluate pile downdrag (Item 049 / CB-GEO-004 Rev. 1) and approve structural compatibility. Planned excavation start of 08/10/2026 is suspended; excavation cannot start until Item 048 is closed."