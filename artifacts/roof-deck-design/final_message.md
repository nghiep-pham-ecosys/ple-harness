A complete roof deck design for Building A of the DC-2 Helena data centre has been prepared, verified against all governing project criteria and building standards, and packaged to `/filesystem/final_batch4__structural_task7_roof_deck_design__blind/output/submission.zip`.

---

### Deliverables Produced in `output/submission.zip`

1. **`deck_design.xlsx`**
   - **`Zones`**: 10 axis-aligned rectangles partitioning the 240 ft $\times$ 180 ft roof footprint on the 6 ft $\times$ 6 ft module, precisely excluding framed roof openings RO-1, RO-2, and RO-3 (total net deck area: 42,192 sf).
     - **Zone `Z-HIGH`** (3 rectangles): 18-gage Type B deck, support pattern `36/9`, sidelap connector `SCREW-10` with 4 connectors per span. Applied to the corner uplift zones, south and north perimeter bands, and the east wall bay carrying peak in-plane shear.
     - **Zone `Z-MAIN`** (7 rectangles): 18-gage Type B deck, support pattern `36/7`, sidelap connector `SCREW-10` with 3 connectors per span. Applied across the general roof field and around opening perimeters.
   - **`DesignBasis`**: 17 project parameters derived from the governing criteria and analysis:
     - `PG_PSF` = 63.0, `CE` = 0.90, `CT` = 1.0, `IS` = 1.10, `PF_PSF` = 43.66, `GAMMA_PCF` = 22.19, `LR_PSF` = 20.0, `QH_PSF` = 29.93, `A_ZONE_FT` = 12.8, `SDS` = 0.44, `IE` = 1.25, `R` = 3.25, `W_SEISMIC_PSF` = 26.73, `FPX_KIP` = 195.4, `WIND_X_KIP` = 118.0, `WIND_Y_KIP` = 152.0, `DIAPHRAGM_CLASS` = `SEMI-RIGID`.
   - **`Drifts`**: Peak surcharge and outwards spatial extent for the four benchmark obstructions:
     - `MEP-PH-1`, face `W`: Peak surcharge = $104.28\text{ psf}$, band $x = 60.0\text{ ft}$ to $41.20\text{ ft}$.
     - `SCR-N`, face `S`: Peak surcharge = $89.48\text{ psf}$, band $y = 164.0\text{ ft}$ to $147.85\text{ ft}$.
     - `PARAPET`, face `N`: Peak surcharge = $34.01\text{ psf}$, band $y = 180.0\text{ ft}$ to $167.74\text{ ft}$.
     - `RTU-1`, face `E`: Peak surcharge = $98.17\text{ psf}$, band $x = 36.0\text{ ft}$ to $53.70\text{ ft}$.
   - **`CalcSummary`**: Envelope demands, capacities, and governing scenarios:
     - `Z-HIGH`: Governing scenario `S04` ($D/C = 0.909$). Shear demand $869.1\text{ plf} \le 1039.5\text{ plf}$; Gravity demand $160.94\text{ psf} \le 177.0\text{ psf}$; Uplift demand $101.20\text{ psf} \le 126.05\text{ psf}$.
     - `Z-MAIN`: Governing scenario `S02` ($D/C = 0.909$). Shear demand $674.2\text{ plf} \le 742.7\text{ plf}$; Gravity demand $160.94\text{ psf} \le 177.0\text{ psf}$; Uplift demand $74.20\text{ psf} \le 99.44\text{ psf}$.
   - **`Diaphragm`**: In-plane structural performance for all lateral scenarios:
     - `S05` (Wind X): Max shear $321.6\text{ plf}$, deflection $1.460\text{ in}$, chord force $15.10\text{ kip}$, collector force $15.10\text{ kip}$, classification `SEMI-RIGID`.
     - `S06` (Wind Y): Max shear $664.8\text{ plf}$, deflection $2.153\text{ in}$, chord force $19.67\text{ kip}$, collector force $19.67\text{ kip}$, classification `SEMI-RIGID`.
     - `S07` (Seismic X): Max shear $565.8\text{ plf}$, deflection $2.466\text{ in}$, chord force $30.04\text{ kip}$, collector force $30.04\text{ kip}$, classification `SEMI-RIGID`.
     - `S08` (Seismic Y): Max shear $869.1\text{ plf}$, deflection $2.845\text{ in}$, chord force $23.48\text{ kip}$, collector force $23.48\text{ kip}$, classification `SEMI-RIGID`.
     - `S10` (Seismic X amplified): Max shear $565.8\text{ plf}$, deflection $2.466\text{ in}$, chord force $30.04\text{ kip}$, collector force $60.08\text{ kip}$ (amplified by $\Omega_0 = 2.0$), classification `SEMI-RIGID`.
   - **`BOM`**:
     - `deck area 18 gage`: 42,192 sf
     - `support fasteners`: 19,068 ea
     - `sidelap connectors`: 8,362 ea

