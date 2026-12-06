### Executive Summary & Transmittal

**Deliverable Generated:**
- **Path:** `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx`
- **Rebuilding / Packaging Script:** `/tmp/work/package.py`
- **Verification Script:** `/tmp/work/verify_deliverable.py` (39/39 automated compliance checks passed)

The geotechnical verification memorandum for **Item 051 on the Package A Verification Register** has been issued in full conformance with the project record, technical specifications, and the official Thelbridge memorandum template. 

---

### Memorandum Overview & Metadata

- **To:** Adrian Vance, PE, Project Engineer (Structural / Geotechnical), Thelbridge Project Management Services
- **From:** Rahul Nimkar, Geotechnical Reviewer, Thelbridge Project Management Services
- **Cc:** Rachel Marlbeck, University Program Director, Thornbury State University (Office of Capital Programs)
- **Date:** July 20, 2026 (`07/20/2026`) — *Due date, exactly two calendar days prior to the Level-3 concrete placement scheduled for 07/22/2026 at 05:30*
- **Subject:** Package A Verification Register Item 051 — Block C Spread Footings and Long-Term Clay Settlement Verification
- **Structure:** Preserves all five required sections of `Thelbridge_Verification_Memo_TEMPLATE_v1.docx`:
  1. `1.  PURPOSE`
  2. `2.  DOCUMENTS REVIEWED`
  3. `3.  BASIS OF REVIEW`
  4. `4.  FINDINGS`
  5. `5.  CONCLUSION AND RECOMMENDATION`

---

### Key Review Findings & Engineering Working

1. **Material Calculation Defect in CB-GEO-007 Rev. 0:**
   - On Sheet 3 of calculation `CB-GEO-007 Rev. 0` (prepared by Gregory Nash, PE, checked by M. Halbrook, PE), the Structural Engineer of Record (SEOR) computed immediate elastic settlement within the upper SP-SM sand as $S_i = 0.70\text{ to }0.90\text{ in}$ (governing interior column C6: $0.90\text{ in}$; edge column C7: $0.82\text{ in}$) and concluded that foundation serviceability was "SATISFACTORY."
   - However, on **Sheet 4** ("Consolidation Settlement of Underlying CL Clay"), every calculation cell was left blank (`—`) with the explicit note: *"Not computed. Serviceability taken from the immediate settlement result on Sheet 3."* On Sheet 5, consolidation parameters were dismissed as merely closing out a transmittal.
   - This omission directly violates Geotechnical Investigation Report `KGI-2024-0417 Rev. 2` Section 9.1 and Design Basis Memorandum (DBM) Rev. 2 Section 7.3, both of which mandated explicit evaluation of the underlying 18-ft normally consolidated clay layer.

2. **Theoretical Consolidation Working (Terzaghi 1D Consolidation):**
   - **Soil Parameters:** Clay thickness $H = 18.0\text{ ft} = 216\text{ in}$; $e_0 = 0.92$; $H / (1 + e_0) = 112.50\text{ in}$; $\sigma'_{v0} = 1,850\text{ psf}$; $\sigma'_p = 1,900\text{ psf}$; $C_c = 0.28$; $C_r = 0.045$; net stress increase at mid-depth $\Delta\sigma = 900\text{ psf}$; final effective stress $\sigma'_f = 2,750\text{ psf}$.
   - **Recompression Phase ($\sigma'_{v0}$ to $\sigma'_p$):**
     $$\Delta e_r = 0.045 \cdot \log_{10}\left(\frac{1,900}{1,850}\right) = 0.045 \cdot 0.011579 = 0.000521 \implies S_{c,r} = 112.50\text{ in} \cdot 0.000521 = 0.059\text{ in}$$
   - **Virgin Compression Phase ($\sigma'_p$ to $\sigma'_f$):**
     $$\Delta e_c = 0.28 \cdot \log_{10}\left(\frac{2,750}{1,900}\right) = 0.28 \cdot 0.160579 = 0.044962 \implies S_{c,v} = 112.50\text{ in} \cdot 0.044962 = 5.058\text{ in}$$
   - **Total Primary Consolidation Settlement:**
     $$S_c = S_{c,r} + S_{c,v} = 0.059\text{ in} + 5.058\text{ in} = 5.117\text{ in} \approx 5.12\text{ in}$$
   - **Total Predicted Settlement:**
     $$S_{\text{total}} = S_i + S_c = 0.82\text{ to }0.90\text{ in} + 5.12\text{ in} = \mathbf{5.94\text{ to }6.02\text{ in}}$$
     *(And up to $6.41\text{ in}$ at interior footings where superposed $\Delta\sigma = 979\text{ psf}$).*
   - **Tolerance Violation:** Specification Section 31 20 00 Article 3.6.A sets an allowable total settlement limit of **$1.0\text{ inch}$**. The predicted settlement exceeds this limit by **$\approx 500\%$** (a factor of 6.0).

