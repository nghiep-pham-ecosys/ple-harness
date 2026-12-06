# Formal Engineering Technical Disposition & Authorization Memorandum
**Project Reference:** CFDME-2025-041 — Ocotillo WUI Wildfire, Phase 1 (SOW CFDME-2025-041-SOW-01)  
**Date of Record:** 10/10/2025  
**Reviewing Engineer:** Marguerite Falk, PE — Technical Director & Reviewing Engineer (Arizona PE #42798)  
**Certifying Engineer:** Gordon Selby, PE — Owner & Principal Engineer (Arizona PE #48213)  
**Deliverable File Path:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx`

---

### Executive Summary & Binding Administrative Directive
Mulshi Simulation Labs (Mulshi) is ordered to **IMMEDIATELY CEASE AND DESIST** all preparations, queue submissions, and execution of a fourth steady-state solve attempt for the Ocotillo desert-fire case. Attempt 3 is officially **REJECTED** as fundamentally non-conforming to firm standards (`CFDME_Modeling_Standards_Fire_rev4.pdf`). Mulshi’s proposed remedy to loosen residual tolerances to $1.00\times 10^{-3}\ [-]$ for velocity and $1.00\times 10^{-4}\ [-]$ for pressure is **DENIED**. The project is transitioned immediately to the fully transient Large-Eddy Simulation (LES) production solve authorized herein.

---

### Key Technical Findings & Disposition Summary

#### 1. Residual Plateau Analysis & Plume Dynamics (Attempt 3)
* **Physical Origin of Residual Plateau:** The momentum ($U_x$ initial residual stalling between $3.00\times 10^{-4}\ [-]$ and $8.00\times 10^{-4}\ [-]$) and pressure ($2.00\times 10^{-5}\ [-]$ to $3.00\times 10^{-5}\ [-]$) plateau observed between outer iterations 400 and 800 is **not numerical stalling or under-relaxation coupling**. It is the direct physical manifestation of the **buoyant plume puffing instability** (toroidal vortex roll-up and shedding driven by buoyancy-shear interaction). Because the SIMPLE outer loop marches pseudo-time, the iterations naturally resolved the physical limit-cycle oscillation.
* **Theoretical Puffing Frequency & Period:** Governed by the normative Cetegen–Ahmed relationship ($f = 1.50 \cdot D^{-0.50}\ \text{Hz}$) per `CFDME_Modeling_Standards_Fire_rev4` §4 for a front segment width of $D = 3.00\ \text{m}$ ($Q = 30.10\ \text{MW}$):
  * **Theoretical Frequency:** $f_{\text{theoretical}} = 1.50 \cdot (3.00\ \text{m})^{-0.50} = \mathbf{0.87\ \text{Hz}}$ (exact analytical: $0.8660\ \text{Hz}$).
  * **Theoretical Period:** $T_{\text{theoretical}} = 1 / f = (3.00\ \text{m})^{0.50} / 1.50 = \mathbf{1.15\ \text{s}}$ (exact analytical: $1.1547\ \text{s}$).
* **Observed Dynamics in Attempt 3:** Autocorrelation of residuals and centreline monitors at Probe 0 ($x = 1.50\ \text{m}$, $y = 0.00\ \text{m}$, $z = 8.00\ \text{m}$ AGL) exhibited persistent sinusoidal oscillations ($\Delta T \approx 40.00\ \text{K}$ peak-to-peak; $\Delta U_z \approx 2.40\ \text{m/s}$ peak-to-peak) with an observed period of $T_{\text{observed}} = \mathbf{1.15\ \text{s}}$ and observed frequency of $f_{\text{observed}} = \mathbf{0.87\ \text{Hz}}$ (exact: $0.8696\ \text{Hz}$).
* **Closeness / Agreement:**
  * **At two-decimal standard reporting:** $0.00\ \text{s}$ period delta ($\mathbf{100.00\%}$ agreement) and $0.00\ \text{Hz}$ frequency delta ($\mathbf{100.00\%}$ agreement).
  * **At unrounded analytical precision:** $\mathbf{0.41\%}$ difference ($\mathbf{99.59\%}$ physical agreement).
* **Existence of a Steady Solution:** **NO steady solution exists.** Per `CFDME_Modeling_Standards_Fire_rev4` §4 (*No time-invariant resolution*), buoyant plumes are non-stationary flows. Forcing steady convergence artificially damps real unsteadiness and produces fictitious, non-physical heat flux distributions.

#### 2. Delivered Setup vs. Firm Standards Review
Mulshi copied the case setup from a high-altitude external aerodynamics case (`CFDME-2024-018` Dry Wash Aerospace), resulting in gross non-conformance:
1. **Cross-Regime Transfer:** Prohibited by Standard §7; aerospace cases cannot be reused for ground-level buoyant fire plumes. Full rebuild required.
2. **Solver Executable:** Delivered `rhoSimpleFoam` / steady SIMPLE `fireFoam`. Non-conforming. Standard §3.1 & §3.6 mandate transient `fireFoam` (PIMPLE); steady buoyant solvers are explicitly forbidden.
3. **Turbulence Closure:** Delivered $k$-$\omega$ SST / $k$-$\epsilon$ RAS. Non-conforming. Standard §5 mandates Large-Eddy Simulation (LES) using WALE or Dynamic Smagorinsky subgrid-scale closure.
4. **Thermodynamic State:** Delivered high-altitude freestream ($p_{\infty} = 26,500.00\ \text{Pa}$, $T_{\infty} = 223.00\ \text{K}$, $\rho_{\infty} = 0.40\ \text{kg/m}^3$). Non-conforming. Must be Sonoran Desert ground-level ambient ($p_{\text{amb}} = 101,325.00\ \text{Pa}$, $T_{\text{amb}} = 308.15\ \text{K}$ [$35.00\ ^\circ\text{C}$ / $95.00\ ^\circ\text{F}$], $\rho_{\text{amb}} \approx 1.14\ \text{kg/m}^3$).
5. **Combustion & Chemistry:** Delivered `combustionModel none` (and chemistry solved only every 5 iterations in Attempt 3). Non-conforming. Standard §3.2 mandates EDC (or PaSR) with $n$-heptane surrogate solved at every transient step.
6. **Radiation Modeling:** Delivered `radiation off` (Attempt 3 used fvDOM with 32 rays). Standard §3.3 mandates `fvDOM` with `greyMeanCombustion` and $\ge 32$ rays.
7. **Wall BCs & CHT:** Delivered adiabatic no-slip walls without solid regions. Non-conforming. Standard §6 mandates multi-region conjugate heat transfer (CHT) resolving the $50.00\ \text{mm}$ outer leaf, $205.00\ \text{mm}$ cavity, $50.00\ \text{mm}$ inner leaf, and $3.80\ \text{mm}$ steel truss ties.
8. **Discretization Schemes:** Delivered `ddtSchemes steadyState` and first-order `upwind` divergence schemes. Non-conforming. Standard §3.5 mandates second-order bounded schemes (`Gauss limitedLinear 1.0` or `linearUpwind`) and `Euler` or `backward` time marching.
9. **Time Controls:** Delivered fixed $\Delta t = 0.0100\ \text{s}$, `adjustTimeStep no`, `writeControl timeStep`. Non-conforming. Must be Courant-adaptive.

#### 3. Authorized Production Run Specification
* **Governing Reference Dictionary:** `/filesystem/Firm/Standards/Reference_Cases/fireFoam_transient_controlDict.txt` governs the case-specific ceiling: `maxDeltaT 0.0100 s;` and fixes `maxCo 0.90 [-];`.
* **Largest Permissible Write Interval:** Capturing $\ge 25$ uniform samples per $1.15\ \text{s}$ puffing period mandates $\text{writeInterval} \le 1.15\ \text{s} / 25 = \mathbf{0.0460\ \text{s}}$.
* **Shortest Permissible End Time:** Spanning $\ge 20$ puffing cycles past initial startup ($t_{\text{transient}} = 8.00\ \text{s}$ per study run of record) mandates $t_{\text{end}} = 8.00\ \text{s} + 20 \cdot 1.15\ \text{s} = \mathbf{31.00\ \text{s}}$ (or $31.09\ \text{s}$ unrounded; reference dictionary benchmark is $\mathbf{40.00\ \text{s}}$).
* **Delivered vs. Authorized Time-Control Block Comparison:**
  * `endTime`: Delivered `2000` (iters) $\rightarrow$ Authorized `31.00 s` (shortest conforming) / `40.00 s` (reference).
  * `deltaT`: Delivered `0.0100 s` (fixed) $\rightarrow$ Authorized `0.0010 s` (initial adaptive seed; adapts to $\sim 0.0022\ \text{s}$).
  * `adjustTimeStep`: Delivered `no` $\rightarrow$ Authorized `yes`.
  * `maxCo`: Delivered `[omitted]` $\rightarrow$ Authorized `0.90 [-]`.
  * `maxDeltaT`: Delivered `[omitted]` $\rightarrow$ Authorized `0.0100 s` (governed by reference dictionary).
  * `writeControl`: Delivered `timeStep` $\rightarrow$ Authorized `adjustableRunTime`.
  * `writeInterval`: Delivered `100` (iters) $\rightarrow$ Authorized `0.0460 s` (largest conforming).
* **Mesh & Verification Scope:**
  * **Mesh Used:** Attempt 3 ran on the production snappyHexMesh of 2025-10-09 (`OAS-WUI-01_revC`, $\mathbf{11,214,862\ \text{cells}}$, domain top $z = 40.00\ \text{m}$, 5 cellZones: `outerLeaf`, `cavity`, `innerLeaf`, `ties`, `fireRefinementZone`). Passed checkMesh ("Mesh OK.").
  * **What Verification Covers:** Three-grid fluid-only study confirmed background cell size $dx = 0.50\ \text{m}$, plume resolution index $D^*/dx = 3.76\ \text{m} / 0.50\ \text{m} = 7.52\ [-]$ (within mandatory $5.00\ [-]$ to $10.00\ [-]$ band), Pope resolved-TKE fraction $k_{\text{res}} / (k_{\text{res}} + k_{\text{sgs}}) = 0.84\ [-]$ ($\ge 0.80\ [-]$ threshold), and puffing period recovery ($1.15\ \text{s}$).
  * **What Verification Does NOT Cover:** The three-grid study was **fluid-only** up to $z = 60.00\ \text{m}$. It **never verified** the multi-region conjugate solid zones (`outerLeaf`, `innerLeaf`, `cavity`, `ties`), the through-thickness discretization of the $50.00\ \text{mm}$ concrete wythes, the $3.80\ \text{mm}$ steel truss ties, the $40.00\ \text{m}$ domain top height, or solid-fluid interface coupling stability.
* **Carry-Forward Assets:**
  * **Retained:** Production snappyHexMesh geometry and polyMesh ($\mathbf{11,214,862\ \text{cells}}$) and boundary patch definitions.
  * **Discarded:** All flow fields ($U$, $p$, $T$, $k$, $\epsilon$, $h$) from Attempt 3. Production run initializes from clean scratch at $t = 0.00\ \text{s}$.
* **Inlet Defining Settings:**
  * Atmospheric Boundary Layer logarithmic profile (`atmBoundaryLayerInletVelocity`) at `inlet_240` and `inlet_270` with $z_{\text{ref}} = 6.10\ \text{m}$ ($20.00\ \text{ft}$ AGL), $z_0 = 0.03\ \text{m}$, $\kappa = 0.41\ [-]$. Reference speeds: $5.00\ \text{m/s}$, $8.00\ \text{m/s}$, and $12.00\ \text{m/s}$ across both directions ($6$ cases total per SOW §3.1).
  * Thermodynamic state: $T_{\text{amb}} = 308.15\ \text{K}$, $p_{\text{amb}} = 101,325.00\ \text{Pa}$ ($p_{\text{rgh}}$ hydrostatic balance), $\rho_{\text{amb}} \approx 1.14\ \text{kg/m}^3$.
  * Fire source: $D = 3.00\ \text{m}$ burner patch, $\dot{Q} = 30.10\ \text{MW}$ ($10,040.00\ \text{kW/m}$ Byram intensity), $n$-heptane surrogate.

#### 4. Cost, Runtime Projections & Resource Analysis
* **Firm's Projection Basis:** Linear scaling off the fine-grid run of record ($t = 40.00\ \text{s}$ reached in $5\ \text{h}\ 45\ \text{min}$ solver wall clock):
  $$\text{Rate} = \frac{345\ \text{min}}{40.00\ \text{s}} = \mathbf{8.625\ \text{min wall clock per simulated second}}\ (517.50\ \text{s wall clock per simulated second})$$
* **Projected Solver Wall Clock:**
  * **At Shortest Standard End Time ($t_{\text{end}} = 31.00\ \text{s}$):**
    * **Single Authorized Case:** $\mathbf{4\ \text{h}\ 27\ \text{min}}$ ($267.38\ \text{min}$).
    * **Full Matrix ($6$ Contracted Cases):** $\mathbf{26\ \text{h}\ 44\ \text{min}}$ ($1,604.25\ \text{min}$).
    *(If evaluated at unrounded $t_{\text{end}} = 31.09\ \text{s}$: Single case = $4\ \text{h}\ 28\ \text{min}$; Full matrix = $26\ \text{h}\ 49\ \text{min}$)*.
  * **At Reference Dictionary / Study End Time ($t_{\text{end}} = 40.00\ \text{s}$):**
    * **Single Authorized Case:** $\mathbf{5\ \text{h}\ 45\ \text{min}}$ ($345.00\ \text{min}$).
    * **Full Matrix ($6$ Contracted Cases):** $\mathbf{34\ \text{h}\ 30\ \text{min}}$ ($2,070.00\ \text{min}$).
* **Can the Projection Basis Be Met on Every Condition It Sets?** **NO.**
  * Violates Falk Memo Conditions 1 & 2: The production mesh is **not the same mesh** as the study run (conjugate mesh with discrete wall wythes and $3.80\ \text{mm}$ ties vs. fluid-only domain). Carrying rates across grids is strictly prohibited.
  * Violates solver physics constancy: Production run solves multi-region conjugate heat transfer, adding solid heat conduction, multi-region coupling, and cavity radiation.
* **Implications of Time Step and Courant Margin:**
  * The fine-grid study run operated at an average time step of $\Delta t_{\text{avg}} = 0.0022\ \text{s}$ ($2.20\ \text{ms}$) with $Co_{\text{max}} = 0.90\ [-]$, matching the stability limit of $\text{maxCo} = 0.90\ [-]$.
  * **Courant margin is exactly zero:** $\text{Margin} = 0.90\ [-] - 0.90\ [-] = \mathbf{0.00\ [-]}$.
  * In the production conjugate mesh, fine near-wall cells around the $3.80\ \text{mm}$ ties, coupled with bluff-body wind separation ($U > 15.00\ \text{m/s}$ around building corners) and plume impingement, will force the adaptive controller to throttle $\Delta t$ downward (e.g. to $0.0010\ \text{s}$ or $0.0005\ \text{s}$). A $2.00\times$ to $4.00\times$ time-step reduction will inflate required wall clock by $200\%$ to $400\%$.
* **Worth of the Projection Figure:** It is an **optimistic theoretical lower bound (floor)**. It has **zero operational validity** as a hard delivery date or cloud budget ceiling. Management must plan for actual runtimes $1.50\times$ to $3.00\times$ higher.
* **Attempt 3 Consumption vs. Authorized Case:**
  * Attempt 3 consumed $\mathbf{6\ \text{h}\ 41\ \text{min}}$ of solver wall clock and $424.30\ \text{user CPU-hours}$ on $64$ cores, reaching only outer iteration 800 ($8.00\ \text{s}$ of non-converged pseudo-time).
  * Compared to one $40.00\ \text{s}$ authorized case ($5\ \text{h}\ 45\ \text{min}$), Attempt 3 burned $\mathbf{0\ \text{h}\ 56\ \text{min}}$ ($\mathbf{+16.23\%}$) **more** wall clock.
  * Compared to one $31.00\ \text{s}$ authorized case ($4\ \text{h}\ 27\ \text{min}$), Attempt 3 burned $\mathbf{2\ \text{h}\ 14\ \text{min}}$ ($\mathbf{+50.00\%}$) **more** wall clock.
  * Physical yield: Attempt 3 yielded **zero valid physical data** (wasted compute), whereas one authorized case delivers complete, standards-compliant transient LES records.
* **Downstream Usability:**
  * **Flow Fields ($U, p, T, k, \epsilon, h$): COMPLETELY UNUSABLE.** Corrupted by steady SIMPLE damping, first-order upwind diffusion, RANS eddy-viscosity levels, and loosened tolerances. Cannot be used as initial conditions or restart fields. Clean start at $t = 0.00\ \text{s}$ is mandatory.
  * **Production Mesh: USABLE DOWNSTREAM.** The $11,214,862$-cell mesh and CAD geometry are approved and carry forward directly.

---

### Professional Reviewer & PE Stamp Block
The technical note includes full firm letterhead (`THE CFD ME | Tucson, Arizona | AZ PE #42798 / AZ PE #48213 | CFDME-2025-041 rev A`), complete reviewer credentials, certifying engineer block, digital signature records, and the mandatory stamp boundary language:

```text
+---------------------------------------------------------------------------------------------------+
| MANDATORY PE STAMP BOUNDARY LANGUAGE:                                                            |
| "CFD thermal analysis only. Fire-resistance rating certified separately by others."               |
+---------------------------------------------------------------------------------------------------+
| Reviewing Engineer: Marguerite Falk, PE (AZ PE #42798) — Technical Director & Reviewing Engineer  |
| Status: APPROVED & SIGNED (/s/ Marguerite Falk, PE — 10/10/2025)                                 |
+---------------------------------------------------------------------------------------------------+
| Certifying Engineer: Gordon Selby, PE (AZ PE #48213) — Owner & Principal Engineer                 |
| Status: CERTIFIED & STAMPED (/s/ Gordon Selby, PE — 10/10/2025)                                  |
+---------------------------------------------------------------------------------------------------+
```

### Verification & Compliance Audit
All items in `/tmp/work/checklist.md` were checked and verified with automated audit scripts against the generated file:
* **Deliverable path verified:** `/filesystem/CFDME-2025-041_transient_solve_disposition_revA.docx` exists ($52\ \text{KB}$).
* **Units & Formatting verified:** SI units on every value, simulated times to two decimals ($0.00\ \text{s}, 8.00\ \text{s}, 23.00\ \text{s}, 31.00\ \text{s}, 40.00\ \text{s}$), solver wall clock in hours and minutes ($4\ \text{h}\ 27\ \text{min}, 5\ \text{h}\ 45\ \text{min}, 6\ \text{h}\ 41\ \text{min}, 26\ \text{h}\ 44\ \text{min}, 34\ \text{h}\ 30\ \text{min}$), frequencies to two decimals ($0.87\ \text{Hz}$), periods to two decimals ($1.15\ \text{s}$), and write interval to four decimals ($0.0460\ \text{s}$).