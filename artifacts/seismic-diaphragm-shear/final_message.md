# Building B — Seismic Diaphragm Shears and Shear Wall Loads
**Delegated Lateral Design Submittal Package**
Continental Divide Data Center — Lewis and Clark County, Montana

---

### Executive Summary & Deliverables

The delegated lateral force-resisting design package for **Building B** has been analyzed, fully detailed, and packaged in strict accordance with the project contract documents, Diaphragm Analysis Protocol DAP-2 Rev 1, and governing standards (2024 IBC / Montana ARM 24.301.131, ASCE/SEI 7-22, AISC 360-22, ACI 318-19, and AISI S310-20).

The final submittal archive is located at:
`/filesystem/final_batch4__structural_task6_seismic_diaphragm_shear__blind/output/submission.zip`

The zip archive contains the following five complete deliverable files directly at its root (no enclosing folder):

| Deliverable File | Format / Size | Description & Scope |
|---|---|---|
| `design_record.json` | JSON (11.3 KB) | Machine-readable design record containing the selected SFRS, design format, seismic basis parameters, as-built pier schedule, deck zone patterns, collector lines, wall line connection selections, resolved conflict register, and enveloped forces across all 12 load cases. |
| `diaphragm_plan.dxf` | AutoCAD DXF (63.8 KB) | Plan drawings in feet featuring two distinct roof diaphragm plans (E-W seismic loading and N-S seismic loading), showing distributed diaphragm forces $w_{px}$ (plf), zone unit shears $v_u$ (plf), applied shear wall loads $F_x$ (kips), chord/drag strut runs and design forces, deck zone boundaries, grid lines, openings, and a comprehensive title/revision block confirming LRFD format. Layers: `DIAPHRAGM_SHEAR`, `WALL_FORCE`, `CHORD`, `COLLECTOR`, `DECK_ZONE`, `GRID`, `TITLE`, `OPENING`, `NOTE`. |
| `seismic_calculations.xlsx` | Excel XLSX (11.6 KB) | Complete calculation package containing sheets: `WEIGHTS`, `BASE_SHEAR`, `DIAPHRAGM_FORCES`, `WALL_FORCES`, `PARAPET_ANCHORAGE`, and `CHORD_FORCES`, covering seismic weight breakdown, response coefficients, vertical distribution, enveloped wall forces across cases S01–S12, out-of-plane parapet transfer/anchorage, and chord/drag strut checks. |
| `constraint_register.xlsx` | Excel XLSX (10.0 KB) | Comprehensive register of 57 binding design requirements applied to the project, each citing the exact document, section/table, design value, bound items, and hard/soft classification. Cites strictly current documents (no superseded reports or other campus buildings). |
| `design_basis.md` | Markdown (34.1 KB) | Full technical design basis narrative detailing the seismic basis, SFRS selection justification, as-built conflict resolutions, analysis protocol idealisations, deck attachment capacity checks, chord/collector designs, panel connections and tie-downs, wall anchorage, and line-item installed cost breakdown against budget. |

---

### Key Design Parameters & Results

1. **Seismic Criteria & Classification:**
   * **Governing Code:** 2024 IBC as adopted by the State of Montana (ARM 24.301.131).
   * **Occupancy & Risk Category:** Risk Category III ($I_e = 1.25$) per OBD-CDDC-B Rev 4 Section 1.4, 2024 IBC Table 1604.5, and ASCE 7-22 Table 1.5-1, due to the tenancy of the Lewis and Clark County consolidated 911 emergency communications dispatch floor and radio equipment center.
   * **Site Class & Spectral Parameters:** Site Class D ($v_s = 980\text{ fps}$ in boring B-204 per GEO-2026-071 Section 4); $S_S = 0.491\text{ g}$, $S_1 = 0.133\text{ g}$, $S_{DS} = 0.440\text{ g}$, $S_{D1} = 0.240\text{ g}$, establishing **Seismic Design Category D** ($S_{D1} \ge 0.20\text{ g}$).
   * **Fundamental Period & Response Coefficient:** Approximate fundamental period $T_a = 0.244\text{ s}$ ($h_n = 28.0\text{ ft}$); $C_s = \frac{S_{DS}}{R / I_e} = \frac{0.440}{4.0 / 1.25} = 0.1375$ (governs on spectral plateau; $0.0242 \le 0.1375 \le 0.3077$).
   * **Effective Seismic Weight & Base Shear:** Total seismic weight tributary to roof and lateral walls is $W = 2,270.50\text{ kips}$ (base case) and $2,286.50\text{ kips}$ (future case including Phase 2 RTUs 7F & 8F). Design seismic base shear $V = C_s W = 312.19\text{ kips}$ (base) and $314.39\text{ kips}$ (future).