3. **Excessive Differential Settlement & Angular Distortion:**
   - Across the Block C footprint, calculated total settlements range from $4.77\text{ in}$ (corner footing F-C12) to $6.41\text{ in}$ (interior footing F-C6), producing an overall differential settlement of $\Delta S = \mathbf{1.64\text{ in}}$ vs. the $0.50\text{ in}$ allowable limit ($228\%$ over tolerance).
   - Between adjacent columns C6 and C10 ($L = 26\text{ ft} = 312\text{ in}$), $\Delta S = 0.89\text{ in}$, yielding an angular distortion of $\beta = 1/350$ ($0.00285$). Between C7 and C11, $\Delta S = 1.14\text{ in}$, yielding $\beta = 1/274$ ($0.00365$). Both substantially breach the standard structural damage cracking threshold of $\beta_{\text{cr}} = 1/500$ ($0.00200$).

4. **Correlation with Field Monitoring Data (SM-BLKC-2026-Rev14):**
   - Through Round 15 (06/26/2026, Day 196), certified survey records demonstrate a cumulative maximum settlement of **$0.61\text{ inches}$** at MP-7 (footing F-C7) and $0.30\text{ inches}$ of differential settlement across the footprint.
   - The monitored $0.61\text{ in}$ settlement already exhausts $61\%$ of the total allowable project limit ($1.0\text{ in}$) and $74\%$ of the SEOR's predicted immediate settlement ($0.82\text{ in}$).
   - Crucially, settlement velocity is **accelerating** rather than attenuating: increasing from $0.0021\text{ in/day}$ during early foundation stages to $0.0050\text{ in/day}$ ($0.07\text{ in}$ in 14 days) during the most recent interval. This downward-concave kinematic profile proves that hydrodynamic dissipation in the clay is active.
   - The building is currently carrying only partial structural dead load (~45–55% of design service load; framing, decking, and podium slab only, with no finishes, partitions, cladding, or live loads).

5. **Time-Rate Consolidation Horizon:**
   - Stratum 2 is double-draining ($H_{\text{dr}} = 9.0\text{ ft}$, mean $c_v = 4.5 \times 10^{-4}\text{ cm}^2/\text{s} = 0.04184\text{ ft}^2/\text{day}$).
   - Time to $50\%$ consolidation ($t_{50}$, $T_v = 0.197$) is **$381\text{ days}$** ($1.04\text{ years}$).
   - Time to $90\%$ consolidation ($t_{90}$, $T_v = 0.848$) is **$1,642\text{ days}$** ($4.50\text{ years}$).
   - Progressive clay consolidation will continue for 4 to 5 years post-turnover.

6. **Shared Podium Structural Hazard:**
   - Blocks A and B are founded on a compensated 3.0-ft thick basement mat (El. 731.5 ft; predicted settlement $< 0.50\text{ in}$ due to $\approx 2,200\text{ psf}$ excavation unload).
   - Block C is an uncompensated shallow footing system with $5\text{ to }6\text{ inches}$ of settlement.
   - The shared, continuous 12-in concrete podium slab across Blocks A, B, and C will experience $4.5\text{ to }5.5\text{ inches}$ of relative differential displacement across the block transition, threatening concrete shearing, expansion joint failure, column distress, and waterproofing rupture.

---

### Formal Disposition & Hold-Point Impact

- **Technical Determination:** Calculation `CB-GEO-007 Rev. 0` is **REJECTED AS INCOMPLETE AND MATERIALLY DEFECTIVE**. The Block C spread footing foundation design is **NON-CONFORMANT** to Specification Section 31 20 00 Article 3.6.A and DBM Rev. 2 Section 7.3.
- **Recommended Verification Register Disposition for Item 051:**
  $$\mathbf{OPEN\ —\ NON\text{-}CONFORMANT\ /\ REJECTED\ (CONTRACTUAL\ HOLD\text{-}POINT\ ENFORCED)}$$