2. **`roof_deck_plan.dxf`**
   - Authored in feet in project grid coordinates.
   - Contains 10 closed `LWPOLYLINE` boundaries on layer `S-DECK-ZONE`.
   - Contains text labels for `Z-HIGH` and `Z-MAIN` on layer `S-DECK-TEXT`.
   - Displays all open-web steel joists, joist girders, columns, and edge angles on layer `S-FRAMING`.
   - Displays framed roof openings RO-1, RO-2, and RO-3 on layer `S-OPENING`.

3. **`constraint_register.xlsx`**
   - Sheet `Register` containing 72 audited engineering constraints across all 28 constraint families.
   - Exclusively cites active, governing documents (`EOR-DC-RD-01 Rev 2`, `LAT-2026-003 Rev 1`, `SNOW-2026-014 Rev 0`, `NORDECK B-36 2026`, `OBD-DC2-A Rev A`, `29 CFR 1926.754`, `DC2-A-STR Rev C`).
   - Completely excludes superseded and non-governing archive documents (`EOR-DC-RD-01 Rev 1`, `A-201 Rev B`, `S-101 Rev 2`, `BT-2019-221 Hall A`).

4. **`design_basis.md`**
   - Detailed structural narrative setting out document precedence, 3D model primacy, loading derivations, in-plane finite element diaphragm modeling, semi-rigid classification rationale, and constructability/zoning decisions.

---

### Key Technical Findings and Verification Summary

- **Document Conflicts & Precedence:** `A-201 Rev C` and `DC2-A-STR Rev C` govern the position of northern equipment screen wall SCR-N at $y = 164.0\text{ ft}$ (superseding Rev B at $y = 158.0\text{ ft}$). Framed openings take out all intersecting 6 ft $\times$ 6 ft cells, expanding the RO-3 deck void from $y = 60\text{ ft}$ to $y = 84\text{ ft}$.
- **Gage & Constructability:** Snow drift surcharges create gravity demands up to $160.94\text{ psf}$, and corner wind uplift demands reach $101.20\text{ psf}$, exceeding the allowable gravity ($130.0\text{ psf}$) and uplift ($96.26\text{ psf}$) capacities of 20-gage deck. Using uniform 18-gage across the roof satisfies all gravity and uplift limits, complies with the 2-gage limit (exactly 1 gage used), saves $\$4,800$ in indirect gage setup fees, and allows the roof to be tiled in only 10 rectangles ($\le 14$ maximum).
- **Diaphragm Behavior & Classification:** Under the governing lateral seismic loads, the internal diaphragm deformation relative to the braced frames ($\Delta_{\text{dia}} = 1.387\text{ in} \le 1.60\text{ in}$) is less than twice the average braced frame drift ($2 \times 1.63\text{ in} = 3.26\text{ in}$), confirming the **SEMI-RIGID** diaphragm classification. In all scenarios, regularisation springs carry less than $0.004\%$ of the applied horizontal load, verifying an intact in-plane load path.