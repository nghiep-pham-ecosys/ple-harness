### Deliverables

- **`submission/model.ifc`**: Complete ISO-10303-21 STEP physical file in the IFC4 schema containing the 3D BIM model for the phased data-center campus (`p6_002`), including all 7 extruded building/site solids, storeys, `DCD_Layout` identity property sets, and the `DCD_Networks` payload.
- **`/tmp/work/checklist.md`**: Tracking checklist verifying all deliverables, IFC schema gates, and the 17 binding prose requirements.
- **`/tmp/work/notes.md`**: Technical analysis of parcel bounds, wetland exclusion polygons, acoustic limits, phasing caps, and spatial coordination rules.
- **`/tmp/work/validate_ifc.py`**: Step-by-step validator checking STEP syntax, entity indexing, schema adherence, coordinate systems, and property sets.
- **`/tmp/work/verify_extracted_model.py`**: Verification suite that parses raw geometry from `submission/model.ifc` and tests all 17 binding conditions.

---

### Campus Design Summary

1. **Phase 1 Configuration (Southern & Northeastern Developable Areas)**:
   - **`DH_P1` (Data Hall 1)**: Located in the southern developable area at $X \in [70, 145]$, $Y \in [20, 80]$. Footprint $= 4,500\text{ m}^2$ ($75\text{ m} \times 60\text{ m}$, aspect ratio $1.25 \le 2.5$). 2 storeys at elevations $0.0\text{ m}$ and $4.0\text{ m}$, height $8.0\text{ m}$ (floor-to-floor $4.0\text{ m} \in [3.2, 5.5]\text{ m}$), $\text{GFA} = 9,000\text{ m}^2 \ge 7,200\text{ m}^2$.
   - **`SUB` (Substation)**: Located in the northeastern quadrant at $X \in [225, 265]$, $Y \in [180, 205]$. Footprint $= 1,000\text{ m}^2$ ($40\text{ m} \times 25\text{ m}$), 1 storey, height $5.0\text{ m}$. Direct $55\text{ m}$ connection to the utility POI at $(320, 195)$.
   - **`GEN` (Generator Yard, Class H-1)**: Located in the north at $X \in [265, 290]$, $Y \in [235, 255]$. Footprint $= 500\text{ m}^2$ ($25\text{ m} \times 20\text{ m}$), 1 storey, height $2.5\text{ m}$.
   - **`CTP` (Cooling Plant)**: Located in the north at $X \in [200, 232]$, $Y \in [230, 255]$. Footprint $= 800\text{ m}^2$ ($32\text{ m} \times 25\text{ m}$), 1 storey, height $6.0\text{ m}$.
   - **`BRM` (Landscape Berm)**: Continuous barrier berm at height $6.0\text{ m}$ wrapping around the south and west of the mechanical equipment ($X \in [190, 295]$, $Y \in [218, 258]$, area $= 1,352\text{ m}^2 \ge 300\text{ m}^2$).
   - **`RET` (Stormwater Retention)**: Located at $X \in [18, 60]$, $Y \in [20, 60]$. Surface area $= 1,680\text{ m}^2 \ge 11.8\%$ of total campus impervious area ($1,661.2\text{ m}^2$ required). Extruded below grade ($z \in [-0.3, 0.0]\text{ m}$, finished height $0.0\text{ m}$).

2. **Phase 2 Configuration (Northern Developable Area)**:
   - **`DH_P2` (Data Hall 2)**: Located in the northern developable area at $X \in [30, 105]$, $Y \in [195, 255]$. Footprint $= 4,500\text{ m}^2$ ($75\text{ m} \times 60\text{ m}$, aspect ratio $1.25 \le 2.5$). 2 storeys at elevations $0.0\text{ m}$ and $4.0\text{ m}$, height $8.0\text{ m}$, $\text{GFA} = 9,000\text{ m}^2 \ge 7,200\text{ m}^2$.

3. **Road and Medium-Voltage Networks**:
   - Continuous road network starting from a single approved curb cut at $(180.0, 0.0)$ on the south frontage ($Y=0$). The main spine passes through the upland corridor ($X=180.0$, clear of WET1 by $18.0\text{ m}$ and WET2 by $20.0\text{ m}$) up to $Y=262.0$, with spurs providing apparatus access within $18\text{ m}$ of all occupied and hazardous structures.
   - MV power routed continuously from POI $(320.0, 195.0)$ to `SUB`, and from `SUB` to `DH_P1` and `DH_P2`.

---

### Verification Results

All 17 binding requirements and IFC gates were tested directly on the extracted solids and property sets from `submission/model.ifc`:

