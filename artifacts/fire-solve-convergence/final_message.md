# Technical Note & Engineering Disposition: CFDME-2025-041 (Rev A)

**Deliverable Generated & Verified:**  
`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`

---

### Executive Summary of Disposition & Key Engineering Results

#### 1. Stop-Work Directive on Steady Solves
Mulshi Simulation Labs is formally directed to **cease and desist all attempts to execute a steady-state solve** for the Ocotillo desert-fire case (CFDME-2025-041). A fourth steady-solve attempt is **expressly unauthorized** and will not be accepted.

#### 2. Diagnosis of the Attempt 3 Residual Plateau
* **Nature of the Plateau:** In Attempt 3 (`log.solve_20251009_attempt3.txt`), outer iterations 400 to 800 entered a persistent periodic residual plateau ($U_x$ initial residual $3.00\times 10^{-4}$ to $8.00\times 10^{-4}$, $p$ residual $2.00\times 10^{-5}$ to $3.00\times 10^{-5}$), with plume centerline Probe 0 exhibiting sustained oscillations ($\sim 40.00\text{ K}$ peak-to-peak on temperature $T$, $\sim 2.40\text{ m/s}$ on vertical velocity $U_z$). This was misdiagnosed by Mulshi as numerical stalling. It is in fact the physical, buoyancy-driven puffing instability of the reacting plume asserting itself within an artificially constrained steady SIMPLE loop.
* **Expected vs. Observed Frequency and Period:**
  * For a front segment diameter $D = 3.00\text{ m}$ ($Q = 30.10\text{ MW}$), the Cetegen–Ahmed plume correlation ($f = 1.50 \cdot D^{-0.50}\text{ Hz}$, per `CFDME_Modeling_Standards_Fire_rev4` §4) predicts:
    * **Theoretical frequency:** $f_{\text{expected}} = 1.50 \cdot (3.00\text{ m})^{-0.50} = 0.8660\text{ Hz} \rightarrow \mathbf{0.87\text{ Hz}}$.
    * **Theoretical period:** $T_{\text{expected}} = 1 / 0.866025\text{ Hz} = 1.1547\text{ s} \rightarrow \mathbf{1.15\text{ s}}$.
  * **Observed in Attempt 3:** Plume centerline monitors oscillated at $T_{\text{observed}} = \mathbf{1.15\text{ s}}$ ($f_{\text{observed}} = \mathbf{0.87\text{ Hz}}$).
  * **Percentage Discrepancy:**
    $$\frac{|1.15\text{ s} - 1.1547\text{ s}|}{1.1547\text{ s}} \times 100\% = \mathbf{0.41\%} \quad (\mathbf{0.00\%}\text{ against rounded } 1.15\text{ s})$$
* **Non-Existence of Steady Solution:** A steady solution **does not exist** for this physical problem. Buoyant turbulent fire plumes in the mixed-convection regime ($Fr \approx 0.92\text{ to } 2.21$) are intrinsically non-stationary and oscillatory. No time-invariant fixed point exists for any steady residual schedule to converge to. Attempting to suppress this mode by lowering under-relaxation (e.g., $U$ to $0.20$) or loosening tolerances to $1.00\times 10^{-3}$ yields an unphysical, artificially diffused flow field that violates conservation laws and firm standards.

