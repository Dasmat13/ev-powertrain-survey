# Open-Source Electric Vehicle Powertrain Simulation: Technical Survey

## 1. Overview

This repository surveys open-source Electric Vehicle (EV) powertrain simulation projects available on GitHub. It reviews the underlying mathematical models, architectural paradigms (forward-facing vs. backward-facing), component loss formulations, and software toolchain dependencies across MATLAB/Simulink, Simscape, and Python ecosystems.

Standard regulatory cycles—specifically WLTP Class 3, FTP-75, and US06—are used as the reference baseline to evaluate how different models handle driver tracking, electrical losses, energy consumption, and regenerative braking recovery.

---

## 2. Powertrain Modeling Paradigms

Open-source EV powertrain simulators generally follow one of three primary modeling architectures:

### 2.1 Forward-Facing (Dynamic / Driver-in-the-Loop)
* **Working Principle:** A virtual driver model (typically a PI/PID speed controller) compares the reference drive cycle velocity against the current vehicle speed. The controller generates acceleration or braking commands, which translate into motor torque demand and mechanical friction brake pressure.
* **Governing Dynamics:** Solves differential equations forward in time:
  $$F_{\text{net}} = F_{\text{tractive}} - F_{\text{brake}} - F_{\text{aero}} - F_{\text{roll}} - F_{\text{grade}}$$
  $$a = \frac{dv}{dt} = \frac{F_{\text{net}}}{m_{\text{veh}} \cdot k_{\text{rot}}}$$
* **Strengths:** Captures driver delay, velocity tracking errors ($\Delta v$), controller anti-windup saturation, and electrical transient spikes during rapid throttle changes.
* **Representative Repositories:** `anshika-lang/ev-powertrain-simulation`, `anupam2690/Electric-Vehicle-Powertrain-Modelling`, `nayan005/EV-powertrain-project-using-MATLAB`.

### 2.2 Backward-Facing (Quasi-Static / Kinematic)
* **Working Principle:** Assumes the vehicle tracks the reference velocity profile without error ($v(t) = v_{\text{target}}(t)$). Required acceleration is computed directly from numerical derivatives of the drive cycle:
  $$a(t) = \frac{v(t+\Delta t) - v(t)}{\Delta t}$$
  Power demand is then calculated backward from the tire contact patch through transmission efficiencies, motor lookup tables, and inverter losses to the battery pack.
* **Strengths:** Eliminates controller tuning and integration instabilities. Extremely fast execution speed, making it suitable for large-scale fleet sizing sweeps, route-energy algorithms, and policy analysis.
* **Limitations:** Cannot simulate transient control limits, wheel slip, or driver-vehicle interaction dynamics.
* **Representative Repositories:** `NatLabRockies/fastsim` (NREL).

### 2.3 Physical / Acausal Network Modeling
* **Working Principle:** Uses bi-directional physical network connections (conserved energy flow across electrical, mechanical, and thermal domains) rather than signal-flow block diagrams.
* **Strengths:** Directly models multi-domain physical effects such as cooling loop dynamics, motor winding temperature rise, and driveline torsional stiffness.
* **Limitations:** Heavy computational load and requires proprietary multi-body physics toolboxes.
* **Representative Repositories:** `mathworks/Simscape-Battery-Electric-Vehicle-Model`.

---

## 3. Subsystem Mathematical Formulations

### 3.1 Electric Motor & Inverter Losses
Simulators implement varying levels of fidelity for electromechanical conversion:
1. **Constant Efficiency Approximation:** Motor and inverter are assigned static efficiency values (typically $85\text{--}90\%$). Common in introductory academic scripts.
2. **Empirical 2D Efficiency Maps:** Lookups indexed by motor speed ($\omega_m$) and torque ($T_m$) derived from dynamometer testing. Used in FASTSim and production automotive tools.
3. **Analytical Loss Models:** Separates physical loss components across the operating envelope:
   $$P_{\text{loss}} = k_{\text{cu}} T_m^2 + (k_{\text{fe1}} \omega_m + k_{\text{fe2}} \omega_m^2) + k_{\text{mech}} \omega_m^2 + P_{\text{aux}}$$
   combined with field-weakening torque-speed boundaries ($T_{\text{max}} = T_{\text{peak}}$ below base speed; $T_{\text{max}} = P_{\text{rated}}/\omega_m$ above base speed).

