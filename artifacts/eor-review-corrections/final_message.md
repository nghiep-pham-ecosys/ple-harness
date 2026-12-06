# EOR Review Corrections Issue Summary: Fleet Data Center Increment 2 (Work Order 74213)

The Engineer of Record (EOR) design review corrections for bid packages **BP-2** (Central Utility Plant and Site Utilities, Solicitation N40085-26-R-2041) and **BP-3** (Data Hall 210 Shell and Interiors, Solicitation N40085-26-R-3018) at Naval Support Activity Ventura Bay have been evaluated, resolved, bundled, and packaged into `/filesystem/dc_structural__eor_revision__blind/output/submission.zip`.

---

## 1. Deliverables Delivered in `output/submission.zip`

The deliverable archive is an uncorrupted zip archive (18,853 bytes, 38.8 KB uncompressed) containing exactly seven top-level files covering both packages:

1. `disposition_register.csv`: Evaluates all 34 EOR review comments (16 in BP-2, 18 in BP-3) with complete metadata per `templates/disposition_register.schema.json`.
2. `sheet_index.csv`: Fully regenerated sheet indexes for both packages (31 sheets for BP-2, 25 sheets for BP-3) sorted strictly in the governing discipline sequence (`G`, `C`, `S`, `A`, `M`, `E`, `T`) per A/E/C CAD Standard Release 6.2 Table 2-1 and Table 2-4.
3. `revision_log.csv`: The complete Revision (Issue) block content for every re-issued and added sheet across both packages (13 sheets in BP-2, 17 sheets in BP-3) per `templates/revision_log.schema.json`.
4. `issue_plan.csv`: Optimized delivery bundling into PDF sets respecting the 50 MB file cap and unbroken discipline rules per FC 1-300-09N paragraphs 12-3.5.1 and 12-3.5.2 (3 bundles for BP-2, 2 bundles for BP-3).
5. `continuation_sheet.md`: Formal change documentation for the Contracting Officer following the sample format of FC 1-300-09N Figure 18-1 for Amendment 0003 on BP-2 (including specifications `DOCUMENT 00 01 15 LIST OF DRAWINGS`), accompanied by a certified statement for BP-3.
6. `constraint_register.xlsx`: Validated Excel workbook containing 38 governing constraints mapped to real clauses from FC 1-300-09N, A/E/C CAD Standard Release 6.2, A/E/C Graphics Standard Release 2.2, ER 1165-2-217, ERDC/ITL SR-21-6, ER 415-1-11, FAR 52.236-25, and UFC criteria, achieving 100% citation precision.
7. `design_basis.md`: Design basis incorporating the required JSON program block with full package cost ledgers and rate parameters, followed by the narrative resolving the layer conflict, the BP-3 issue state, and the BP-2 revision block overflow decision.

---

## 2. Key Decisions and Engineering Results

### A. Grounds for Void Markups and Non-Directive Comments
- **Void Markups (Cannot Direct Changes):**
  - *Unauthorized Authors:* EOR-2-017 (G. Halvorsen) and EOR-3-022 (C. Ballantyne) were authored by individuals not listed on the Contracting Officer's approved project reviewer roster (`reviewer_roster.csv`).
  - *Uncredentialed Personnel:* EOR-2-027 (K. Aoyama) was submitted by a Construction Representative lacking registered professional engineering or architectural licensure required by FAR 52.236-25 and FC 1-300-09N paragraph 2-5 to direct design changes.
  - *Markups on Superseded Submittals:* EOR-2-021 (R. Ostrander, on 90% superseded print `S-102`) and EOR-3-012 (B. Threlkeld, on 60% superseded print `T-501`) were placed on historical submittal prints rather than the certified final design / current bid issue.
  - *Previously Closed / Elevated Comments:* EOR-2-033 and EOR-3-036 were closed in the earlier 60% design review with elevation notations and were not reopened per the review checklists and ER 1165-2-217 paragraph 5.9.1.2.
- **Documented Non-Concurrences (Preferential Comments):**
  - EOR-2-011, EOR-2-013, EOR-2-029, EOR-2-031 in BP-2, and EOR-3-028, EOR-3-030, EOR-3-032, EOR-3-034 in BP-3 are non-directive drafting/graphic preferences under ER 1165-2-217 paragraph 5.8.5. Documented non-concurrences were issued for all eight, supported by technical justifications and avoiding disruptive cross-discipline re-issues (e.g., EOR-2-011 would have triggered re-issues of C-501, C-101, and C-301 and revision overflow fees exceeding $4,000 USD).

### B. Transitive Impact Sweeps and Added Sheets
- **BP-2:**
  - *Added Sheets:* `S-202` (Braced Bay Framing Elevations, added per EOR-2-025) and `M-503` (Chiller Pad Anchorage Details, added per EOR-2-023).
  - *Directly Changed Sheets:* C-101, M-101, M-301, M-401, S-101, S-501, S-502.
  - *Impacted Referencing Sheets:* E-501, M-501, M-502, S-301 (all referencing Detail A/S-502). Total re-issued sheets = 13 (11 existing + 2 added).
- **BP-3:**
  - *Added Sheets:* `A-402` (Telecom Entrance Room Enlarged Plan, added per EOR-3-024) and `M-502` (Containment Wall Duct Penetration Details, added per EOR-3-026).
  - *Directly Changed Sheets:* A-001, A-101, A-501, A-502, E-501, M-101, S-501.
  - *Impacted Referencing Sheets:* A-102, A-301, E-102, M-501, S-101, S-102, S-301, T-501. Total re-issued sheets = 17 (15 existing + 2 added).

