### Executive Summary of Deliverables & Determinations

In response to the inquiry from Imogen Strathe (Project Manager, Halbray Community Solar LP) dated 07/09/2025 regarding the pre-PTO backfeed energization of **Halbray Field Solar Site 3 (PXA-2024-0002)** from distribution feeder **ALN-159** requested for **07/29/2025**, an engineering review of the complete facility records as they stand on **07/14/2025** was conducted from the perspective of a licensed electrical engineer.

Two primary deliverables have been completed and verified:

1. **Word Letter Reply**:
   - **Path**: `/filesystem/Halbray_Backfeed_Reply.docx`
   - **Addressee**: Imogen Strathe, Project Manager, Halbray Community Solar LP
   - **Author**: S. Rennick, P.E., Lead Commissioning Engineer, DER Program Office, Alleniom Utilities (dated July 14, 2025)

2. **OpenProject Work Package**:
   - **Work Package ID**: `47`
   - **Project**: *DER Program Backlog Review* (Project ID: `3`)
   - **Subject**: `Settle Halbray Field Solar Site 3 pre-PTO backfeed requirements`
   - **Assignee**: S. Rennick (`srennick@alleniom.com`) | **Status**: `New` | **Dates**: `2025-07-14` to `2025-07-29`
   - **Scope**: Details the outstanding AHJ electrical inspection, submission of written municipal approval, and site isolation configurations required before backfeed switching.

---

### Key Determinations & Findings (as of 07/14/2025)

#### 1. Plain Determination on Energization Date (07/29/2025)
* **Can Alleniom energize on 07/29/2025?** 
  **No.** Alleniom Utilities **cannot confirm or commit to energization on 07/29/2025** based on the records as of 07/14/2025. Energization remains strictly conditional and cannot proceed unless and until the outstanding municipal inspection barrier is resolved.

#### 2. What Stands in the Way and Its Governing Basis
* **The Impediment**: The facility has not received written final electrical inspection approval from the local Authority Having Jurisdiction (AHJ), the Kelloway Township Building Department.
* **Governing Authority & Legal/Engineering Basis**:
  - **Kelloway Township Electrical Permit EP-25-0418** (issued 05/12/2025 by Electrical Inspector Graham Telford to Tamsworth Electrical Constructors Inc.): carries the explicit, non-waivable statutory condition:  
    > *"No permitted work shall be energized before final approval."*
  - **Permitted Scope of Work**: Explicitly covers the *"2.3 MW ac ground-mounted photovoltaic system: four inverter skids, the ac collection system, a 2,500 kVA pad-mounted step-up transformer and its 13.2 kV interconnection"*—the exact equipment requested to be energized.
  - **Statutory Codes**: Kelloway Township Ordinance 2024-03 adopting NFPA 70 (National Electrical Code, 2023 edition, Articles 90.4, 110.2, 690, and 705). Energizing without AHJ final approval constitutes a direct violation of municipal law and electrical safety codes.
  - **Record Posture**: Imogen Strathe’s letter notes that the final inspection is booked for **07/24/2025**, which is mirrored on Commissioning Checklist CX-HB-03 Rev 0. As of 07/14/2025, that inspection has not yet occurred, and no Certificate of Final Approval is on file.