- **Contractual Impact on Level-3 Concrete Placement (07/22/2026):**
  - Technical Specification Section 31 20 00 Article 3.6.B explicitly prohibits the application of additional loads when settlement tolerances are breached.
  - University Program Director Rachel Marlbeck's governance directive (07/06/2026) mandates that no permanent work proceed without written verification and directs the team to delay placements rather than release non-conforming work.
  - Therefore, Thornbury State University and Thelbridge must **HOLD AND RESCHEDULE** the Level-3 concrete placement scheduled for July 22, 2026 at 05:30. No permanent structural concrete placement or additional dead load may proceed on Package A until an approved remedial foundation plan is in place.

---

### Required Submittals & Responsible Parties for Item 051 Closure

The memorandum includes a detailed compliance matrix (Table 5) setting out the seven mandatory actions and submittals required prior to clearing Item 051:

| Item No. | Responsible Entity | Required Submittal / Action | Acceptance Criteria for Item Closure |
| :--- | :--- | :--- | :--- |
| **A-1** | **Structural EOR**<br>*(Calloway Braddock — Gregory Nash, PE)* | **Calculation CB-GEO-007 Rev. 1:** Fully completed Sheet 4 incorporating 1D primary consolidation ($S_c$), secondary compression ($S_s$), and column-by-column differential settlements. | Reconciles analysis with Table 5-1 parameters; establishes accurate load-settlement profiles across all 12 footings. |
| **A-2** | **Structural EOR**<br>*(Calloway Braddock — Gregory Nash, PE)* | **Block C Foundation Remediation Package:** Complete engineering package for foundation underpinning or ground improvement. | Evaluates underpinning (micropiles or drilled shafts bearing in Stratum 3 dense gravel at El. 720 ft) or ground improvement; limits total settlement to $< 1.0\text{ in}$ and differential to $< 0.5\text{ in}$. |
| **A-3** | **Structural EOR**<br>*(Calloway Braddock — Gregory Nash, PE)* | **Structural Integrity & Distortion Assessment:** Cracked-section and stress evaluation of the partially erected steel/concrete frame and podium slab under current ($0.61\text{ in}$) and ultimate differential settlements. | Demonstrates that structural framing has not exceeded allowable service stresses; verifies podium joint capacity along Grid Lines C and D. |
| **A-4** | **Geotechnical EOR**<br>*(Kelbrook Geotechnical, Inc. — Thomas Kilbray / Principal)* | **Geotechnical Endorsement & Downdrag Review:** Formal review letter endorsing the remedial foundation scheme and quantifying pile downdrag in consolidating clay. | Endorses geotechnical axial/lateral capacities; certifies downdrag (negative skin friction) and group interaction within Stratum 2 clay. |
| **A-5** | **General Contractor**<br>*(Rowan Bay Constructors — Dennis Halloran, PLS)* | **Accelerated Settlement Monitoring Protocol:** Increase Block C optical survey frequency from bi-weekly (14-day) to weekly (7-day) intervals. | Survey certified by PLS; transmitted within 24 hours of reading; tracks all 12 points to $0.001\text{ ft}$ ($0.01\text{ in}$) precision. |
| **A-6** | **General Contractor**<br>*(Rowan Bay Constructors — Marcus Whitfield)* | **Podium Joint Instrumentation & Crack Gauges:** Install calibrated mechanical crack tell-tales and electronic tiltmeters across the Block C / podium expansion joint. | Continuous monitoring of differential rotation and opening; daily verification logs submitted to Owner's Representative trailer. |
| **A-7** | **General Contractor**<br>*(Rowan Bay Constructors — Steven Kendrow)* | **Dead Load Moratorium Implementation:** Formal suspension of non-essential masonry, exterior cladding, and MEP staging on Block C. | Written certification that no additional dead load is applied to Block C footings pending execution of approved remediation. |

The generated file `/filesystem/Thelbridge_Verification_Memo_Item051_BlockC.docx` is formatted with typography, professional tables (incorporating repeated headers and row split prevention), and complete engineering working.