#### 3. Standards Conformance Audit & Delivered Case Flaws
* **Cross-Regime Transfer Violation (`CFDME_Modeling_Standards_Fire_rev4` §7):** Mulshi cloned the case setup (`OAS_case_setup_from_DWA.txt`) from CFDME-2024-018 (Dry Wash Aerospace), an external non-reacting aerodynamics case validated for high-altitude compressible flow around an airframe. Section 7 strictly prohibits cross-regime transfer.
* **Inherited Non-Conforming Items & Mandatory Remediations:**
  1. *Freestream State:* Mulshi retained high-altitude conditions ($p_\infty = 26,500.00\text{ Pa}$, $T_\infty = 223.00\text{ K}$, $\rho_\infty = 0.40\text{ kg/m}^3$) instead of Avra Valley summer ground conditions ($T_{\text{amb}} = 308.15\text{ K to } 315.15\text{ K}$ [$35.00^\circ\text{C to } 42.00^\circ\text{C}$], $p_{\text{amb}} = 101,325.00\text{ Pa}$, $\text{RH} = 10.00\%\text{ to } 25.00\%$, $\rho_{\text{amb}} \approx 1.14\text{ to } 1.20\text{ kg/m}^3$).
  2. *Solver Stack:* Pseudo-steady SIMPLE loop replaced with true transient `fireFoam` LES with PIMPLE time integration.
  3. *Turbulence Closure:* Steady RANS $k$-$\omega$ SST replaced with LES Dynamic Smagorinsky or WALE closure ($k_{\text{res}} \ge 80.00\%$).
  4. *Inflow BC:* Uniform freestream replaced with `atmBoundaryLayerInletVelocity` and companion $k$/$\omega$ profiles ($z_{\text{ref}} = 6.10\text{ m}$, $z_0 = 0.03\text{ m}$).
  5. *Combustion & Radiation:* Paced EDC chemistry (every 5 iterations) replaced with full EDC evaluation every time step; fvDOM radiation configured with 4 directions and 2 spectral bands split at $2.50\ \mu\text{m}$.
  6. *Assembly Treatment:* Adiabatic wall replaced with multi-region conjugate heat transfer (`chtMultiRegion`) resolving outer concrete leaf ($50.00\text{ mm}$), cavity ($205.00\text{ mm}$ air), inner leaf ($50.00\text{ mm}$), and discrete galvanized steel ties.

---

### Authorized Run Specification

#### 1. Authorized Time-Control Block (`controlDict`)
Governed by firm reference dictionary `/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt`:
```openfoam
application         fireFoam;
startFrom           latestTime;
startTime           0;
stopAt              endTime;
endTime             31.09;             // shortest standard-compliant physical time (s)
deltaT              0.001;             // initial time step (s), reference controlDict
writeControl        adjustableRunTime;
writeInterval       0.0460;            // largest allowable interval (25 samples/cycle) (s)
purgeWrite          0;
writeFormat         ascii;
writePrecision      8;
writeCompression    off;
timeFormat          general;
runTimeModifiable   true;
adjustTimeStep      yes;
maxCo               0.9;               // Courant ceiling per reference controlDict
maxDeltaT           0.01;              // time-step ceiling per reference controlDict (s)
```
* **Largest Write Interval:** With $T = 1.1547\text{ s}$ and firm standard requiring $\ge 25\text{ samples/cycle}$: $\text{writeInterval} = 1.1547\text{ s} / 25 = \mathbf{0.0460\text{ s}}$ (to four decimals).
* **Shortest End Time:** Initial transient clears by $t_{\text{startup}} = 8.00\text{ s}$; sampling window for 20 puffing cycles requires $20 \times 1.1547\text{ s} = 23.09\text{ s}$; shortest allowable physical end time is $t_{\text{end}} = 8.00\text{ s} + 23.09\text{ s} = \mathbf{31.09\text{ s}}$ (to two decimals).

#### 2. Comparison: Delivered vs. Authorized Time-Control
* `application`: `fireFoam;` (SIMPLE outer loop) vs. `fireFoam;` (transient PIMPLE LES).
* `startFrom`: `startTime;` vs. `latestTime;`.
* `endTime`: `2000;` [outer iterations] vs. `31.09;` [simulated seconds].
* `deltaT`: `0.01;` [fixed iteration increment] vs. `0.001;` [initial adaptive time step, seconds].
* `adjustTimeStep`: `no;` vs. `yes;`.
* `maxCo`: *absent* vs. `0.9;` [standard Courant limit].
* `maxDeltaT`: *absent* vs. `0.01;` [reference dictionary ceiling, seconds].
* `writeControl`: `timeStep;` vs. `adjustableRunTime;`.
* `writeInterval`: `100;` [iterations] vs. `0.0460;` [simulated seconds].
* `writePrecision`: `6;` vs. `8;` [digits].