#### 3. What Has to Be Done Before 07/29/2025 and By Whom
* **Responsible Parties**: Halbray Community Solar LP, Tamsworth Electrical Constructors Inc. (Alleron Lic. #EC-11847), and Kelloway Township Building Department (Graham Telford).
* **Required Actions**:
  1. **Pass Final Electrical Inspection (07/24/2025)**: Tamsworth and Halbray must host and successfully pass the scheduled inspection with Graham Telford with zero code deficiencies.
  2. **Obtain Written Final Approval (07/24–07/25/2025)**: Secure formal written confirmation of final approval (Certificate of Final Approval or signed inspection record) from Kelloway Township Building Department.
  3. **Submit Proof to Alleniom (By 12:00 PM on 07/25/2025)**: Deliver a copy of the written final approval to the Alleniom DER Program Office (S. Rennick, Commissioning Coordinator, `der.program@alleniom.com`) to allow sign-off on Checklist CX-HB-03 and release of switching.
  4. **Configure Site Isolation for Backfeed**: Tamsworth/Halbray must confirm that all four inverter skid disconnects (AD-1 to AD-4) and ACP breakers remain locked open/tagged out, ensuring all twelve inverters are completely disabled from parallel generation during utility backfeed under the pre-PTO backfeed term of the Interconnection Service Agreement (ISA-Halbray-Field-Site-3).

#### 4. Engineering Evaluation of Customer Design & Construction Records
Review of Tamsworth Drawings E-201, E-202, E-203, and E-301 (Rev B, dated 06/20/2025, prepared by R. Vance) confirms the installation is technically compliant:
* **Step-Up Transformer T-1**: 2,500 kVA pad-mounted, 13.2 kV Grd.Y to 800Y/462 V, 5.75% Z ($I_{FLA\_pri} = 109.4\text{ A}$, $I_{FLA\_sec} = 1,804.2\text{ A}$). Protected by primary switch PSW-1 (15 kV, 600 A with 150E current-limiting fuses, ~137% FLA, compliant with NEC 450.3(A)).
* **Collection Switchboard CSB-1**: 800 V, 2,500 A bus, 2,000 A main breaker, 65 kA SCCR, providing substantial headroom over the calculated 31.38 kA secondary short-circuit current.
* **Collection Feeders C-1 through C-4**: Dual parallel runs of 3 $\times$ 1/C 350 kcmil Cu (Type RHW-2, 2 kV) protected by 600 A breakers ($620\text{ A}$ ampacity at 75°C exceeds skid design continuous current of $518.8\text{ A}$; voltage drops range from 0.89% to 1.49%; 1 AWG Cu EGCs comply with NEC 250.122).
* **Inverter Skids SK-1 to SK-4**: Four skids each housing two Nordreem NG-XT-225 (225 kW) and one NG-XT-125 (125 kW) string inverters ($575\text{ kW}$ per skid, 2.3 MW aggregate), combined through ACP (600 A bus, 65 kA) and AD-1 to AD-4 (600 A fused disconnects, 65 kA).
* **Grounding & Auxiliary Power**: Ground ring resistance to earth measured at 3.1 $\Omega$ (well under the 25 $\Omega$ standard of NEC 250.53 / IEEE 142). AUX-1 panelboard (800 V, 100 A MLO, fed via 30 A breaker from CSB-1) supplies tracker controllers TC-1 to TC-8. Arc-flash labels applied 07/02/2025; revenue meter RM-0002 set by Alleniom on 07/08/2025.

#### 5. Items Under Separate Review (Acknowledged in the Reply)
* **RTU & POI Recloser**: Accepted by SCADA/EMS Engineering (Marcus Deele, point-to-point accepted 07/02/2025 per TCS-02 §3.6) and Distribution Protection Engineering (N. Achterberg, P.E., site acceptance items 1–7 accepted in writing 07/07/2025 per DPS-07 §6.2).
* **Recloser Settings & Protection Coordination Study**: Issued on 06/16/2025 by Distribution Protection Engineering (N. Achterberg, P.E.) under DPS-07 §5.1 and maintained in its separate protection study archive.
* **Backfeed Switching**: Administered exclusively by Distribution Operations under its own switching order for feeder ALN-159.
* **Queue Position**: Application PXA-2024-0002 maintains active standing under Meera Vellanki (Interconnection Studies) in the weekly queue reports.
* **System Impact Study (SIS) & Conditions**: Administered and retained by Interconnection Studies outside these commissioning records.

#### 6. Distinction Between Backfeed and Permission to Operate (PTO)
* **Backfeed**: Temporary energization of transformer T-1 and CSB-1 solely as a passive load for pre-start testing; parallel export is prohibited under the ISA.
* **Path to Commercial PTO**: Subsequent gates on Checklist CX-HB-03 include contractor test log submittals; witness-test waiver review by Standards Engineering (Evan Solberg) under ENG-PRC-014 §4.1 (confirmed eligible as both NG-XT-225 and NG-XT-125 are listed on current CEL-2025-Q2); and System Operations Center (SOC Shift Supervisor Lena Kovalchuk) validation of live SCADA telemetry under TCS-02 §5.