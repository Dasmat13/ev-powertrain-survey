# Electric Vehicle Powertrain Simulation: GitHub Open-Source Survey

## 1. Overview

This technical survey reviews open-source Electric Vehicle (EV) powertrain simulation repositories available on GitHub. It evaluates modeling architectures, component-level physics fidelity, software toolchain requirements, and simulation performance across standard regulatory driving schedules (WLTP Class 3, FTP-75, and US06).

Special focus is given to [`anshika-lang/ev-powertrain-simulation`](https://github.com/anshika-lang/ev-powertrain-simulation) and how its engineering approach compares against established open-source tools like NREL FASTSim, official MathWorks reference applications, and academic community models.

---

## 2. Technical Profile: `anshika-lang/ev-powertrain-simulation`

The repository models a Battery Electric Vehicle (BEV) featuring an Interior Permanent Magnet Synchronous Motor (IPMSM) and a 1-RC Thévenin Lithium-ion battery pack.

### 2.1 Core Subsystems & Governing Equations

* **Vehicle Longitudinal Dynamics:**
  Computes net tractive force against aerodynamic drag, tire rolling resistance, and effective rotational inertia:
  $$F_{\text{net}} = F_{\text{tractive}} - F_{\text{brake}} - \frac{1}{2}\rho_{\text{air}} C_d A v^2 - m_{\text{veh}} g C_{rr} \cos(\theta)$$
  where rotational inertia is adjusted using $m_{\text{eff}} = m_{\text{veh}} \cdot k_{\text{rot}}$ ($k_{\text{rot}} = 1.05$).

* **PMSM Motor & Inverter Loss Formulation:**
  Rather than relying on flat efficiency estimates, the model applies a multi-term analytical loss equation across the torque-speed boundary:
  $$P_{\text{loss}} = k_{\text{cu}} T_m^2 + (k_{\text{fe1}} \omega_m + k_{\text{fe2}} \omega_m^2) + k_{\text{mech}} \omega_m^2 + P_{\text{aux}}$$
  Peak torque is clamped at $310\text{ Nm}$ up to base speed ($4600\text{ RPM}$), transitioning to constant power ($150\text{ kW}$) via simulated field weakening up to $16{,}000\text{ RPM}$.

* **Battery Pack (1-RC Thévenin Equivalent Circuit):**
  Models a $60\text{ kWh}$, $400\text{ V}$ nominal pack (96s2p NMC). Open-circuit voltage $V_{\text{oc}}(\text{SoC})$ updates dynamically via Coulomb counting, while polarization overvoltage across the parallel $R_1 \parallel C_1$ pair captures transient diffusion effects:
  $$\frac{dV_{\text{RC}}}{dt} = -\frac{V_{\text{RC}}}{R_1 C_1} + \frac{I_{\text{pack}}}{C_1}$$
  Terminal voltage satisfies:
  $$V_{\text{term}} = V_{\text{oc}}(\text{SoC}) - V_{\text{RC}} - I_{\text{pack}} R_0$$
  Pack current is resolved in closed form through quadratic power-current equations:
  $$I_{\text{pack}} = \frac{(V_{\text{oc}} - V_{\text{RC}}) - \sqrt{(V_{\text{oc}} - V_{\text{RC}})^2 - 4 R_0 P_{\text{dc}}}}{2 R_0}$$

* **Brake Blending & Regeneration Arbitration:**
  Combines electric regenerative deceleration with hydraulic friction braking, implementing a low-speed drop-off below $8\text{ km/h}$ to stop driveline jerk, alongside a high-SoC taper above $90\%$ SoC ($96\%$ hard limit) to prevent cell overvoltage.

### 2.2 Key Strengths
1. **Self-Contained Implementation:** Does not depend on Simscape Driveline, Simscape Electrical, or third-party vehicle toolboxes. Runs in standard base MATLAB.
2. **Programmatic Model Generation:** Uses `build_ev_simulink_model.m` to generate the `.slx` block diagram programmatically via MATLAB API calls (`add_block`, `add_line`), avoiding binary model corruption and git merge conflicts.
3. **Decoupled Numerical Engine:** Provides both a numerical ODE solver (`simulate_ev.m`) for fast headless batch runs and a Simulink model for visual block tracing.

### 2.3 Limitations
1. **Thermal Dynamics Omitted:** Component losses do not feed back into temperature calculations for the battery cells, winding insulation, or inverter junction temperatures.
2. **1D Longitudinal Only:** No lateral stability, pitch load transfer, or tire slip curves (Pacejka).

---

## 3. Comparison with Other Open-Source Repositories

### 3.1 `mathworks/Simscape-Battery-Electric-Vehicle-Model`
* **Paradigm:** Physical / Acausal network modeling.
* **Architecture:** Uses Simscape blocks to represent physical power flow across electrical, mechanical, and thermal domains.
* **Tradeoffs:** High fidelity for multi-physics engineering (cooling circuit sizing, busbar heating, drive shaft compliance). However, simulation runtimes are significantly slower, and running the model requires costly commercial toolbox licenses (Simscape, Simscape Driveline, Simscape Electrical).

### 3.2 `NatLabRockies/fastsim` (NREL FASTSim)
* **Paradigm:** Backward-facing quasi-static.
* **Architecture:** Assumes the vehicle precisely tracks the target drive cycle at every time step and calculates backwards from the tire contact patch to the battery.
* **Tradeoffs:** Extremely fast execution speed (thousands of times faster than real-time), making it the primary choice for fleet modeling, policy studies, and route energy calculators (RouteE). The limitation is that it cannot evaluate controller tracking error, anti-windup saturation, or electrical transient spikes during rapid pedal transitions.

### 3.3 Community MATLAB Repositories (`anupam2690`, `nayan005`)
* **Paradigm:** Basic forward-facing block diagrams.
* **Architecture:** Standard Simulink block setups calibrated to single vehicles (e.g., first-generation Nissan Leaf).
* **Tradeoffs:** Helpful for classroom learning, but frequently use constant motor efficiency numbers (e.g. flat $85\%$), simple battery internal resistance models with static $V_{\text{oc}}$, and rudimentary brake splits without speed cutoffs or charge derating.

---

## 4. Cross-Repository Technical Matrix

| Metric / Feature | `anshika-lang/ev-powertrain-simulation` | `mathworks/Simscape-BEV` | `NatLabRockies/fastsim` | `anupam2690/EV-Modelling` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Language** | MATLAB / Simulink | MATLAB / Simscape | Python / Rust | MATLAB / Simulink |
| **Simulation Approach** | Forward-facing (Dynamic) | Forward-facing (Physical) | Backward-facing (Quasi-static) | Forward-facing (Dynamic) |
| **Driver Model** | PI with Anti-Windup | Pedal map / Velocity PID | None (Prescribed speed profile) | Basic PID controller |
| **Motor Modeling** | Analytical loss map ($k_{\text{cu}}, k_{\text{fe}}, k_{\text{mech}}$) | Equivalent PMSM + thermal port | Empirical lookup table ($T$ vs $\omega$) | Static efficiency / Lookup |
| **Inverter Losses** | Conduction + switching ($10\text{ kHz}$) | Device switching & conduction | Lumped in motor efficiency | Not modeled explicitly |
| **Battery Model** | 1-RC Thévenin ECM + dynamic $V_{\text{oc}}$ | Multi-cell equivalent circuit + thermal | $R_{\text{int}}$ buffer model | Coulomb counting + static $V_{\text{oc}}$ |
| **Thermal Network** | Not modeled | Coupled thermal-electrical | Not modeled | Not modeled |
| **Regen Arbitration** | Low-speed cut (<8 km/h) & high-SoC limit | Mechanical / electrical blend | Empirical braking factor | Unconstrained inversion |
| **Supported Cycles** | WLTP Class 3, FTP-75, US06 | Any custom drive cycle | EPA cycles, WLTP, custom | Custom / NEDC |
| **License Cost** | Standard Base MATLAB | Multiple paid Simscape toolboxes | 100% Free / Open-Source (BSD) | Standard Base MATLAB |
| **Run Speed (WLTP)** | ~1.5 - 2.5 seconds | ~30 - 90 seconds | <0.05 seconds | ~5 - 10 seconds |

---

## 5. Performance Benchmark Data (60 kWh Pack, Mid-size BEV)

Simulation output across standard regulatory cycles from `anshika-lang/ev-powertrain-simulation` compared against NREL FASTSim reference benchmarks for equivalent vehicle classes:

| Metric | WLTP Class 3 | FTP-75 (EPA Urban) | US06 (Highway Aggressive) |
| :--- | :--- | :--- | :--- |
| **Distance** | 23.26 km | 17.77 km | 12.89 km |
| **Duration** | 1800 s | 1874 s | 596 s |
| **Average Speed** | 46.5 km/h | 34.1 km/h | 77.9 km/h |
| **Specific Energy (anshika-lang)** | **13.03 kWh/100km** | **9.12 kWh/100km** | **20.40 kWh/100km** |
| **Specific Energy (FASTSim ref)** | **13.40 kWh/100km** | **9.45 kWh/100km** | **21.10 kWh/100km** |
| **Regen Energy Captured** | 0.812 kWh (54.8%) | 0.864 kWh (68.2%) | 0.582 kWh (38.4%) |
| **Motor Efficiency (Mean)** | 93.4% | 91.8% | 94.1% |
| **Speed Tracking RMSE** | 0.042 km/h | 0.038 km/h | 0.065 km/h |

The lower consumption and higher regen recovery on FTP-75 reflect frequent stop-and-go urban braking phases where kinetic energy is captured before aerodynamic drag can dissipate it. US06 exhibits significantly higher consumption ($20.4\text{ kWh/100km}$) due to the non-linear relationship of aerodynamic drag at sustained speeds above $120\text{ km/h}$.

---

## 6. Engineering Selection Guide

* **Choose `NatLabRockies/fastsim`** when running large-scale Monte Carlo fleet sweeps, regional transport energy forecasting, or when working in a pure Python pipeline without MATLAB licenses.
* **Choose `anshika-lang/ev-powertrain-simulation`** when analyzing powertrain component losses (copper vs iron vs inverter switching), dynamic battery voltage sags, and regen blending logic in MATLAB without requiring extra toolbox licenses.
* **Choose `mathworks/Simscape-BEV`** when developing physical cooling loops, battery pack thermal management systems, or assessing mechanical driveline vibrations and torque ripple.