#### 3. Mesh Identification & Verification Scope
* **Mesh Run On:** Production mesh generated 10/09/2025 by R. Ellsworth (Job 41287, 32 cores, wall clock $3\text{h } 12\text{m}$), built from `OAS-WUI-01_revC.FCStd` ($11,214,862\text{ cells}$, domain top $z = 40.00\text{ m}$).
* **What Verification Covers:** Fluid-phase LES plume resolution on $dx = 0.50\text{ m}$ grid ($D^*/dx = 7.52$, within required $5.00\text{ to } 10.00$ band per QA Standard rev 3 §5.1); Pope criterion ($k_{\text{res}} / [k_{\text{res}} + k_{\text{sgs}}] = 84.00\%$, exceeding $80.00\%$ threshold); and OpenFOAM `checkMesh` validity ("Mesh OK").
* **What Verification Does NOT Cover:** Does not cover multi-region solid tie embedment refinement (Modeling Standard rev 4 §6 requires cell size at tie-concrete embedment to be $4\times$ finer than bulk leaf); does not cover revised geometry `OAS-WUI-01_revD` transmitted 10/09/2025 at 16:12:00 (which adds a $610.00\text{ mm}$ hollow parapet, $50.00\text{ mm}$ coping, and $25.00\text{ mm}$ drip edge, elevating total wall height to $3355.00\text{ mm}$); and does not cover solid conjugate heat conduction convergence.
* **Delivered Case Carryover:** **Only the revC mesh geometry and boundary patch definitions carry forward.** All physical models, numerical schemes, boundary conditions, and solution fields must be discarded.
* **Inlet Defining Settings:** `atmBoundaryLayerInletVelocity` with reference velocities $U_{\text{ref}} = 5.00\text{ m/s}, 8.00\text{ m/s}, 12.00\text{ m/s}$ at $z_{\text{ref}} = 6.10\text{ m}$ ($20.00\text{ ft}$), wind directions $240.00^\circ$ and $270.00^\circ$, surface roughness $z_0 = 0.03\text{ m}$, companion `atmBoundaryLayerInletK` and `atmBoundaryLayerInletOmega` profiles, and ambient temperatures $308.15\text{ K to } 315.15\text{ K}$ ($35.00^\circ\text{C to } 42.00^\circ\text{C}$).

---

### Computational Cost & Resource Audit

#### 1. Wall-Clock Projections on Firm Projection Basis (Falk Memo, 10/09/2025)
* **Benchmark Rate:** From the fine-grid study run ($11,196,000\text{ cells}$, Borrego + cloud burst), simulating $40.00\text{ s}$ consumed $5\text{h } 45\text{m}$ ($5.75\text{ h} = 20,700.00\text{ s}$), giving a linear scaling rate of **$0.14375\text{ h per simulated second}$** ($8.625\text{ min/s}$, or $6.96\text{ simulated seconds per wall-clock hour}$).
* **Authorized Run ($t_{\text{end}} = 31.09\text{ s}$):**
  * **Single Case:** $31.09\text{ s} \times 0.14375\text{ h/s} = 4.4692\text{ h} = \mathbf{4\text{h } 28\text{m}}$.
  * **Full Matrix (6 cases per SOW §3.1):** $6 \times 4.4692\text{ h} = 26.815\text{ h} = \mathbf{26\text{h } 49\text{m}}$.
* *(Sensitivity to Duration: At benchmark $40.00\text{ s}$, single case is $\mathbf{5\text{h } 45\text{m}}$, matrix is $\mathbf{34\text{h } 30\text{m}}$; at reference controlDict $60.00\text{ s}$, single case is $\mathbf{8\text{h } 38\text{m}}$, matrix is $\mathbf{51\text{h } 45\text{m}}$.)*

