The turnover package for the Process Cooling Water (PCW) cleaning, flushing, and passivation campaign at Tull Creek Data Hall has been completed, validated, and packaged into `/filesystem/final_batch4__mechanical_task5_pcw_flush_mop__blind/output/submission.zip` (and duplicated to `/filesystem/output/submission.zip`).

### Delivered Files in `submission.zip`

1. **`flush_plan.csv`**
   - Detailed plan for all 8 circuits across all required stages (`HYDRO`, `INITIAL_FLUSH`, `CHEM_CLEAN`, `DRAIN_RINSE`, `PASSIVATE`, `HOLD`, `FINAL_FILL`).
   - Assigned rented fleet units (`FS-1200-A`, `FS-600-A`, `FS-600-B`), flows, velocities ($\ge 5.0\text{ fps}$), Reynolds numbers ($\ge 173,000$), hydraulic required heads versus skid available heads, durations, water sources (including 4 cascade links), discharge routes (`SEWER`, `HAUL`, `NONE`), and turnover method (`RETAIN_AND_TOP_UP`).
   - Accurate hydrostatic status: C1, C2, C4, and C8 accepted per historical test records (TR-0412, TR-0413, TR-0415, TR-0419); C3, C5, C6, and C7 hydrostatically tested at 127.5 psig for 2 hours.

2. **`chemistry_plan.csv`**
   - Chemical dosing program for every circuit and product:
     - Alkaline cleaner `CL-100` (1.5 gal / 1,000 gal) for carbon steel / copper circuits (C1, C2, C3, C8).
     - Neutral cleaner `CL-210` (2.0 gal / 1,000 gal) for galvanized steel circuits (C4, C5, C6, C7).
     - Sodium molybdate inhibitor `MO-500` (150 ppm Mo), tolyltriazole `TA-90` (5 ppm), and polyacrylate dispersant `PD-45` (20 ppm) under Program M (14-day hold).
     - Polysilicate inhibitor `PS-330` (30 ppm $\text{SiO}_2$), `TA-90` (5 ppm), `PD-45` (20 ppm), and soda ash `SA-100` (25 ppm) under Program G (3-day hold) to protect galvanizing without white rust.
     - Nitrite blend `NB-700` rejected due to high makeup water chloride (505 mg/L Cl).
     - Whole packages calculated and ordered per VD-06 terms.

3. **`acceptance_matrix.csv`**
   - Quality gates (Gates 1 through 6) and threshold parameters for each circuit:
     - Hydrostatic test pressure ($\ge 127.5\text{ psig}$) and zero allowable pressure drop.
     - Flush velocity ($\ge 5.0\text{ fps}$) and turbidity ($\le 5.0\text{ NTU}$).
     - Chemical cleaning circulation time ($\ge 24\text{ h}$) and pH stability.
     - Rinse conductivity ($\le 676.5\,\mu\text{S/cm}$, within $\pm 10\%$ of makeup water per UFC 3-230-13 cl. 5-7.3.2.2) and suspended solids ($\le 10\text{ mg/L}$).
     - Passivation inhibitor residuals ($\text{Mo} \ge 100\text{ ppm}$, $\text{SiO}_2 \ge 25\text{ ppm}$, azole $\ge 3\text{ ppm}$) and hold durations.

4. **`schedule.csv`**
   - Activity schedule respecting all predecessor logic, cascade prerequisites (donor rinse completes before recipient rinse starts), the 2-crew site limit, skid delivery timing (FS-1200-A available at hour 48 per SI-05), and daily construction water allocations (including SI-04 reductions on Day 2, Day 3, and Day 6).
   - Milestone compliance: Hydro acceptance at Day 4 (Milestone TM-1: Day 5), Cleaning completion at Day 12 (Milestone TM-2: Day 22), Passivation completion at Day 26 (Milestone TM-3: Day 44), and Final Turnover at Day 26 (Milestone TM-4: Day 48).

5. **`resources.json`**
   - Complete skid assignment schedule, power verification at each tie-in disconnect, chemical order schedule (lead times and order-by dates), water profile, discharge profile, and fully budgeted program cost breakdown:
     - Skid Hire: $15,885.00
     - Construction Water: $4,445.13
     - Effluent Treatment (Sewer + Tanker Hauling): $14,515.53
     - Treatment Chemicals: $9,410.00
     - Attended Commissioning Labor: $22,960.00
     - **Total Programme Cost:** **$67,215.66**

6. **`constraint_register.csv`**
   - 42 hard project requirements extracted from active, governing specifications (01 91 13, 23 21 13, 23 21 16, 23 25 16), site directives (SW-01, SW-02, SW-03 Rev B, SI-01, SI-04, SI-05, CX-01, CX-02), vendor submittals (VD-03, VD-04, VD-05, VD-06, VD-08), and standards (UFC 3-230-13, 29 CFR 1910.1200, 40 CFR 403). Zero cancelled or superseded documents cited as authority.

7. **`MOP.md`**
   - Detailed operational execution narrative and engineering design basis.
   - Circuit-by-circuit governing constraints and fractional margins:
     - C1: Rinse Endpoint (Conductivity) — Margin: 0.0198 (1.98%)
     - C2: Rinse Endpoint (Conductivity) — Margin: 0.0198 (1.98%)
     - C3: Rinse Endpoint (Conductivity) — Margin: 0.0198 (1.98%)
     - C4: Rinse Endpoint (Conductivity) — Margin: 0.0107 (1.07%)
     - C5: Rinse Endpoint (Conductivity) — Margin: 0.0107 (1.07%) [Flushing Head Margin: 0.0373]
     - C6: Rinse Endpoint (Conductivity) — Margin: 0.0289 (2.89%)
     - C7: Rinse Endpoint (Conductivity) — Margin: 0.0107 (1.07%)
     - C8: Authorized Programme Sewer Discharge — Margin: 0.0366 (3.66%)
   - Exact water balance closure ($\Delta = 0.000\text{ gal}$): Draw (625,658.6 gal) = Sewer (481,700.0 gal) + Hauled (59,449.7 gal) + Standing System Volume (84,508.9 gal).
   - Document conflict resolutions (SW-03 Rev B 500,000 gal cap; heavy metals discharge prohibitions; high chloride metallurgy impact; historical hydro test acceptance).
   - Safety plan compliant with OSHA Hazard Communication standard (29 CFR 1910.1200).