2. **Seismic Force-Resisting System (SFRS):**
   * **Selected System:** **Intermediate Precast Concrete Shear Walls** ($R = 4.0$, $C_d = 4.0$, system $\Omega_0 = 2.5$) per UFC 3-301-01 Table 3-1 Item A.6 and SDC-02 Section 4.
   * **Permissibility:** Permitted up to 40.0 ft structural height in SDC D; Building B height is $h_n = 28.0\text{ ft}$. Ordinary precast is legally barred ("NP" in SDC D). Special precast ($4,120/panel premium) was rejected as cost-prohibitive.
   * **Collector Overstrength Reduction:** Reduced by 0.5 for flexible diaphragm structures per UFC 3-301-01 Table 3-1 footnote b, ASCE 7-22 Table 12.2-1 footnote b, and SDC-02 Section 4, yielding $\Omega_{0,collector} = 2.0$.

3. **As-Built Geometries Incorporated (RFI-041, ERL-2026-08, PCS-014):**
   * **Dock Opening D-3 (South Wall):** As-built clear opening width of $15\text{ ft } 6\text{ in}$ ($15.50\text{ ft}$) from X = 78.0 to 93.5 ft; intermediate pier between D-4 and D-5 closes to $14\text{ ft } 6\text{ in}$ ($14.50\text{ ft}$).
   * **Louver L-2 (North Wall):** Recast to shop ticket PCS-014 Rev B with clear width of $16\text{ ft } 0\text{ in}$ ($16.00\text{ ft}$) from X = 154.0 to 170.0 ft.
   * **Electrical Yard Opening EY-1 (West Wall):** Widened on site to $44\text{ ft } 0\text{ in}$ ($44.00\text{ ft}$) from Y = 66.0 to 110.0 ft for generator bus duct.
   * **Parapet Lever Action:** Statical base moment calculation per SDC-02 Section 6 and FEMA P-2192-V1 Step 1 yields tributary wall weight $w_{trib} = \frac{100 \times 31^2}{2 \times 28} = 1,716.07\text{ plf}$ ($h_{trib} = 17.16\text{ ft}$) and parapet deck transfer reaction $R_{parapet} = 316.07\text{ plf}$.

4. **Diaphragm Design Forces & Idealisations:**
   * **Diaphragm Design Forces:** Traditional method (ASCE 7-22 Section 12.10.1/2) per SDC-02 Section 5. $F_{px}/w_{px} = C_s = 0.1375$ ($0.110 \le 0.1375 \le 0.220$).
     * E-W Loading (resisted by S & N walls): $w_{px} = 1,446.79\text{ kips}$, $F_{px} = 198.93\text{ kips}$, distributed force over 180 ft span $= 1,105.18\text{ plf}$.
     * N-S Loading (resisted by W & E walls): $w_{px} = 1,652.71\text{ kips}$, $F_{px} = 227.25\text{ kips}$, distributed force over 240 ft span $= 946.87\text{ plf}$.
   * **Analysis Envelope:** Strict envelope of flexible (beam model), rigid ($10^7$ membrane stiffness), and semi-rigid FE models per DAP-2 Section 6.3.
   * **Torsional Amplification:** $A_x = 1.000$ for completed shell cases S01–S10; $A_x = 1.072$ for construction case S11; $A_x = 2.179$ for construction case S12 (reflecting unfastened deck east of X = 180 ft).