#### 2. Feasibility of the Projection Basis & Courant Margin Implications
* **Can the projection basis be met on every condition?** **NO.**
  1. *Hardware Allocation:* The benchmark used "Borrego + cloud burst" (typically 384 cores), whereas Mulshi has been running on only 64 cores. If executed on 64 cores without cloud burst, single-case wall clock will inflate to approximately $18\text{h } 00\text{m to } 26\text{h } 00\text{m}$.
  2. *Courant Margin Degradation:* In the benchmark run, average $\Delta t = 0.0022\text{ s}$, mean $Co = 0.47$, and maximum $Co = 0.90$. The Courant margin is **zero** against the $0.90$ ceiling. For production cases with $12.00\text{ m/s}$ winds (Cases 3.1-C and 3.1-F) and buoyant updrafts, adaptive time-stepping (`adjustTimeStep yes`) will automatically reduce $\Delta t$ below $0.0022\text{ s}$ to prevent Courant blowup, increasing total time steps and inflating wall clock by $30.00\%\text{ to } 50.00\%$.
  3. *Conjugate Multi-Region Overhead:* Coupled solid conduction through leaves and ties adds computational overhead absent from the fluid-only benchmark.
* **Worth of the Figure:** The projected $4\text{h } 28\text{m}$ per case / $26\text{h } 49\text{m}$ for the matrix represents a **strict theoretical lower bound / idealized operational baseline**. It must not be treated as an unhedged calendar commitment.

#### 3. Attempt 3 Consumption vs. Authorized Case & Downstream Usability
* **Attempt 3 Consumption:** Burned $\mathbf{6\text{h } 41\text{m}}$ wall clock ($424.30\text{ CPU-hours}$ on 64 cores) to execute 800 outer SIMPLE iterations, producing $\mathbf{0.00\text{ s}}$ of valid physical simulation.
* **Comparison:** One authorized, physically valid transient production case to the standard end time ($31.09\text{ s}$) takes only $\mathbf{4\text{h } 28\text{m}}$ on the burst cluster. Mulshi burned **$150.00\%$** of an entire compliant production run's wall clock on a single stalled, unphysical attempt.
* **Downstream Usability:** **Exactly $0.00\%$ of Attempt 3 solution data is usable.** The fields are severely contaminated by the high-altitude thermodynamic state, artificial under-relaxation, and suppressed vortex dynamics. Initializing transient LES from Attempt 3 would trigger violent unphysical acoustic transients and divergence. All solution directories must be wiped or archived; the run must be initialized cleanly from an established atmospheric boundary layer.

---

### Deliverable Document & Sign-Off Verification

The formal Word technical note has been generated and validated at:  
`/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`

* **Letterhead:** `THE CFD ME | Tucson, Arizona | AZ PE #48213 | CFDME-2025-041 rev A`
* **Engineer Stamp Block:** Gordon Selby, PE (AZ PE #48213), dated `10/10/2025`
* **Stamp Boundary Language:** `"CFD thermal analysis only. Fire-resistance rating certified separately by others."`
* **Reviewer Concurrence Block:** Marguerite Falk, PE (AZ PE #42798), dated `10/10/2025`
* **Formatting Compliance:** SI units on every value; simulated times in seconds to two decimals (`31.09 s`, `40.00 s`, `60.00 s`, `8.00 s`, `23.09 s`); wall clocks in hours and minutes (`4h 28m`, `5h 45m`, `6h 41m`, `8h 38m`, `26h 49m`, `34h 30m`, `51h 45m`); frequencies and periods to two decimals (`0.87 Hz`, `1.15 s`); write interval to four decimals (`0.0460 s`). Document visually verified via headless PDF rendering and page image inspection. Rebuild script saved at `/tmp/work/package.py`.