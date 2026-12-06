# Engineering Evaluation Summary & Final Dispositions

**Deliverable Generated:**
- **File Path:** `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`
- **Format:** Microsoft Word Document (.docx) (Professional engineering memorandum format with 12 custom-styled data tables, callout blocks, complete unrounded hydraulic formulations, and formal signature blocks).
- **Addressee:** Garrett Nokes, Vice President of Land Development, Callaway Land Partners, LLC
- **Signatory:** Max Braddock, PE, Project Manager (with formal concurrence from Jonathan R. Kessler, PE, Principal-in-Charge / Engineer of Record, Nevada PE #14203)
- **Date:** October 31, 2026 (10/31/2026)
- **Subject:** Technical Evaluation & Final Engineering Disposition: Emergency Spillway Hydraulic Capacity (Sheet C-9), Resolution of CC-PW First-Round Comment G-4, and Master Drainage Study Compliance — Desert Sage Ranch Phase 3 (Sundial Job No. 2201-03 / County Improvement Plans IP-26-100288 / Final Map FM-26-100290 / Tentative Map TM-22-500041).

---

### Key Findings & Core Engineering Dispositions

In strict compliance with your directives, each question has been evaluated against the governing improvement plans (Sheets C-1 to C-9), the Design-Drafting QA/QC checklist (`DSR_Ph3_QAQC_Checklist.xlsx`), the approved Master Drainage Study (MDS Rev. 1, Feb 2022), the Phase 3 storm drain worksheets (`DSR_Ph3_StormDrain_HGL.xlsx`, `DSR_Ph3_Hydrology_Worksheet.xlsx`, and disclaimed `DSR_Ph3_Detention_Calc_prelim.xlsx`), the Phase 2 precedent comments and matrix (`CC-PW_Ph2_Comments_1st_2nd.pdf`, `DSR_Ph2_Comment_Response_Matrix.xlsx`), the Regional Flood Control District acceptance letter (`FCD_MDS_Acceptance_Letter.pdf`), and Clark County Public Works review comments (`CC-PW_1stReview_Comments_10092026.pdf`). 

Every value below carries explicit engineering units and cites the governing project record. Intermediate values have been preserved without rounding.

---

#### 1. Does the Spillway as Drawn Hold Up?
* **Single Engineering Disposition:** **FAILS / REJECTED (The spillway as drawn does not hold up).**
* **Hydraulic Capacity Failure:**
  * Sheet C-9 Detail 4 calls out an effective weir length $L = 20.00\text{ ft}$ with a crest breadth $b = 6.00\text{ ft}$ at crest elevation $2,858.50\text{ ft NAVD 88}$ and top of berm elevation $2,859.20\text{ ft NAVD 88}$ (available head to berm $H = 0.7000\text{ ft}$).
  * Using the broad-crested weir formulation $Q = C \cdot L \cdot H^{3/2}$ with $C = 2.63$, the maximum discharge capacity of the drawn $20.00\text{-ft}$ weir before overtopping the berm (zero freeboard) is:
    $$Q_{cap} = 2.63 \times 20.00\text{ ft} \times (0.7000\text{ ft})^{1.5} = 30.8058\text{ cfs}$$
  * Per Master Drainage Study (MDS) Appendix D-1 (Stage-Storage Routing Output) and the Phase 3 Storm Drain HGL Worksheet (Pipe Schedule Reach 14 at S-15), the routed 100-year peak inflow is $Q_{100} = 88.4000\text{ cfs}$. The drawn spillway conveys only $34.85\%$ of this peak inflow, resulting in an unmitigated capacity deficit of $57.5942\text{ cfs}$ ($65.15\%$ deficit).
* **Catastrophic Embankment Overtopping:**
  * Under CCRFCD Section 1200 emergency criteria (primary 24-inch outlet $100\%$ blocked), passing $Q = 88.4000\text{ cfs}$ requires an unrounded hydraulic head of:
    $$H_{req} = \left(\frac{88.4000\text{ cfs}}{2.63 \times 20.00\text{ ft}}\right)^{2/3} = 1.4135\text{ ft}$$
  * The resulting Emergency Water Surface Elevation is $WSEL_{em} = 2,858.5000\text{ ft} + 1.4135\text{ ft} = 2,859.9135\text{ ft NAVD 88}$.
  * This exceeds the top of the berm ($2,859.2000\text{ ft NAVD 88}$) by $+0.7135\text{ ft}$ ($+8.56\text{ inches}$), causing earthen embankment overtopping and breach failure.
  * Even if the primary 24-inch orifice remains active and conveys its full capacity of $41.5000\text{ cfs}$ at the crest stage (MDS Appendix D-2), the net residual spillway flow of $46.9000\text{ cfs}$ requires $H = 0.9264\text{ ft}$ ($WSEL_{em} = 2,859.4264\text{ ft NAVD 88}$), which still overtops the berm by $+0.2264\text{ ft}$ ($+2.72\text{ inches}$).
* **Downstream Apron Geometric Disconnect:**
  * Vertical drop from crest ($2,858.5000\text{ ft}$) to exterior toe grade ($2,853.0000\text{ ft}$) is $\Delta Z = 5.5000\text{ ft}$.
  * Across the 3H:1V exterior slope (Sheet C-6), the required slope hypotenuse distance is:
    $$L_{slope} = \sqrt{(3.0 \times 5.5000\text{ ft})^2 + (5.5000\text{ ft})^2} = \sqrt{272.2500 + 30.2500} = 17.3925\text{ ft}$$
  * Detail 4/C-9 dimensions the apron length as only $15.0000\text{ ft}$. The drawn apron terminates $2.3925\text{ ft}$ short of the slope toe, discharging supercritical flow ($V = 11.4569\text{ fps}$) directly onto bare fill with zero horizontal stilling apron, zero cutoff walls, and zero lateral training curbs.
* **Annotation Conflicts:** Note 5 on Sheet C-9 cites crest elevation as $0.60\text{ ft}$ above 100-year WSEL, Detail 4/C-9 text calls out $0.71\text{ ft}$, while the actual mathematical difference is $0.5900\text{ ft}$ ($2,858.5000\text{ ft} - 2,857.9100\text{ ft}$).

---

#### 2. Can We Answer Comment G-4 with What Is on the Sheet Today?
* **Single Engineering Disposition:** **NO / CANNOT ANSWER (Submittal with existing sheet is infeasible).**
* **Technical Basis:**
  * Dale Yeoman’s Comment G-4 mandates three distinct sub-elements: (a) freeboard dimensioning, (b) sizing calculations, and (c) downstream apron details / erosion protection consistent with the CCRFCD Manual and County Standard Drawing SD-402.
  * Sheet C-9 currently provides only an un-dimensioned schematic plan block, lacks a vertical section cut, lacks hydraulic calculations, omits emergency residual freeboard, omits horizontal energy dissipator layout, and contains conflicting vertical callouts.
  * Phase 2 precedent (Application IP-22-100156, Comment G-3 and G-2) confirms that Dale Yeoman strictly rejects narrative explanations unaccompanied by dimensioned plan sections and verified calculations. Attempting to respond using existing sheet content would result in immediate plan check rejection.

---

#### 3. Do the Revisions Trigger an Amendment to the Accepted Master Drainage Study?
* **Single Engineering Disposition:** **NO / DOES NOT TRIGGER AMENDMENT (Revisions are phase-level design refinements).**
* **Regulatory Compliance Audit:**
  * Section 7.3 of the Master Drainage Study (MDS Rev. 1, Feb 2022) and Page 2 of the CCRFCD Acceptance Letter (dated Feb 28, 2022, signed by Timothy L. Anders, PE) strictly restrict formal amendments to departures from Table 4-1 detention allocations, Section 5 shared outfall allowance caps ($Q_{100} \le 78.00\text{ cfs}$), Section 3 tributary areas ($40.00\text{ ac}$), or basin relocations.
  * The Phase 3 100-year detention storage allocation ($6.40\text{ ac-ft}$) below the 100-year WSEL ($2,857.91\text{ ft NAVD 88}$) is **100% preserved**.
  * The tributary area ($40.00\text{ ac}$), build-out imperviousness ($42.00\%$), primary 24-inch orifice attenuation ($Q = 27.90\text{ cfs}$), and location in Common-Area Parcel "E" remain identical to MDS Table 1-1 and Table 4-1.
  * All proposed modifications occur entirely **above** the 100-year WSEL ($2,857.91\text{ ft NAVD 88}$) within the freeboard and structural containment zone.
  * During the pre-application meeting on July 17, 2026 (Notes Section 3.2), Dale Yeoman confirmed that plan-level reconciliation in the civil drawings without formal district re-review is sufficient.
* **Disclaimer of Preliminary Worksheet:**
  * The preliminary calculation workbook `DSR_Ph3_Detention_Calc_prelim.xlsx` (drafted by MRO on 09/25/2026), which altered imperviousness to $65.00\%$ and introduced $26.50\text{ ac}$ offsite area to derive an $8.10\text{ ac-ft}$ volume, has been formally audited, rejected, and disclaimed as an unauthorized, unvetted internal draft. Governing MDS Rev. 1 parameters remain in full force.

---

#### 4. What Must the Spillway Detail and Basin Notes Say on Revised Sheet C-9?
* **Single Engineering Disposition:** **MANDATORY COMPLETE REDESIGN (Detail 4/C-9 and Basin Notes 1–9 fully updated).**
* **Revised Detail 4/C-9 Engineering Specifications:**
  * **Crest Geometry:** Effective weir length widened to $L = 40.0000\text{ ft}$ (oriented north-south along the 195-foot east berm); crest breadth $b = 6.0000\text{ ft}$; crest elevation $= 2,858.5000\text{ ft NAVD 88}$ ($0.5900\text{ ft}$ above 100-year WSEL).
  * **Hydraulic Rating:** Design inflow $Q = 88.4000\text{ cfs}$ (100% blocked primary outlet); $C = 2.63$; design head $H = 0.8905\text{ ft}$ ($0.89\text{ ft}$); peak emergency $WSEL_{em} = 2,859.3905\text{ ft NAVD 88}$ ($2,859.39\text{ ft}$).
  * **Embankment Freeboard:** Top of berm raised to elevation $2,860.0000\text{ ft NAVD 88}$ ($+0.8000\text{ ft}$ raise).
    * Emergency residual freeboard $= 2,860.0000\text{ ft} - 2,859.3905\text{ ft} = 0.6095\text{ ft}$ ($0.61\text{ ft}$), exceeding CCRFCD $0.50\text{-ft}$ minimum.
    * 100-year design freeboard $= 2,860.0000\text{ ft} - 2,857.9100\text{ ft} = 2.0900\text{ ft}$ ($2.09\text{ ft}$), exceeding CCRFCD $1.00\text{-ft}$ minimum.
  * **Crest Lining:** $12"\times 18"\times 6"$ articulated concrete block (ACB) interlocking system over $6.00\text{ in.}$ crushed aggregate base and AASHTO M288 Class 1 non-woven geotextile.
  * **Chute & Stilling Apron Geometry (SD-402):**
    * Chute length on 3H:1V exterior slope $= 17.3925\text{ ft}$ ($17.40\text{ ft}$) from crest ($2,858.50\text{ ft}$) to toe ($2,853.00\text{ ft}$); width $= 40.00\text{ ft}$.
    * Horizontal energy dissipation apron on natural grade ($2,853.00\text{ ft}$) length $= 20.0000\text{ ft}$ (Sta. 0+16.50 to Sta. 0+36.50); width flares $3:1$ from $40.00\text{ ft}$ to $45.00\text{ ft}$.
    * Total armored flow line length $= 17.3925\text{ ft} + 20.0000\text{ ft} = 37.3925\text{ ft}$ ($37.40\text{ ft}$).
    * Armoring: $D_{50} = 12.00\text{ in.}$ grouted riprap ($T = 18.00\text{ in.}$ blanket thickness) with 3,000 psi Portland cement grout, over $6.00\text{ in.}$ ASTM C33 size 57 gravel filter and AASHTO M288 Class 1 geotextile.
    * Cutoff Walls: Reinforced concrete cutoff walls $3.00\text{ ft deep}\times 2.00\text{ ft wide}$ at upstream crest edge (elev. $2,855.50\text{ ft}$) and downstream terminal lip (elev. $2,850.00\text{ ft}$).
    * Lateral Containment: $1.00\text{-ft}$ high concrete training curbs along flanks.
* **Verbatim Basin Notes 1 through 9 (Sheet C-9):**
  * **Note 1:** Sized to store Phase 3 allocation of $6.40\text{ acre-feet}$ between invert $2,851.00\text{ ft}$ and 100-yr WSEL $2,857.91\text{ ft NAVD 88}$ per Storage Summary Table.
  * **Note 2:** Keyed to accepted Master Drainage Study (140 Acres), Table 4-1, Rev. 1 dated February 2022 (Jonathan R. Kessler, PE #14203), accepted by CCRFCD 02/28/2022.
  * **Note 3:** Common-Area Parcel "E" ownership and perpetual maintenance by Desert Sage Ranch Community Association (managed by Sagebrook Community Management LLC) per recorded CC&Rs Instrument No. 20241223-0004422.
  * **Note 4:** Design freeboard between 100-yr WSEL ($2,857.91\text{ ft}$) and top of berm ($2,860.00\text{ ft}$) is $2.09\text{ feet}$, satisfying CCRFCD $1.00\text{-ft}$ minimum.
  * **Note 5:** Emergency spillway crest set at $2,858.50\text{ ft NAVD 88}$ ($0.59\text{ ft}$ above 100-yr WSEL), $L = 40.00\text{ ft}$, $b = 6.00\text{ ft}$, designed for unattenuated routed peak inflow $Q_{100} = 88.40\text{ cfs}$ with primary outlet blocked. Peak emergency head $H = 0.89\text{ ft}$, peak emergency WSEL is $2,859.39\text{ ft NAVD 88}$, and residual freeboard to berm ($2,860.00\text{ ft}$) is $0.61\text{ ft}$, satisfying CCRFCD $0.50\text{-ft}$ minimum.
  * **Note 6:** Basin bottom graded at minimum $0.50\%$ slope to outlet; primary 24-inch orifice completely evacuates 100-year runoff within 72 hours per Vector Control regulations.
  * **Note 7:** Primary orifice plate (24-inch diameter, invert $2,851.00\text{ ft}$) attenuates inflow to $27.90\text{ cfs}$, maintaining cumulative site outfall discharge at or below $Q_{100} \le 78.00\text{ cfs}$ per MDS Section 5.
  * **Note 8:** Routine operations, maintenance, inspections, and sediment removal (when sediment reaches $6.00\text{ in.}$ depth at gauge rod) performed by HOA per approved O&M Manual.
  * **Note 9:** Emergency spillway chute and stilling apron constructed per Detail 4/C-9 and Clark County SD-402 using $D_{50} = 12.00\text{ in.}$ grouted riprap ($T = 18.00\text{ in.}$), 3,000 psi grout, $6.00\text{ in.}$ gravel filter, Class 1 geotextile, and $3.00\text{-ft}$ concrete cutoff walls.

---

#### 5. Where Does the Overflow End Up Once It Leaves the Berm?
* **Single Engineering Disposition:** **TRACED CONTINUOUSLY TO REGIONAL OUTFALL (Zero hazard to residential lots).**
* **Hydraulic Flow Path Trace:**
  1. **Spillway Crest (Sta. 0+00 to 0+06):** Flow crests the 40.00-ft articulated block weir on the east berm in Common-Area Parcel "E" at elev. $2,858.50\text{ ft NAVD 88}$ ($y_c = 0.5333\text{ ft}$, $V_c = 4.1440\text{ fps}$).
  2. **Exterior Embankment Chute (Sta. 0+06 to 0+22.50):** Supercritical flow accelerates down the 3H:1V grouted riprap chute ($17.40\text{ ft}$ slope length) dropping to toe elev. $2,853.00\text{ ft NAVD 88}$ ($y_{toe} = 0.1929\text{ ft}$, $V_{toe} = 11.4569\text{ fps}$, $Fr = 4.5970$).
  3. **Stilling Apron Energy Dissipator (Sta. 0+22.50 to 0+42.50):** Hydraulic jump forms within the $20.00\text{-ft}$ horizontal grouted riprap apron at elev. $2,853.00\text{ ft NAVD 88}$, dissipating energy to subcritical depth $y_2 = 1.1613\text{ ft}$ and exit velocity $V_2 = 1.9030\text{ fps}$ over the terminal concrete cutoff wall.
  4. **Parcel "E" Open Swale (Sta. 0+42.50 to 1+62.50):** Enters a dedicated 10-foot bottom width trapezoidal swale ($S = 1.50\%$, length $= 120.00\text{ ft}$) within HOA Common-Area Parcel "E", conveying flow southerly from elev. $2,853.00\text{ ft}$ to $2,851.20\text{ ft NAVD 88}$.
  5. **Right-of-Way Transition:** Crosses the south property line via a 20.00-foot wide reinforced concrete valley gutter apron cut through the curb line at elev. $2,851.00\text{ ft NAVD 88}$.
  6. **Windmill Lane Street Gutter:** Discharges into the public north curb and gutter (USD 214 Type II curb / 24-inch gutter) along Windmill Lane, flowing westerly at $S = 0.50\%$ for approximately $380.00\text{ linear feet}$.
  7. **Sag Low-Point Interception:** Intercepted at the street low point (Sta. 22+10 of Windmill Lane at Desert Sage Parkway) by public Type B-1 double catch basin inlets.
  8. **Regional Facility Discharge:** Inflows enter storm drain Line B (30-inch RCP) and discharge through the existing 30-inch RCP stub at invert elevation $2,850.75\text{ ft NAVD 88}$ directly into the CCRFCD regional conveyance facility within the site's $78.00\text{ cfs}$ outfall cap.
  9. **Private Property Inundation Safety:** Lowest residential building pad in Phase 3 is Pad 1 at elevation $2,863.50\text{ ft NAVD 88}$, providing $4.11\text{ feet}$ of vertical clearance above the spillway emergency water surface ($2,859.39\text{ ft}$) and $12.50\text{ feet}$ above Windmill Lane gutter line. Zero private residential lots are exposed to flood risk.

---

### Implementation Schedule & Statutory Alignment

* **November 6, 2026:** Priya Sarwal, EIT (Drainage Lead) and M. Reyes-Ojeda (Drafter) complete the standalone Hydraulic Calculations Addendum, revise Sheet C-9 (Detail 4/C-9, plan view, Basin Notes 1–9), and revise Sheet C-6 (berm raised to $2,860.00\text{ ft}$, swale grading).
* **November 13, 2026:** Formal Second-Round Resubmittal of Improvement Plans (IP-26-100288), Comment Response Matrix, and calculation package to Dale Yeoman, PE (CC-PW).
* **December 4, 2026:** Target plan check clearance and signature block approval by CC-PW Development Review.
* **December 18, 2026:** Final Map presentation deadline under NRS 278.360. Our critical path achieves full civil approval **14 days in advance** of this statutory deadline.

The complete, unabridged memorandum has been verified and saved to `/filesystem/Memo_to_Callaway_Spillway_2026-10-31.docx`.