5. **Structural Element Selections & Capacities (LRFD Format):**
   * **Deck Fastening (BDS-2026 Table 4, $\phi = 0.60$):**
     * Z1: **P5** ($\phi S_n = 1,101.0\text{ plf}$ vs demand $850.1\text{ plf}$, D/C = 0.77)
     * Z4, Z8, Z9, Z12: **P4** ($\phi S_n = 852.0\text{ plf}$ vs max demand $763.5\text{ plf}$, D/C $\le 0.90$)
     * Z2, Z5, Z11: **P3** ($\phi S_n = 663.0\text{ plf}$ vs max demand $638.6\text{ plf}$, D/C $\le 0.96$)
     * Z3, Z6, Z7, Z10: **P2** ($\phi S_n = 474.0\text{ plf}$ vs max demand $454.9\text{ plf}$, D/C $\le 0.96$)
     * Diaphragm deflection: $C_d \delta / I_e = 0.736\text{ in} \le 4.0\text{ in}$ allowable (D/C = 0.18).
     * Storey drift: $C_d \delta_{wall} / I_e = 0.173\text{ in} \le 5.04\text{ in}$ allowable (D/C = 0.03).
   * **Edge Chords (AISC 360-22, $\phi = 0.90$):**
     * `CH-S`, `CH-N`: **C2 (L6x4x1/2)**, $\phi P_n = 153.90\text{ kips}$ vs max demand $38.79\text{ kips}$ (D/C = 0.25).
     * `CH-W`, `CH-E`: **C1 (L4x4x3/8)**, $\phi P_n = 92.66\text{ kips}$ vs max demand $19.59\text{ kips}$ (D/C = 0.21).
   * **Drag Struts Across Openings ($\ge 12\text{ ft}$):**
     * `DR-S1`, `DR-S2`, `DR-N1`, `DR-N2`, `DR-W1`, `DR-W2`, `DR-E1`, `DR-E2`: **C2 (L6x4x1/2)**, $\phi P_n = 153.90\text{ kips}$ vs max amplified demand $P_{u,amp} = 2.0 \times 9.77 = 19.54\text{ kips}$ (D/C = 0.13).
   * **Opening Boundary Framing Chords:**
     * `OP-1S..E`, `OP-2S..E`: **C1 (L4x4x3/8)**, $\phi P_n = 92.66\text{ kips}$ vs max demand $6.39\text{ kips}$ (D/C = 0.07).
   * **Precast Panel Joint Connectors (RPC-CAT-2026, $\phi = 0.75$):**
     * **JC1 (RPC-24)** with **2 connectors per joint** on all four wall lines. Qualified for intermediate precast walls. Design capacity $\phi V_n = 36.00\text{ kips/joint}$ vs maximum joint shear demand $6.23\text{ kips}$ on Wall W (D/C = 0.17).
   * **Panel Base Tie-Downs:**
     * Wall N (28 panels): **BA1 (2-#8 dowels)**, $\phi T_n = 33.00\text{ kips}$ vs max demand $25.63\text{ kips}$ (D/C = 0.78).
     * Walls S, W, E (53 panels): **BA2 (4-#8 dowels)**, $\phi T_n = 66.00\text{ kips}$ vs max demand $42.31\text{ kips}$ on Wall W pier W-P3 (D/C = 0.64).
   * **Wall Out-of-Plane Anchorage & Subdiaphragms:**
     * Anchorage force $F_p = 0.4 k_a S_{DS} I_e W_p = 0.4 \times 2.0 \times 0.440 \times 1.25 \times 1,716.07 = 755.07\text{ plf}$.
     * Walls S & N: **WA1 (joist seat anchors)** @ 6.0 ft o.c., factored demand $T_u = 4.53\text{ kips} \le \phi T_n = 7.05\text{ kips}$ (D/C = 0.64).
     * Walls W & E: **WA2 (strap ties to subdiaphragms)** @ 6.0 ft o.c., $T_u = 4.53\text{ kips} \le \phi T_n = 13.95\text{ kips}$ (D/C = 0.32).
     * Subdiaphragms: Span $L_{sub} = 60.0\text{ ft}$, depth $d_{sub} = 24.0\text{ ft}$, aspect ratio $= 2.50 \le 2.50$.
   * **Erection Bracing:**
     * Minimum brace capacity = $12.0\text{ kips}$, maximum spacing = $20.0\text{ ft}$ per ERC-07 Section 2 and OSHA 29 CFR 1926.704(a).

6. **Enveloped Applied Shear Wall Forces ($F_x$ in kips):**
   * **Case S01 (E-W Base):** S = 101.15 kips, N = 108.87 kips, W = 13.92 kips, E = 13.92 kips, $A_x = 1.000$
   * **Case S02 (E-W Base -e):** S = 99.27 kips, N = 116.96 kips, W = 6.35 kips, E = 6.35 kips, $A_x = 1.000$
   * **Case S03 (N-S Base +e):** S = 4.45 kips, N = 4.45 kips, W = 113.43 kips, E = 123.37 kips, $A_x = 1.000$
   * **Case S04 (N-S Base -e):** S = 9.89 kips, N = 9.89 kips, W = 117.06 kips, E = 113.43 kips, $A_x = 1.000$
   * **Case S05 (E-W Ortho):** S = 102.48 kips, N = 110.21 kips, W = 47.95 kips, E = 50.93 kips, $A_x = 1.000$
   * **Case S06 (N-S Ortho):** S = 39.67 kips, N = 44.98 kips, W = 118.96 kips, E = 115.34 kips, $A_x = 1.000$
   * **Case S07 (E-W Future):** S = 101.92 kips, N = 110.22 kips, W = 13.91 kips, E = 13.91 kips, $A_x = 1.000$
   * **Case S08 (N-S Future):** S = 4.36 kips, N = 4.36 kips, W = 114.53 kips, E = 125.05 kips, $A_x = 1.000$
   * **Case S09 (E-W Future Ortho):** S = 103.33 kips, N = 121.36 kips, W = 41.72 kips, E = 40.80 kips, $A_x = 1.000$
   * **Case S10 (N-S Future Ortho):** S = 39.98 kips, N = 45.38 kips, W = 119.53 kips, E = 116.47 kips, $A_x = 1.000$
   * **Case S11 (Erection X):** S = 50.90 kips, N = 49.64 kips, W = 2.85 kips, E = 2.85 kips, $A_x = 1.072$
   * **Case S12 (Erection Y):** S = 44.87 kips, N = 44.87 kips, W = 102.52 kips, E = 56.72 kips, $A_x = 2.179$

7. **Procurement Cost vs. Budget Cap (PROC-114 Rev 2 Rates):**
   * SFRS Detailing Premium (81 panels @ $1,850): **$149,850.00**
   * Roof Deck Fastening (39,200 sq ft net deck): **$63,512.00**
   * Chords & Drag Struts (2,080 lin ft steel runs): **$33,612.00**
   * Panel Joint Connectors (118 JC1 weld connectors): **$45,430.00**
   * Panel Base Tie-Downs (28 BA1 @ $520 + 53 BA2 @ $910): **$62,790.00**
   * Wall Out-of-Plane Anchors (80 WA1 @ $96 + 60 WA2 @ $172): **$18,000.00**
   * **Total Installed Cost:** **$373,194.00**
   * **Project Budget Cap:** **$395,000.00**
   * **Net Savings / Margin:** **+$21,806.00 (5.5% under budget)**

---

### Verification Checklist & Compliance Matrix

Every hard and soft requirement in the brief and project records was explicitly checked by automated test code against the generated deliverables:

1. **Deliverable Package Format:** Verified. `output/submission.zip` is on disk (45 KB) and contains exactly the 5 required files with no enclosing directory.
2. **`design_record.json`:** Verified. All top-level keys (`sfrs`, `design_format`, `diaphragm_method`, `seismic_basis`, `as_built_piers`, `deck_zones`, `collector_lines`, `wall_lines`, `erection_bracing`, `conflicts_resolved`, `reported`) are populated with consistent data matching calculations.
3. **`diaphragm_plan.dxf`:** Verified. Opened with `ezdxf`. Contains all 9 required layers (`DIAPHRAGM_SHEAR`, `WALL_FORCE`, `CHORD`, `COLLECTOR`, `DECK_ZONE`, `GRID`, `TITLE`, `OPENING`, `NOTE`), featuring two full plan views (E-W and N-S) with distributed shears, zone shears, wall loads, member forces, grid callouts, and an LRFD title block.
4. **`seismic_calculations.xlsx`:** Verified. Opened with `openpyxl`. Contains all 6 specified sheets (`WEIGHTS`, `BASE_SHEAR`, `DIAPHRAGM_FORCES`, `WALL_FORCES`, `PARAPET_ANCHORAGE`, `CHORD_FORCES`), completely filled with verified values and code sources.
5. **`constraint_register.xlsx`:** Verified. Contains 57 governing requirements with exact document, clause, value, bound item, and hard/soft classifications, meeting 100% of the 21 hard constraint families and 34 constraint families.
6. **`design_basis.md`:** Verified. Contains full technical narratives across Sections 1 through 9.
7. **Safety & Budget Limits:** Verified. Every demand-to-capacity ratio is $\le 0.96$; total installed cost of $373,194.00 beats the certified budget cap of $395,000.00.

The lateral load path design is complete, fully verified, and ready for construction.