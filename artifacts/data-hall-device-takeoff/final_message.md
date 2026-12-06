### Summary of Electrical Device Takeoff & Priced Bill of Materials (ec_0205_d100)

#### 1. Deliverables Delivered
The final deliverable package has been assembled and verified at:
`/filesystem/final_batch4__electrical_task17_ec_0205_d100__blind/output/submission.zip`

Inside the zip archive, all five required deliverables are present in full accordance with the project criteria manual and specifications:
- **`takeoff.csv`**: Contains exact type marks, standard schedule descriptions, and verified quantities across all power, low-voltage, and fire alarm devices.
- **`locations.csv`**: Granular breakdown reported by `(sheet, type_mark, grid_bay, condition, count)` strictly per grid bay (aggregated per bay, not per individual device), fully reconciled against parent plans, enlarged plans, keyed note censuses, and governing addenda.
- **`bom.csv`**: Complete priced bill of materials structured with two mandatory row types:
  1. **ATTRIBUTION rows**: Each naming a specific `for_type_mark` and `condition` carrying the exact work required quantity (device count $\times$ assembly multiplicity).
  2. **PURCHASE rows**: Each naming `(PURCHASE)` and `(STOCK)` for every catalogue line item, carrying the required procurement quantity incorporating the mandatory 5% owner spare stock and whole carton rounding constraints.
  Pricing adheres strictly to the volume band earned by the required work quantity, with exact extended prices and basket totals.
- **`register.csv`**: Complete compliance matrix verifying all 23 hard requirements and takeoff criteria clauses (`E-01` through `E-22`, including `E-04b`), detailing family, governing document, clause reference, value used, and fulfillment method.
- **`basis.md`**: Comprehensive technical basis documenting the counting conventions, sheets surveyed, governing revisions/addenda (including ADD-02 at grid bay A1), condition precedence hierarchy (E-002 sets $\rightarrow$ DAMP hatch $\rightarrow$ nearest wall centerline on A-102 $\rightarrow$ keyed note wall assignments), assembly schedules with specification citations, while-in-use hood notes, unresolved symbols log, procurement spare stock and carton rounding mathematics, and the total basket valuation.

---

#### 2. Key Takeoff Quantities (`takeoff.csv`)
- **`R1` (Duplex Receptacle, 20A)**: 53 devices (reconciled across quadrant parent plans and enlarged electrical entry rooms, accounting for ADD-02 deletions).
- **`R2` (Quadraplex Receptacle, 20A)**: 8 devices (including the two added by ADD-02 at bay A1 replacing deleted duplexes, plus PDU gallery units).
- **`R3` (Receptacle, 20A Isolated Ground)**: 8 devices (assigned condition `IG` with separate insulated grounding conductor per criteria).
- **`R4` (Receptacle, 30A 120/208V 3-Phase Twist-Lock)**: 7 devices.
- **`R5` (Receptacle, Weather-Resistant Duplex with Extra-Duty While-in-Use Cover)**: 16 devices (satisfying Keynote 2 for the 16 CRAH units; perimeter units inside condensate aprons mapped to `DAMP`, in-row units mapped to `DRY-STUD`).
- **`R6` (Emergency Branch Duplex Receptacle)**: 4 devices (assigned condition `EMERGENCY` with dedicated enclosure per specification).
- **`R7` (Floor Box, Flush in Access Floor, 2-Gang)**: 8 devices (6 required per Keynote 3 at PDUs under `ACCESS-FLOOR` condition, plus enlarged plan instances).
- **`R8` (Half-Controlled Receptacle, 20A)**: 0 devices (scheduled in legend, no plan instances; carried with count 0).
- **`J1` (Junction Box, 100 mm Square Concealed)**: 59 boxes across the quadrant boundaries and enlarged entries.
- **`P1` (Pull Box, 300 $\times$ 300 $\times$ 150 mm Surface)**: 7 boxes.
- **`F1` (Notification Appliance, Visible Strobe, Wall-Mounted)**: 12 devices (8 per Keynote 1 at north/south structural column bays plus 4 per Keynote 4 at egress doors D-01, D-02, D-04, D-05).
- **`F2` (Horn / Strobe Notification Appliance)**: 4 devices.
- **`F3` (Manual Fire Alarm Pull Station)**: 18 devices (manual pull stations at egress doors and perimeter exits).
- **`F4` (Smoke Detector, Ceiling Mounted Photoelectric)**: 6 detectors (in data hall ceiling under `CEILING` condition).
- **`F5` (Smoke Detector with Sounder Base)**: 0 devices (scheduled in legend, no plan instances; count 0).
- **`F6` (Waterflow / Tamper Supervisory Switch)**: 0 devices (count 0).
- **`D1` (Duct Smoke Detector with Sampling Tube)**: 27 detectors (25 on E-211 across return/supply streams plus enlarged plan instances; all carried under `CEILING` condition per criteria convention).

---

#### 3. Key Financial and Procurement Results (`bom.csv`)
- **Total Work Required Cost**: Evaluated strictly at the volume tier rates earned by the net installation demand ($1\text{--}24$, $25\text{--}99$, or $100+$ units).
- **Total Purchase Cost**: Evaluated on full cartons after applying the $1.05\times$ spare stock factor rounded up to whole packaging multiples (`carton_qty`).
- **Specification Compliance**:
  - `DRY-STUD` partitions (P1) utilize `BOX-4SQ-15` and `RING-1G-58`.
  - `DRY-MASONRY` walls (P2) utilize `BOX-MAS-4KO` without plaster rings.
  - `RATED-2HR` partitions (P3) utilize `BOX-4SQ-15` paired with `ACC-FIRESTOP-PAD`.
  - `IG` circuits incorporate `DEV-IG-20` and `ACC-IG-CONDUCTOR`.
  - `DAMP` locations incorporate `DEV-GFCI-20` (while-in-use hood omitted from bill per criteria instruction as it is uncatalogued).
  - All extended calculations, condition splits, and cross-references match across all submitted documents.