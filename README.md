# Open-Source Electric Vehicle Powertrain Simulation: 50-Repository Survey

## 1. Survey Scope

This repository compiles a technical survey of **50 open-source Electric Vehicle (EV) powertrain simulation projects** hosted on GitHub. It covers forward-facing dynamic BEV models, backward-facing quasi-static solvers, physical Simscape networks, hybrid/fuel-cell energy management systems (EMS), motor FOC drives, and Battery Management System (BMS) equivalent circuit models.

Full machine-readable metadata is stored in [benchmark_data.json](./benchmark_data.json) and [comparison_matrix.csv](./comparison_matrix.csv).

---

## 2. Dataset Breakdown (50 Repositories)

### By Architecture & Domain
| Category | Count | Share |
| :--- | :---: | :---: |
| Forward-Facing BEV Powertrain | 19 | 38% |
| HEV / FCEV Energy Management | 12 | 24% |
| Physical / Acausal (Simscape) | 6 | 12% |
| Motor Drive / Control (FOC / Torque Vectoring) | 5 | 10% |
| Backward-Facing / Quasi-Static | 4 | 8% |
| Battery ECM / BMS / Thermal | 3 | 6% |
| Reference Collection / Benchmarks | 1 | 2% |

### By Primary Language (GitHub Linguist)
* **MATLAB:** 29 repos (58%)
* **Unclassified / Binary `.slx` Simulink Models:** 14 repos (28%)
* **Python / Jupyter Notebook:** 3 repos (6%)
* **Rust:** 1 repo (2%)
* **C++:** 1 repo (2%)
* **TypeScript / HTML:** 2 repos (4%)

### By Licensing
* **No explicit license:** 25 repos (50%) — common among university coursework and student builds.
* **MIT:** 11 repos (22%)
* **Custom / MathWorks (`NOASSERTION`):** 7 repos (14%)
* **Apache-2.0:** 2 repos (4%)
* **Other OSI (`BSD-3-Clause`, `LGPL-3.0`, `GPL-3.0`, `GPL-2.0`, `CC0-1.0`):** 5 repos (10%)

---

## 3. Modeling Paradigms & Equations Observed

Across the surveyed codebases, vehicle and powertrain formulations split into three distinct approaches:

### 3.1 Forward-Facing Dynamic Solvers
A virtual driver (typically a PI/PID speed loop with anti-windup) tracks a target drive cycle (`v_ref`) and outputs throttle/brake commands. Longitudinal chassis acceleration integrates road load forces forward in time:
$$F_{\text{net}} = F_{\text{tractive}} - F_{\text{brake}} - \frac{1}{2}\rho_{\text{air}} C_d A v^2 - m_{\text{veh}} g C_{rr} \cos(\theta)$$
$$a = \frac{dv}{dt} = \frac{F_{\text{net}}}{m_{\text{veh}} \cdot k_{\text{rot}}}$$
* **Tradeoffs:** Evaluates controller tracking error (RMSE), actuator saturation, and regenerative brake blending transitions.
* **Implementation pattern:** Most Simulink models store binary `.slx` diagrams directly; a smaller subset generates block diagrams programmatically via MATLAB scripts (`add_block`, `add_line`) alongside standalone ODE solvers.

### 3.2 Backward-Facing Quasi-Static Solvers
Assumes zero speed-tracking error and differentiates the drive cycle directly to compute wheel torque demand backward toward the battery pack:
$$a(t) = \frac{v(t + \Delta t) - v(t)}{\Delta t}$$
* **Tradeoffs:** Runs orders of magnitude faster than time-domain ODE loops, making Python/Rust backward-facing tools standard for fleet-scale energy studies and parametric sizing sweeps, at the cost of ignoring transient dynamics and controller latency.

### 3.3 Acausal Physical Networks (Simscape)
Models power flow across bi-directional mechanical, electrical, and thermal ports rather than signal-flow arrows.
* **Tradeoffs:** Directly supports cooling loop optimization, driveline compliance, and multi-domain thermal coupling, though runtime slows considerably and execution requires commercial Simscape add-on licenses.

---

## 4. Subsystem Implementation Patterns