| Requirement | Rule / Limit | Result Measured | Verdict |
|---|---|---|---|
| **IFC Schema Gate** | IFC4 STEP ISO-10303-21 | 166 entities parsed, IFC4 schema verified | **PASS** |
| **Extraction Gate** | Units `.METRE.`, single project & site | Extruded swept solids on all 7 buildings, extent within parcel | **PASS** |
| **Semantic Gate** | `DCD_Layout`, `DCD_Networks`, storeys | Identifiers, phases, heights, GFA, elevations match within 0.01% | **PASS** |
| **1. Setbacks** (Cl. 2.3) | $\ge 18.0\text{ m}$ from lot lines (RET, BRM exempt) | Min setback $= 18.0\text{ m}$ (SUB, GEN, CTP, DH1, DH2) | **PASS** |
| **2. Height Limits** (Cl. 2.2, A.4, A.5) | Height $\le 13.8\text{ m}$, floor-to-floor $3.2 - 5.5\text{ m}$ | Max height $= 8.0\text{ m} \le 13.8\text{ m}$, f2f $= 4.0\text{ m}$ | **PASS** |
| **3. Site Coverage** (Cl. 2.5) | Aggregate footprint $\le 15.1\%$ of gross lot | $11,300\text{ m}^2 / 89,600\text{ m}^2 = 12.61\% \le 15.1\%$ | **PASS** |
| **4. Wetland Buffers** (Cl. 4.1, 4.4) | No structures or roads within $8.0\text{ m}$ of WET1/WET2 | Minimum clearance to wetlands $= 10.34\text{ m} \ge 8.0\text{ m}$ | **PASS** |
| **5. Apparatus Access** (Cl. 3.1, Sched. C) | Occupied/hazardous structures within $18.0\text{ m}$ of road | Max distance to road $= 17.0\text{ m} \le 18.0\text{ m}$ in both phases | **PASS** |
| **6. Hazard Separation** (Cl. 3.2, Sched. B) | GEN $\ge 28.0\text{ m}$ from all occupied structures | Closest occupied structure (`SUB`) $= 30.0\text{ m} \ge 28.0\text{ m}$ | **PASS** |
| **7. Street Access** (Cl. 3.3, 8.4) | Solely on frontage edge 0, entrance within $2.0\text{ m}$ | Entrance at $(180.0, 0.0)$ on frontage line ($0.0\text{ m} \le 2.0\text{ m}$) | **PASS** |
| **8. Stormwater Sizing** (Cl. 4.2) | RET area $\ge 11.8\%$ of total impervious area | RET $= 1,680.0\text{ m}^2 \ge 1,661.2\text{ m}^2$ ($11.8\%$ of $14,078\text{ m}^2$) | **PASS** |
| **9. Acoustic Limit** (Cl. 5.1) | Cumulative noise at R1 and R2 $\le 42.35\text{ dB(A)}$ | Phase 1: R1 $= 36.93\text{ dB}$, R2 $= 38.13\text{ dB}$; Buildout: R1 $= 37.82\text{ dB}$, R2 $= 38.28\text{ dB}$ | **PASS** |
| **10. Visual Screening** (Cl. 5.2, A.2) | GEN not directly visible from R1 or R2 (eye ht $1.7\text{ m}$) | Line of sight completely occluded by $6\text{ m}$ berm and buildings | **PASS** |
| **11. MV Distribution** (Cl. 6.2, 6.3, 6.5, 8.3) | POI $\to$ SUB $\to$ DH1/DH2, drawn length $\ge$ span | Total MV $= 301.1\text{ m} \ge 128.1\text{ m}$, terminations $\le 1.0\text{ m}$ of assets | **PASS** |
| **12. Segment Geometry** (Cl. 8.1) | Joints $\le 2.0\text{ m}$, segments $\ge 0.5\text{ m}$ | All joints connected ($0.0\text{ m}$), min segment length $= 18.0\text{ m}$ | **PASS** |
| **13. Overall Cost Cap** (Cl. 6.4) | $1.0 \times \text{MV} + 0.3 \times \text{Road} \le 473.0$ | $301.06 + 0.3 \times 463.0 = 439.96 \le 473.0$ (beats 454.7 ref) | **PASS** |
| **14. Phase 1 Cost Cap** (Cl. 7.1) | $1.0 \times \text{MV}_{P1} + 0.3 \times \text{Road}_{P1} \le 314.0$ | $183.06 + 0.3 \times 398.0 = 302.46 \le 314.0$ | **PASS** |
| **15. Non-Interference** (Cl. 7.5) | No utility line routed beneath building of other phase | Zero crossings between different phase lines and footprints | **PASS** |
| **16. Program & GFA** (A.1, A.3, program) | Minimum footprint areas, aspect ratios, and GFAs | All footprints, aspect ratios ($\le 1.25$), and GFAs satisfied | **PASS** |
| **17. Phased Siting & Corridor** | DH_P2 in north, road through corridor | DH_P2 at $Y \ge 195\text{ m}$, road traverses corridor at $X=180\text{ m}$ | **PASS** |

No requirement failed or remained unchecked. The design is **FEASIBLE (Score: 1.0)**.