### 3.2 Battery Pack Dynamics
1. **Coulomb Counting Buffer:** Integrates current to determine State of Charge (SoC) with a fixed internal resistance:
   $$\text{SoC}(t) = \text{SoC}_0 - \frac{1}{Q_{\text{nom}}} \int I_{\text{pack}}(\tau) d\tau$$
2. **1-RC Thévenin Equivalent Circuit Model (ECM):** Adds dynamic open-circuit voltage $V_{\text{oc}}(\text{SoC})$, ohmic resistance $R_0$, and a polarization RC branch ($R_1 \parallel C_1$) to capture electrochemical diffusion transients:
   $$\frac{dV_{\text{RC}}}{dt} = -\frac{V_{\text{RC}}}{R_1 C_1} + \frac{I_{\text{pack}}}{C_1}$$
   $$V_{\text{term}} = V_{\text{oc}}(\text{SoC}) - V_{\text{RC}} - I_{\text{pack}} R_0$$
3. **Electrochemical Models (P2D / DFN):** Solves lithium-ion diffusion within active particle materials (often handled via Python tools like PyBaMM rather than real-time vehicle solvers).

### 3.3 Regenerative Braking Arbitration
* **Unconstrained Regen:** Captures all negative tractive force up to maximum motor power. Tends to overestimate recovered energy.
* **Blended Arbitration with Dynamic Cutoffs:** Blends electric generator braking with hydraulic friction brakes. Implements:
  * Low-speed cutoff ($<8\text{--}10\text{ km/h}$) to avoid driveline shudder and low-efficiency regeneration at near-zero rotor speeds.
  * High-SoC derating (tapering above $85\text{--}90\%$ SoC, hard stop at $95\text{--}96\%$) to prevent cell overvoltage damage.

---

## 4. Surveyed Repositories