| Subsystem | Low-Fidelity / Classroom | Mid-Fidelity / Analytical | High-Fidelity / Reference |
| :--- | :--- | :--- | :--- |
| **Motor & Inverter** | Flat efficiency (e.g. 85–90%) | Analytical copper (`k_cu * T_m^2`), iron (`k_fe1*w + k_fe2*w^2`), & inverter switching losses | Empirical 2D dynamometer efficiency maps or FOC d-q frame models |
| **Battery Pack** | Coulomb counting (Ah) with static `V_oc` | 1-RC Thévenin ECM (`V_oc(SoC)`, `R0`, `R1 // C1`) | Multi-cell EKF state estimation + coupled liquid/air thermal networks |
| **Regenerative Braking** | Fixed split or unconstrained power capture | Dynamic blending with low-speed cutoff (<8 km/h) & high-SoC tapering (>90%) | Torque vectoring + ABS/ESC slip arbitration |
| **Drive Cycles** | Single synthetic ramp or UDDS | WLTP Class 3, FTP-75, US06, HWFET | Custom track telemetry (Formula Student / Eco-Marathon) |

---

## 5. Surveyed Repositories (All 50 Entries)

Sorted by GitHub star count.

| # | Repository | Lang | Stars | License | Category | Summary |
| :-: | :--- | :--- | :-: | :--- | :--- | :--- |
| 1 | [mathworks/Simscape-Battery-Electric-Vehicle-Model](https://github.com/mathworks/Simscape-Battery-Electric-Vehicle-Model) | MATLAB | 163 | NOASSERTION | Physical / Acausal (Simscape) | A Battery Electric Vehicle (BEV) model in Simscape for longitudinal powertrain analysis |
| 2 | [StephanRhode/py-algorithms-4-automotive-engineering](https://github.com/StephanRhode/py-algorithms-4-automotive-engineering) | Jupyter Notebook | 87 | MIT | Forward-Facing BEV Powertrain | This repository contains jupyter notebooks and python code for KIT course: Python Algorithms for Automotive Engineering |
| 3 | [mathworks/Simscape-Hybrid-Electric-Vehicle-Model](https://github.com/mathworks/Simscape-Hybrid-Electric-Vehicle-Model) | HTML | 82 | NOASSERTION | Physical / Acausal (Simscape) | A Power-Split Hybrid Electric Vehicle (HEV) model in Simscape |
| 4 | [mathworks/EV-with-MATLAB-and-Simulink](https://github.com/mathworks/EV-with-MATLAB-and-Simulink) | Unknown | 77 | BSD-3-Clause | Reference Collection / Benchmarks | Collection of MATLAB and Simulink resources for students, educators, and researchers interested in electric vehicles and related systems ... |
| 5 | [NatLabRockies/fastsim](https://github.com/NatLabRockies/fastsim) | Rust | 68 | Apache-2.0 | Backward-Facing / Quasi-Static | FASTSim (Future Automotive Systems Technology Simulator) is a vehicle simulation tool for evaluating the efficiency and performance of on... |
| 6 | [mathworks/Fuel-Cell-Vehicle-Model-Simscape](https://github.com/mathworks/Fuel-Cell-Vehicle-Model-Simscape) | MATLAB | 63 | NOASSERTION | Physical / Acausal (Simscape) | Fuel cell electric vehicle with battery model and cooling system. |
| 7 | [ks-santosh/MiniBMS](https://github.com/ks-santosh/MiniBMS) | MATLAB | 62 | MIT | Battery ECM / BMS / Thermal | Simulink model of a battery management system for electric vehicles, featuring SoC calculation, fault detection, voltage and temperature ... |
| 8 | [simscape/Electric-Vehicle-Simscape](https://github.com/simscape/Electric-Vehicle-Simscape) | MATLAB | 41 | NOASSERTION | Physical / Acausal (Simscape) | This repository show you how to model an automotive battery electric vehicle (BEV) for range estimation and battery sizing. |
| 9 | [yeoleparesh/HEV_Rule_based](https://github.com/yeoleparesh/HEV_Rule_based) | Unknown | 40 | None | HEV / FCEV Energy Management | Rule based strategy for energy management of Hybrid Electric Vehicle in Simulink |
| 10 | [kanechew/Hybrid-Electric-Vehicles](https://github.com/kanechew/Hybrid-Electric-Vehicles) | Unknown | 33 | None | HEV / FCEV Energy Management | Simulation of performance and efficinecy of a hybrid electric vehicle |
| 11 | [AntiLibrary5/PHEV-modeling-MATLAB](https://github.com/AntiLibrary5/PHEV-modeling-MATLAB) | MATLAB | 24 | None | HEV / FCEV Energy Management | This repo contains the relevant MATLAB code to model and design powertrain for a PHEV and to that extent; it involves finding the power r... |
| 12 | [anupam2690/Electric-Vehicle-Powertrain-Modelling](https://github.com/anupam2690/Electric-Vehicle-Powertrain-Modelling) | MATLAB | 20 | None | Forward-Facing BEV Powertrain | Model Nissan Leaf in MATLAB Simulink to plot the Wheel Torque, Wheel Speed, Motor Torque, Motor Speed and Battery Current |
| 13 | [TUMFTM/Eco_Driving_Toolbox_for_BEVs](https://github.com/TUMFTM/Eco_Driving_Toolbox_for_BEVs) | MATLAB | 20 | LGPL-3.0 | Forward-Facing BEV Powertrain | Eco-driving toolbox for battery electric vehicles using detailed loss models |
| 14 | [smohiudd/drivecycle](https://github.com/smohiudd/drivecycle) | Jupyter Notebook | 18 | GPL-3.0 | Backward-Facing / Quasi-Static | Simulate trajectories, drive cycles and state of charge for battery electric vehicles. |
| 15 | [Robertorocco/fchev-optimal-control](https://github.com/Robertorocco/fchev-optimal-control) | MATLAB | 16 | None | HEV / FCEV Energy Management | A real-time energy management strategy for Fuel-Cell Hybrid Electric Vehicles using Model Predictive Control (MPC) to minimize total oper... |
| 16 | [simscape/Optimize-BEV-Thermal-Management-with-Simscape](https://github.com/simscape/Optimize-BEV-Thermal-Management-with-Simscape) | MATLAB | 16 | NOASSERTION | Physical / Acausal (Simscape) | Battery electric vehicle (BEV) model with a thermal management system for optimization workflows. |
| 17 | [AntiLibrary5/BEV-modeling-MATLAB](https://github.com/AntiLibrary5/BEV-modeling-MATLAB) | MATLAB | 12 | None | Forward-Facing BEV Powertrain | This repo contains the MATLAB code for component sizing of a battery electric vehicle (BEV) powertrain. This involves sizing the motor to... |
| 18 | [arunesh333/LiIon_Battery_SOC_EKF_Estimation_MATLAB](https://github.com/arunesh333/LiIon_Battery_SOC_EKF_Estimation_MATLAB) | MATLAB | 11 | None | Battery ECM / BMS / Thermal | This project models a Li-ion battery using a first-order Thevenin equivalent circuit and applies EKF for real-time SOC estimation. Design... |
| 19 | [martinsadab/A-Predictive-Torque-Demand-Approach-for-Energy-Management-in-Dual-Motor-BEVs](https://github.com/martinsadab/A-Predictive-Torque-Demand-Approach-for-Energy-Management-in-Dual-Motor-BEVs) | MATLAB | 11 | MIT | Motor Drive / Control | In this project a nonlinear model predictive controller was designed to optimally distribute torque in a 2 motor battery electric vehicle. |
| 20 | [vishwajithsubbu/Hybrid-Electric-Vehicle-HEV-Simulation-and-Monitoring-System](https://github.com/vishwajithsubbu/Hybrid-Electric-Vehicle-HEV-Simulation-and-Monitoring-System) | Unknown | 10 | None | HEV / FCEV Energy Management | This project simulates the working principle of a Hybrid Electric Vehicle (HEV) by combining an internal combustion engine and an electri... |
| 21 | [rohit5584/48V-35Ah-Li-Ion-NMC-Battery-Pack-Modeling-and-Simulation-using-MATLAB-Simulink-for-Electric-Vehicles](https://github.com/rohit5584/48V-35Ah-Li-Ion-NMC-Battery-Pack-Modeling-and-Simulation-using-MATLAB-Simulink-for-Electric-Vehicles) | MATLAB | 8 | NOASSERTION | Battery ECM / BMS / Thermal | This project models a 48V / 35Ah Lithium-Ion NMC battery pack using MATLAB Simulink, focusing on SOC estimation via Coulomb counting and ... |
| 22 | [egp5/electric_vehicle_simulation](https://github.com/egp5/electric_vehicle_simulation) | Unknown | 6 | MIT | Forward-Facing BEV Powertrain | Finding the traction energy for an electric vehicle by Matlab Simulink simulation |
| 23 | [MaiAkram/Hybrid-Electric-Vehicle-Powering-Source-Using-Neural-Network](https://github.com/MaiAkram/Hybrid-Electric-Vehicle-Powering-Source-Using-Neural-Network) | MATLAB | 6 | None | HEV / FCEV Energy Management | Hybrid Electric Vehicle Powering Source Using Artificial Neural Network on MATLAB and Simulink |
| 24 | [wujingwei1995gmail/simulation-model-of-P2-Structure-hybrid-electric-vehicle-model-based-on-Simulink](https://github.com/wujingwei1995gmail/simulation-model-of-P2-Structure-hybrid-electric-vehicle-model-based-on-Simulink) | Unknown | 6 | CC0-1.0 | HEV / FCEV Energy Management | simulation model of P2 Structure hybrid electric vehicle model based on Simulink |
| 25 | [Mahfuzmania/EV-Powertrain-Simulation](https://github.com/Mahfuzmania/EV-Powertrain-Simulation) | MATLAB | 5 | None | Forward-Facing BEV Powertrain | Simulation of Electric Vehicle powertrain performance with variable battery sizing configurations using MATLAB/Simulink. |
| 26 | [maro-michailidou/Modelling-of-Electric-Vehicle-with-Simulink](https://github.com/maro-michailidou/Modelling-of-Electric-Vehicle-with-Simulink) | Unknown | 5 | MIT | Forward-Facing BEV Powertrain | A Modelling simulation of an Electric Vehicle made in MATLAB with Simulink |
| 27 | [Osmanaaltay/Energy-Management-Strategy-For-FCHEV](https://github.com/Osmanaaltay/Energy-Management-Strategy-For-FCHEV) | MATLAB | 5 | None | HEV / FCEV Energy Management | Energy Management System Design for Fuel Cell Hybrid Electric Vehicle in Simulink Environment |
| 28 | [atharvaajaynikam4601-netizen/EV-Powertrain-Dynamics-Battery-Electrical-Thermal-Modeling-and-SOC-Estimation-using-Kalman-Filter-](https://github.com/atharvaajaynikam4601-netizen/EV-Powertrain-Dynamics-Battery-Electrical-Thermal-Modeling-and-SOC-Estimation-using-Kalman-Filter-) | MATLAB | 4 | None | Backward-Facing / Quasi-Static | This project provides a numerical framework for estimating the energy consumption of a Battery Electric Vehicle (BEV) through a backward-... |
| 29 | [mostafamoh111/Torque-Vectoring-For-Electric-Vehicles](https://github.com/mostafamoh111/Torque-Vectoring-For-Electric-Vehicles) | Unknown | 4 | None | Motor Drive / Control | This project involves controlling two induction motors using FOC on a Texas Instruments DSP C2000. It includes MATLAB simulation, Ackerma... |
| 30 | [raviteja091/Parallel-HEV-Simulation](https://github.com/raviteja091/Parallel-HEV-Simulation) | MATLAB | 4 | MIT | HEV / FCEV Energy Management | MATLAB Simulink model of a Parallel Hybrid Electric Vehicle (HEV) with ICE, electric motor, battery, driveline, and control strategy. Inc... |
| 31 | [UBCFormulaElectric/sim](https://github.com/UBCFormulaElectric/sim) | MATLAB | 4 | None | Forward-Facing BEV Powertrain | Simulations for UBC Formula Electric Vehicle |
| 32 | [pratikshyaM0212/Power-Management-Strategy-of-an-Electric-Drive-System](https://github.com/pratikshyaM0212/Power-Management-Strategy-of-an-Electric-Drive-System) | Unknown | 3 | GPL-2.0 | Forward-Facing BEV Powertrain | Implementation of Fuzzy Logic Control on vehicle powertrain for power management and improving state-of-health of battery using Forward D... |
| 33 | [Diddi-RamaKrishna/HEV-with-FLC-switching](https://github.com/Diddi-RamaKrishna/HEV-with-FLC-switching) | MATLAB | 2 | None | HEV / FCEV Energy Management | Hybrid Electric Vehicle with Fuzzy Logic Controller in mat;ab simulink |
| 34 | [eddy-brde/openxiledu](https://github.com/eddy-brde/openxiledu) | C++ | 2 | Apache-2.0 | Forward-Facing BEV Powertrain | OpenXilEdu is a free educational project built on OpenXilEnv. It bundles a real EV powertrain simulation (motor, battery, transmission, d... |
| 35 | [Koushik1996/Battery-Electric-Vehicle-Modeling](https://github.com/Koushik1996/Battery-Electric-Vehicle-Modeling) | MATLAB | 2 | None | Forward-Facing BEV Powertrain | The project focuses on modelling and simulating longitudinal vehicle dynamics required for energy consumption and range estimation. This ... |
| 36 | [lorenzovadacca/Sizing-of-a-power-conversion-system-for-xEV](https://github.com/lorenzovadacca/Sizing-of-a-power-conversion-system-for-xEV) | MATLAB | 2 | None | Motor Drive / Control | Simulation and control of an EV powertrain featuring a bidirectional DC/DC boost converter and an IPM synchronous motor drive (FOC, MTPA,... |
| 37 | [mwasib01/series-hybrid-powertrain-model](https://github.com/mwasib01/series-hybrid-powertrain-model) | MATLAB | 2 | None | HEV / FCEV Energy Management | MATLAB/Simulink model of a Series Hybrid Electric Vehicle (SHEV) with rule-based energy management, battery SOC estimation, fuel consumpt... |
| 38 | [PiyushRaj-EEE/EV-Powertrain-Simulator](https://github.com/PiyushRaj-EEE/EV-Powertrain-Simulator) | MATLAB | 2 | None | Forward-Facing BEV Powertrain | EV battery, motor, and controller simulation in MATLAB and Simulink |
| 39 | [swapnil3104/HEV-Simulink-DriveCycle-Analysis](https://github.com/swapnil3104/HEV-Simulink-DriveCycle-Analysis) | Unknown | 2 | NOASSERTION | HEV / FCEV Energy Management | Electric Vehicle simulation using MATLAB Simulink with UDDS and HWFET drive cycles. |
| 40 | [Ahmed-Mohsen-7/Car-Performance-Analysis-using-Simulink](https://github.com/Ahmed-Mohsen-7/Car-Performance-Analysis-using-Simulink) | Unknown | 1 | None | Forward-Facing BEV Powertrain | This repository contains simulink implementation of car performance analysis as a part of my work in  Electric Vehicle Rally (EVER 2020).... |
| 41 | [Albert-Saman/EV-Simulink-Project](https://github.com/Albert-Saman/EV-Simulink-Project) | MATLAB | 1 | None | Forward-Facing BEV Powertrain | A MATLAB/Simulink simulation analyzing the energy efficiency of Electric Vehicle (EV) battery charging and regenerative braking systems. ... |
| 42 | [Arani-Acharjee/HEMS-EV](https://github.com/Arani-Acharjee/HEMS-EV) | Unknown | 1 | MIT | Physical / Acausal (Simscape) | Rule-Based Hybrid Energy Management System for Electric Vehicles using MATLAB, Simulink, Simscape Electrical, and Stateflow. |
| 43 | [AyushCodecom/EV-Powertrain-Simulation-MATLAB](https://github.com/AyushCodecom/EV-Powertrain-Simulation-MATLAB) | MATLAB | 1 | None | Forward-Facing BEV Powertrain | MATLAB simulation of EV Powertrain with SOC estimation and Regenerative Braking. |
| 44 | [Bhavesh15EV/-EV-Motor-Controller-Dashboard](https://github.com/Bhavesh15EV/-EV-Motor-Controller-Dashboard) | TypeScript | 1 | None | Motor Drive / Control | Open-source EV drivetrain simulation tool for analyzing motor and inverter losses across real drive cycles. Supports 3-phase and 6-phase ... |
| 45 | [Bruninho1223/ev-lap-time-simulator](https://github.com/Bruninho1223/ev-lap-time-simulator) | Python | 1 | MIT | Backward-Facing / Quasi-Static | Lap time simulator for a Formula Student Electric car — QSS + transient 4-DOF solvers, Magic Formula tyre model, electric powertrain with... |
| 46 | [colinjanisse-coder/FSAE-EV-FOC-Sim](https://github.com/colinjanisse-coder/FSAE-EV-FOC-Sim) | Unknown | 1 | None | Motor Drive / Control | Field-Oriented Control (FOC) simulation for the Windsor FSAE Electric Vehicle powertrain. Built in MATLAB/Simulink with LapSim data as th... |
| 47 | [Dinulkar/BEV-Model-WLTP-with-PID](https://github.com/Dinulkar/BEV-Model-WLTP-with-PID) | MATLAB | 1 | MIT | Forward-Facing BEV Powertrain | This project models a **Battery Electric Vehicle (BEV)** in **Simulink**, focusing on the powertrain dynamics and implementing a **PID co... |
| 48 | [federicogiorgi-net/Transit-Simulations-Simulink](https://github.com/federicogiorgi-net/Transit-Simulations-Simulink) | Unknown | 1 | MIT | Forward-Facing BEV Powertrain | This repository contains two Simulink models that simulate vehicle dynamics, operations, and energy  for: Milano Bus Line 73 (Duomo → Lin... |
| 49 | [GeeteShreyas/EV-Powertrain-Simulation](https://github.com/GeeteShreyas/EV-Powertrain-Simulation) | MATLAB | 1 | None | Forward-Facing BEV Powertrain | MATLAB simulation of EV powertrain energy consumption and battery performance using the WLTC Class 3 driving cycle. |
| 50 | [anshika-lang/ev-powertrain-simulation](https://github.com/anshika-lang/ev-powertrain-simulation) | MATLAB | 0 | MIT | Forward-Facing BEV Powertrain | Electric Vehicle Powertrain Simulation & Efficiency Analysis over WLTP, FTP-75, and US06 in MATLAB & Simulink. |

---

## 6. Key Engineering Takeaways

1. **MATLAB/Simulink Dominance vs. Open Tooling:** 86% of surveyed repositories rely on MATLAB or Simulink files (including unclassified `.slx` repos). However, half of the dataset carries no license and many depend on paid toolboxes (Simscape Electrical/Driveline), limiting automated CI verification.
2. **Binary `.slx` Versioning Bottlenecks:** Standard Simulink repositories commit binary `.slx` models, making code review and diffing impractical. Repositories built with pure `.m` numerical solvers, programmatic model builders, or Python/Rust scripts remain far easier to audit and reproduce.
3. **Thermal & Degradation Gaps:** Only a small fraction of powertrain simulators couple electrical losses back into thermal cell temperature models or EKF state-of-health/SoC estimators; most treat internal resistance (`R0`) and ambient conditions as isothermal constants across single drive cycles.

---

## 7. Maintenance & Interactive Index

* **Consistency check:** Run `python3 scripts/validate_survey.py` to verify counts, CSV/JSON parity, and Markdown table syntax.
* **Refresh GitHub metadata:** Run `python3 scripts/validate_survey.py --refresh-github` (requires `gh` CLI) to update stars, forks, licenses, and timestamps in `benchmark_data.json` and `comparison_matrix.csv`.
* **Filterable table:** Open [docs/index.html](./docs/index.html) via a local HTTP server or GitHub Pages to search and filter entries by category, language, or OSI license.
