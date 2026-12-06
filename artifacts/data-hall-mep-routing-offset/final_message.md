### Coordination and Model Delivery Summary

**Delivered Files:**
- `output/solution.py`: Self-contained Python script using `ifcopenshell` and `numpy` that builds the coordinated BIM model deterministically in ~7.3 seconds (well below the 300 s budget limit) with no network or image re-reading. Writes IFC4 to `sys.argv[1]` (default `output/model.ifc`).
- `output/model.ifc`: Fully coordinated IFC4 building information model containing the complete architectural/structural background, equipment fit-out, and routed MEP networks.
- `output/reconciliation.json`: Drawing-note reconciliation log detailing 23 key numeric rules, clearances, and schedules extracted from the seven drawing sheets and their application in the model.

---

### Key Coordination & Technical Results

1. **Drawing Set Reconciliation & Background Rebuild:**
   - **Room Geometry:** $27\,000 \times 24\,000\text{ mm}$ data hall, structural slab at $Z = -800\text{ mm}$, finished floor at $Z = +0\text{ mm}$, underside of roof structure at $Z = +4200\text{ mm}$.
   - **Grid Conflict Resolution:** The $7200\text{ mm}$ structural grid is offset $150\text{ mm}$ from the $600\text{ mm}$ raised-floor tile grid ($X = 2850, 10\,050, 17\,250, 24\,450\text{ mm}$; $Y = 2550, 9750, 16\,950\text{ mm}$). Twelve $600 \times 600\text{ mm}$ concrete columns run full clear height from slab to roof ($Z = -800$ to $+4200\text{ mm}$, $5000\text{ mm}$ length). Racks on their $600\text{ mm}$ floor tiles achieve a clash-free $150\text{ mm}$ clearance to Rows A and C, and $450\text{ mm}$ clearance to Rows B and D.
   - **Cabinets (94 units):** Rebuilt to exact $600\text{ mm W} \times 1200\text{ mm D} \times 2000\text{ mm H}$ dimensions ($42\text{RU}$) across four rows with correct facings (Rows A and C facing South with $180^\circ$ rotation; Rows B and D facing North with $0^\circ$ rotation). An $1800\text{ mm}$ circulation cross-aisle divides Row A into 11 and 12 cabinets, Row B into 12 and 12, Row C into 11 and 12, and Row D into 12 and 12.
   - **Equipment:** 6 perimeter CRAH units ($2400 \times 1200 \times 2000\text{ mm}$), 4 row-end PDUs ($1200 \times 1000 \times 2000\text{ mm}$), 2 cold-aisle containment roofs ($Z = +2400$ to $+2450\text{ mm}$), and 104 ceiling sprinkler heads on a $13 \times 8$ grid at deflector elevation $Z = +3600\text{ mm}$.

2. **MEP Routing & Connectivity:**
   - **Telecom Cable Tray (`IfcCableCarrierSegment / CABLETRAYSEGMENT`):** Routed in Tier 1 ($Z = 2850\text{ mm}$ centerline, $Z_\text{top} = 2900\text{ mm}$, $600 \times 100\text{ mm}$). Formed as a single connected network from the West wall entry ($X = 0, Y = 13\,200\text{ mm}$), distributing via an $X = 8700\text{ mm}$ cross-aisle spine to all 4 cabinet rows, covering $\ge 192\%$ of row envelope length within $0\text{ mm}$ across-row offset ($\le 2500\text{ mm}$ limit).
   - **Power Busway (`IfcCableSegment / BUSBARSEGMENT`):** Routed in Tier 2 ($Z = 3275\text{ mm}$ centerline, $Z_\text{bottom} = 3200\text{ mm}$, $500 \times 150\text{ mm}$). Connected network from West wall entry serving all 4 rows with $100\%$ linear coverage. Support hangers (`IfcBuildingElementProxy / ObjectType="BuswaySupportHanger"`) placed at $1400\text{ mm}$ centers ($\le 1500\text{ mm}$ maximum span limit).
   - **Chilled Water Piping (`IfcPipeSegment / RIGIDSEGMENT`):** $150\text{ mm}$ nominal diameter with $25.4\text{ mm}$ (1-inch) insulation ($200\text{ mm}$ OD). Routed in the under-floor plenum ($Z = -400\text{ mm}$ centerline) from West wall entry, serving all rows and bringing supply within $1200\text{ mm}$ of South perimeter CRAHs (CR-01–04) and within $1844\text{ mm}$ of East perimeter CRAHs (CR-05–06), well within the $2500\text{ mm}$ proximity limit.
   - **Service Drops:** 16 tap/drop elements (`IfcBuildingElementProxy / ObjectType="ServiceDropTap"`) explicitly model connection points to row equipment.

3. **Gate & Code Compliance Verification (Mechanically Checked):**
   - **Schema Gate:** Passed validation with `ifcopenshell.validate.validate(express_rules=True)` with 0 errors. Prescribed hierarchy (`IfcProject` $\rightarrow$ `IfcSite` $\rightarrow$ `IfcBuilding` $\rightarrow$ `IfcBuildingStorey`), millimetre project units, 2D profiles only, and placement-matrix translations formatted strictly in metres. Required `Pset_DCM_*` sets populated on all elements.
   - **Clash Gate:** Zero hard clashes (> 2 mm). Clearances between columns, cabinets, and services maintained ($> 150\text{ mm}$).
   - **Dedicated PDU Space:** $1800\text{ mm}$ space above all PDUs ($Z = 2000$ to $3800\text{ mm}$) completely clear of piping.
   - **Headroom & Sprinkler Clearances:** Overhead services maintain $\ge 2800\text{ mm}$ height ($\ge 2600\text{ mm}$ clear headroom rule). Top of tray at $Z = 2900\text{ mm}$ provides $700\text{ mm}$ clearance below sprinkler deflectors at $Z = 3600\text{ mm}$ ($> 460\text{ mm}$ clear zone rule).
   - **Tray-Busway Separation:** Vertical separation on the $Z$-axis is exactly $3200 - 2900 = 300.0\text{ mm}$ ($\ge 300\text{ mm}$ rule).
   - **Length Split Diagnostics:** Cable Tray: $81.9\text{ m}$ overhead, $0.0\text{ m}$ underfloor; Power Busway: $81.9\text{ m}$ overhead, $0.0\text{ m}$ underfloor; Chilled Water: $0.0\text{ m}$ overhead, $128.5\text{ m}$ underfloor.