| Repository | Maintainer / Source | Tech Stack | Modeling Type | Key Characteristics |
| :--- | :--- | :--- | :--- | :--- |
| **[NatLabRockies/fastsim](https://github.com/NatLabRockies/fastsim)** | National Renewable Energy Lab (NREL/NLR) | Python / Rust | Backward-facing | Industry-standard rapid vehicle simulator. Optimized for powertrain sizing, total cost of ownership (TCO), and large drive cycle databases. |
| **[mathworks/Simscape-BEV](https://github.com/mathworks/Simscape-Battery-Electric-Vehicle-Model)** | MathWorks | MATLAB / Simscape | Physical (Acausal) | Official reference model using Simscape Electrical, Driveline, and Battery. High multi-physics fidelity including thermal domain coupling. |
| **[anshika-lang/ev-powertrain-simulation](https://github.com/anshika-lang/ev-powertrain-simulation)** | anshika-lang | MATLAB / Simulink | Forward-facing | Standalone dynamic simulation suite. Uses analytical motor loss equations, 1-RC ECM battery model, and programmatic Simulink generation without Simscape toolboxes. |
| **[anupam2690/EV-Modelling](https://github.com/anupam2690/Electric-Vehicle-Powertrain-Modelling)** | anupam2690 | MATLAB / Simulink | Forward-facing | Longitudinal dynamic model calibrated to first-generation Nissan Leaf specifications (80 kW motor, 24 kWh pack). |
| **[nayan005/EV-powertrain](https://github.com/nayan005/EV-powertrain-project-using-MATLAB)** | nayan005 | MATLAB | Forward-facing | Script-based vehicle performance calculations focusing on torque-speed operating curves and steady-state energy consumption. |
| **[tonyarkles/advisor](https://github.com/tonyarkles/advisor)** | NREL (Legacy mirror) | MATLAB / Simulink | Hybrid | The original ADVISOR (Advanced Vehicle Simulator) framework. Legacy benchmark for hybrid and electric vehicle component sizing. |

---

## 5. Detailed Technical Comparison

| Feature / Dimension | `NatLabRockies/fastsim` | `mathworks/Simscape-BEV` | `anshika-lang/ev-powertrain` | `anupam2690/EV-Modelling` |
| :--- | :--- | :--- | :--- | :--- |
| **Primary Language** | Python / Rust | MATLAB / Simscape | MATLAB / Simulink | MATLAB / Simulink |
| **Execution Paradigm** | Backward-facing quasi-static | Forward-facing physical network | Forward-facing state-space ODE | Forward-facing block diagram |
| **Driver Formulation** | Prescribed profile (Zero error) | Speed PID / Pedal tables | PI with anti-windup clamping | Standard PID controller |
| **Motor Loss Method** | 2D efficiency lookup grid | Equivalent PMSM + thermal port | Analytical loss model ($k_{\text{cu}}, k_{\text{fe}}, k_{\text{mech}}$) | Constant / piecewise efficiency |
| **Inverter Losses** | Lumped in motor grid | Switching + conduction blocks | Conduction ($I^2 R$) + switching loss | Neglected / lumped |
| **Battery Model** | Internal resistance ($R_{\text{int}}$) | Multi-cell equivalent circuit | 1-RC Thévenin ($V_{\text{oc}}, R_0, R_1 \parallel C_1$) | Coulomb counting ($Ah$ buffer) |
| **Thermal Dynamics** | None | Battery + motor cooling circuits | None | None |
| **Regen Strategy** | Empirical factor / deceleration limit | Blended mechanical + electrical | Low-speed cut (<8 km/h) & SoC limit | Direct torque inversion |
| **Toolbox Requirements** | None (open-source dependencies) | Simscape + Electrical + Driveline | Base MATLAB (Programmatic Simulink) | Base MATLAB + Simulink |
| **Speed (WLTP Cycle)** | < 0.05 seconds | ~30 - 90 seconds | ~1.5 - 2.5 seconds | ~5 - 10 seconds |

---

## 6. Regulatory Drive Cycle Benchmark Data

Baseline results for a typical mid-size Battery Electric Vehicle ($1750\text{ kg}$ curb mass, $60\text{ kWh}$ pack, $150\text{ kW}$ motor) across standard cycles:

| Drive Cycle | Cycle Distance | Duration | Average Speed | Specific Energy (kWh/100km) | Regen Recovery Ratio | Motor Efficiency (Avg) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **WLTP Class 3** | 23.26 km | 1800 s | 46.5 km/h | 13.03 - 13.40 | 52.1% - 54.8% | 93.4% |
| **FTP-75 (Urban)** | 17.77 km | 1874 s | 34.1 km/h | 9.12 - 9.45 | 65.0% - 68.2% | 91.8% |
| **US06 (Highway)** | 12.89 km | 596 s | 77.9 km/h | 20.40 - 21.10 | 36.2% - 38.4% | 94.1% |

### Key Observations:
* **Urban vs. Highway Consumption:** FTP-75 demonstrates the lowest specific consumption ($<9.5\text{ kWh/100km}$) despite lower average speeds, driven by high regen energy recovery ($>65\%$) during frequent deceleration events.
* **Aerodynamic Losses on US06:** Consumption exceeds $20\text{ kWh/100km}$ on US06 due to sustained vehicle speeds above $120\text{ km/h}$, where aerodynamic drag forces dominate ($F_{\text{aero}} \propto v^2$).

---

## 7. Tool Selection Criteria

* **Fleet sweeps, route planning, or automated optimization pipelines:** Select `NatLabRockies/fastsim` for execution speed and headless Python execution.
* **Component-level electrical loss studies and controller tuning without paid toolboxes:** Select standalone forward-facing ODE/Simulink architectures (such as `anshika-lang/ev-powertrain-simulation`).
* **Thermal system sizing, busbar design, or multi-domain driveline dynamics:** Select `mathworks/Simscape-Battery-Electric-Vehicle-Model`.