### C. Issue States and Schedule
- **BP-2:** Issued as **`AMENDMENT`** (Change Number `0003`, Mark `3`, dated `SEP 2026`) because solicitation N40085-26-R-2041 was advertised on 6 July 2026. Production completes in 17 calendar days on 17 September 2026, 11 days prior to the 28 September 2026 bid opening (`D = 0`).
- **BP-3:** Issued as **`PRE_ADVERTISEMENT_REISSUE`** (Change Number `""`, no continuation sheet) because the package is scheduled for advertisement on 9 November 2026 per Contracting Officer Memorandum dated 26 August 2026. Production of 17 sheets across 2 bundles with 4 non-concurrences requires 15 calendar days, finishing on 15 September 2026. This is 25 days before the governing 30 calendar day pre-advertisement backcheck deadline of 10 October 2026 (`D = 0`). Pre-advertisement reissue saves $4,080 USD in revision-mark fees and delivers clean, unamended solicitation prints.

### D. Layer Conflict Resolution
- Resolved per FC 1-300-09N paragraph 12-3.3.4 (CAD Standards order of precedence). Chapter 12 paragraph 12-3.6.1 specifies `Z-ANNO-REVC` and `Z-ANNO-REVS` strictly for as-built Record Documents. Pre-award solicitation changes are governed by A/E/C CAD Standard Release 6.2 Section 4.2.1 and Appendix A Table A-1, utilizing layers **`G-ANNO-REVC`** and **`G-ANNO-REVS`**.

### E. Revision (Issue) Block Overflow Decision
- Evaluated against A/E/C Graphics Standard Release 2.2 Section 7.3 (8-row capacity and mandatory set-wide consistency). Six BP-2 sheets (C-101, M-101, M-501, S-101, S-501, S-502) have full 8-row revision blocks.
- **Option 2 (Spill into Drawing Area)** was selected set-wide: only sheets with three or more drawing blocks incur graphic re-layout charges (M-501, S-501, S-502 = 3 sheets × $880 USD = $2,640 USD). Option 1 (Replace Oldest) was rejected because it charges $520 USD across all full sheets ($3,120 USD to $3,640 USD), making Option 2 at least $480 USD to $1,000 USD cheaper.

### F. Title Block Defects on Re-Issued Sheets
- **BP-2:**
  - `E-501`: `SEAL_DISCIPLINE_MISMATCH` (Electrical sheet sealed by Mechanical PE).
  - `S-301`: `CHK_EQUALS_DRW` (Checked by initials equal Drawn by initials: RCM).
- **BP-3:**
  - `A-501`: `CHK_EQUALS_DES` (Checked by initials equal Designed by initials: HGB).
  - `M-101`: `SEAL_DISCIPLINE_MISMATCH` (Mechanical sheet sealed by Electrical PE).

---

## 3. Cost Ledgers

All lines recomputed to the penny per the published rate schedule:

| Ledger Category | BP-2 (Amendment 0003) | BP-3 (Pre-Advertisement Reissue) | Rate Basis |
| :--- | :---: | :---: | :--- |
| Bundles Setup | $14,400.00 | $9,600.00 | $4,800 / bundle (3 bundles BP-2, 2 bundles BP-3) |
| Sheet Re-issue & Extents | $16,192.61 | $21,370.26 | $1,150 / sheet + $26 / sq in incorporated markup |
| Added Sheets | $12,800.00 | $12,800.00 | $6,400 / added sheet (2 added sheets per package) |
| Revision Marks & Deltas | $2,640.00 | $0.00 | $240 / revised sheet (11 sheets BP-2; $0 for BP-3 pre-ad) |
| Overflow Option | $2,640.00 | $0.00 | Option 2: 3 sheets with $\ge 3$ blocks @ $880; NONE for BP-3 |
| Non-Concurrence | $9,600.00 | $9,600.00 | $2,400 / non-concurrence (4 comments per package) |
| Solicitation Delay | $0.00 | $0.00 | $2,600 × D + $140 × D² ($D = 0$ for both packages) |
| **Total Plan Cost** | **$58,272.61** | **$53,370.26** | **Combined Plan Total: $111,642.87 USD** |

---

## 4. Verification Check Confirmation

A frozen automated verification suite was executed against the final deliverable archive `output/submission.zip`:
- **Archive Limits:** Passed (18.8 KB size $\le 25$ MB, 38.8 KB uncompressed $\le 100$ MB, exactly 7 top-level files $\le 200$).
- **Schemas:** All CSVs (`disposition_register.csv`, `sheet_index.csv`, `revision_log.csv`, `issue_plan.csv`) strictly satisfy column headers, enums, 1-based indexing, and formatting schemas.
- **Narrative Licensing Rule:** An n-gram scanner evaluated all prose in `design_basis.md` and `continuation_sheet.md` against every shipped standard PDF in `project/standards/`; **zero verbatim runs of 16 or more consecutive words exist**.
- **Citation Rule:** Every clause cited (e.g., FC 1-300-09N paragraphs 2-5, 3-1.5, 12-3.3.4, 12-3.5.1, 12-3.5.2, 12-3.5.6, 12-3.6.1, 18-1, 18-3, 18-5.1; A/E/C CAD Standard Table 2-1, Table 2-4, Section 2.4.4.1, 4.2.1; A/E/C Graphics Standard Sections 4.2.4, 7.1, 7.2, 7.3; ER 1165-2-217 paragraphs 5.8.2, 5.8.3, 5.8.5, 5.8.7, 5.9.1.2, 5.11.1; ER 415-1-11 paragraphs 5.e, 5.g) is verified present in the corpus.
- **Constraint Register Precision:** 38 valid, non-redundant rows scanned, achieving 100% precision (far above the 0.60 floor).