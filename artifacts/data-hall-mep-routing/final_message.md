### Coordination & Deliverable Summary: Data Hall MEP Routing (`hall_seed000_d000`)

#### Delivered Files
- `output/solution.py`: Headless, deterministic Python script building the coordinated IFC4 BIM model in ~8.7 s (limit 300 s) using `ifcopenshell` and `numpy`.
- `output/model.ifc`: Fully validated IFC4 data hall coordination model.
- `output/reconciliation.json`: Reconciled drawing notes, dimensions, elevations, clearances, and code rules from sheets A-101, A-301, A-601, A-602, M-101, E-101, and F-101.
- `/tmp/work/checklist.md`: Comprehensive deliverable and verification tracking checklist.
- `/tmp/work/notes.md`: Extracted drawing schedules, coordinates, elevations, and design decisions.
- `/tmp/work/package.py`: Automated build and verification pipeline.

---

### Key Technical Results & Gate Verification

1. **Schema Gate (IFC4 Compliance)**:
   - Evaluated with `ifcopenshell.validate.validate(..., express_rules=True)`: **0 errors / issues found**.
   - Project length units: `MILLIMETRE`.
   - Object placement: Metre translation matrices with SI conversion (`is_si=True`).
   - Project spatial hierarchy: `IfcProject` $\rightarrow$ `IfcSite` $\rightarrow$ `IfcBuilding` $\rightarrow$ `IfcBuildingStorey`.
   - Element typing and properties:
     - 128 Server Racks (`IfcFurniture` / `USERDEFINED` / `"Rack"`) with `Pset_DCM_Rack` (Type `C1` / `N1`, Tag, Facing rotation).
     - 22 CRAH Units (18 in-row `IfcEnergyConversionDevice` / `USERDEFINED` / `"CRAH"` + 4 perimeter CRAHs) with `Pset_DCM_CRAH`.
     - 6 PDUs (`IfcElectricDistributionBoard` / `USERDEFINED` / `"PDU"`) with `Pset_DCM_PDU`.
     - 6 Structural Columns (`IfcColumn` / `USERDEFINED` / `"Column"`).
     - 4 Containment Roofs (`IfcCovering` / `CEILING` / `"ContainmentRoof"`).
     - 79 Sprinkler Heads (`IfcFireSuppressionTerminal` / `SPRINKLER`) — 63 ceiling heads and 16 under-roof aisle heads.

2. **Clash Gate (Zero Hard Clashes)**:
   - 3D bounding-box and geometric clash testing across all 270 elements (columns, racks, CRAHs, PDUs, containment roofs, sprinklers, trays, busways, insulated pipes).
   - Solid overlap $> 2.0\text{ mm}$: **0 clashes found**.
   - Structural columns extend from finished floor ($0.0\text{ mm}$) to soffit ($+3600.0\text{ mm}$) as full-height obstructions; all MEP routes clear column boundaries by $\ge 36\text{ mm}$.
   - Chilled water pipe insulation ($25.4\text{ mm}$ radial, $168.3\text{ mm}$ outside diameter) is fully modelled and clash-free.

3. **Connectivity & Coverage Gates**:
   - **Telecom Cable Tray**: One continuous network from entry $(0.0, 10200.0)$ across all 6 rack rows (Rows A–F), covering $100\%$ of row lengths ($> 80\%$ required) within $2500\text{ mm}$.
   - **Power Busway**: One continuous network from entry $(0.0, 9400.0)$ across all 6 rack rows (Rows A–F), covering $100\%$ of row lengths within $2500\text{ mm}$.
   - **Chilled Water**: One continuous network from entry $(0.0, 9900.0)$ serving all 6 rack rows and reaching all 4 perimeter CRAHs via a dedicated perimeter header along $Y = 1200.0\text{ mm}$ ($\le 750\text{ mm}$ proximity, well within the $2500\text{ mm}$ limit).

4. **Code Compliance & Clearances**:
   - **Headroom**: Busway lower face at $+2605.0\text{ mm}$ and CHW lower insulation face at $+2765.85\text{ mm}$, both exceeding the minimum $2600.0\text{ mm}$ clear headroom.
   - **Sprinkler Deflector Clearance**: Ceiling sprinkler deflector plane is at $+3574.6\text{ mm}$. Maximum overhead MEP elevation is $+2934.15\text{ mm}$ (CHW top) and $+2752.0\text{ mm}$ (busway top), keeping $> 640\text{ mm}$ clear below deflectors ($460\text{ mm}$ required).
   - **PDU Dedicated Space**: Zero chilled water pipes enter the $1800\text{ mm}$ dedicated electrical zone above any PDU (CHW terminates at $X = 19500.0\text{ mm}$; PDUs begin at $X = 21000.0\text{ mm}$).
   - **Separation between Cable Tray & Busway**: Cable tray is routed in the access-floor plenum at $Z = -400.0\text{ mm}$ to $-273.0\text{ mm}$ per Sheet A-301 Detail 2 and ANSI/TIA-942-B 8.6.2 ($238\text{ mm}$ clear below floor panel underside, $500\text{ mm}$ clear above slab), maintaining $2878.0\text{ mm}$ vertical separation to overhead busways ($\ge 300\text{ mm}$ required).