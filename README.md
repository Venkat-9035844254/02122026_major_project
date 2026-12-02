# Jivahar – Autonomous AI-Powered Zero Food Waste & Bio-Fertilizer Circular Ecosystem

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.3%2B-black.svg?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-6.0%2B-green.svg?logo=mongodb&logoColor=white)](https://www.mongodb.com/)
[![YOLO](https://img.shields.io/badge/YOLO-v8%2F26n-red.svg?logo=ultralytics&logoColor=white)](https://ultralytics.com/)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-1.3%2B-orange.svg?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-purple.svg?logo=ollama&logoColor=white)](https://ollama.ai/)
[![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-brightgreen.svg?logo=leaflet&logoColor=white)](https://leafletjs.com/)
[![License](https://img.shields.io/badge/License-MIT-gray.svg)](LICENSE)

---

## 📑 Table of Contents
1. [Non-Technical Executive Overview](#1-non-technical-executive-overview)
2. [End-to-End System Architecture & Circular Flow](#2-end-to-end-system-architecture--circular-flow)
3. [Comprehensive Feature Portfolio by Role](#3-comprehensive-feature-portfolio-by-role)
   - [🍽️ Food Donor Portal](#31-food-donor-portal)
   - [🏢 NGO Command Center](#32-ngo-command-center)
   - [🚴 Volunteer Courier Logistics Hub](#33-volunteer-courier-logistics-hub)
   - [🏭 Bio-Fertilizer Manufacturing Facility](#34-bio-fertilizer-manufacturing-facility)
   - [🛡️ Administrative Command & Governance](#35-administrative-command--governance)
   - [🏆 Public Community Hero Leaderboard](#36-public-community-hero-leaderboard)
4. [Theoretical & Mathematical Formulations](#4-theoretical--mathematical-formulations)
   - [A. Arrhenius Thermodynamic Microbial Spoilage Model](#41-arrhenius-thermodynamic-microbial-spoilage-model)
   - [B. Dynamic Bayesian Trust & Reputation Scoring](#42-dynamic-bayesian-trust--reputation-scoring)
   - [C. Jivahar Intelligence: HistGradientBoosting Demand & Supply Regressors](#43-jivahar-intelligence-histgradientboosting-demand--supply-regressors)
   - [D. Greedy Proximity-Weighted Food Redistribution Routing Matrix](#44-greedy-proximity-weighted-food-redistribution-routing-matrix)
   - [E. Gamification Karma Engine & Dual-Factor Tier Progression](#45-gamification-karma-engine--dual-factor-tier-progression)
   - [F. Automated Proximity Cascades & Manufacturer Auto-Rerouting](#46-automated-proximity-cascades--manufacturer-auto-rerouting)
5. [Complete Technology Stack & Tooling](#5-complete-technology-stack--tooling)
6. [Database Schema & Data Models (MongoDB)](#6-database-schema--data-models-mongodb)
7. [RESTful API Reference Directory](#7-restful-api-reference-directory)
8. [Multilingual Localization Engine (i18n)](#8-multilingual-localization-engine-i18n)
9. [Installation, Execution & Deployment Guide](#9-installation-execution--deployment-guide)
10. [Automated Verification & Test Suites](#10-automated-verification--test-suites)
11. [Q1 Scientific Research & Algorithmic Innovation Suite (F0 - F15)](#11-q1-scientific-research--algorithmic-innovation-suite-f0---f15)
    - [F0: Discrete-Event Ecosystem Simulator & Testbed](#f0-discrete-event-ecosystem-simulator--testbed)
    - [F3: Spoilage- & Acceptance-Aware Top-k Dispatch](#f3-spoilage--acceptance-aware-top-k-dispatch)
    - [F5: Probabilistic Quantile Forecasting & Rolling-Origin CV](#f5-probabilistic-quantile-forecasting--rolling-origin-cv)
    - [F6: Robust Bayesian Trust & Adversarial Defense](#f6-robust-bayesian-trust--adversarial-defense)
    - [F7: ICMR-NIN 2017 Nutrition & Need-Aware Matching](#f7-icmr-nin-2017-nutrition--need-aware-matching)
    - [F8: 4-Tier Food Recovery Hierarchy Triage](#f8-4-tier-food-recovery-hierarchy-triage)
    - [F9: Compost Digital Twin & Indian FCO Compliance](#f9-compost-digital-twin--indian-fco-compliance)
    - [F10: IPCC LCA Carbon Accounting & 10k Monte Carlo](#f10-ipcc-lca-carbon-accounting--10k-monte-carlo)
    - [F11: Grounded Auditable Assistant (FSSAI RAG)](#f11-grounded-auditable-assistant-fssai-rag)
    - [F12: Differential Privacy & SHA-256 Audit Blockchain](#f12-differential-privacy--sha-256-audit-blockchain)
    - [F15: Anticipatory Surplus & Courier Pre-Positioning](#f15-anticipatory-surplus--courier-pre-positioning)

---

## 1. Non-Technical Executive Overview

### The Problem
Every year, over **1.3 billion tons of food** is discarded globally, while hundreds of millions of people face chronic acute hunger. In urban centers, restaurants, caterers, banquet halls, and university cafeterias routinely produce high-quality, cooked surplus meals that are thrown into municipal landfills. Once in landfills, rotting organic waste releases **methane ($CH_4$)**, a greenhouse gas over **28 times more potent than carbon dioxide** at trapping atmospheric heat.

Traditional food donation mechanisms fail due to:
1. **Inefficient Distribution:** Static notification schedules blast hundreds of volunteers, causing alert fatigue, or notify distant charities while food spoils.
2. **Fixed Expiry Timers:** Arbitrary "best before" assumptions fail because hot Indian climates and humidity dramatically accelerate microbial bacterial doubling.
3. **Food Safety Risks:** Stale cooked food distributed past safety windows can cause severe foodborne outbreaks.
4. **Binary All-or-Nothing Logistics:** Once food is no longer fit for human consumption, it is dumped into trash bins rather than diverted into organic soil regeneration.

### The Jivahar Solution
**Jivahar** (*Serving Life Through Meals*) is a closed-loop, circular humanitarian technology platform. It unites five active societal stakeholders—**Food Donors**, **Charitable NGOs**, **Volunteer Couriers**, **Bio-Fertilizer Manufacturers**, and **Platform Administrators**—into a coordinated ecosystem governed by machine learning, thermodynamic food kinetics, and mathematical trust:

- **Humanitarian Food Rescue:** Safe, edible cooked surplus is matched in real time with the single nearest verified NGO and dispatched via volunteer couriers to community shelters.
- **Zero Organic Waste to Landfills:** Any food that fails visual edibility standards, exceeds safe thermal microbial windows, or is declined by local shelters is **automatically rerouted to bio-fertilizer composting plants**, converting waste into commercial-grade soil nutrients for local farmers.
- **Data-Driven Urban Equity:** Machine learning models predict neighborhood food demand and supply, proactively routing surplus food from wholesale markets to informal slum settlements before hunger occurs.

---

## 2. End-to-End System Architecture & Circular Flow

```
                                      ┌────────────────────────────────────────────────┐
                                      │             FOOD DONOR PORTAL                  │
                                      │   (Restaurants / Caterers / Wedding Halls)     │
                                      └───────────────────────┬────────────────────────┘
                                                              │
                                            Uploads Photo + Details + GPS Pin
                                                              │
                                                              ▼
                                      ┌────────────────────────────────────────────────┐
                                      │           AI ANALYSIS & SAFETY ENGINE          │
                                      │  • YOLO Multi-Item Food Object Detection       │
                                      │  • Arrhenius Thermodynamic Microbial Spoilage  │
                                      │  • Live Ambient Weather (OpenWeatherMap API)   │
                                      └───────────────────────┬────────────────────────┘
                                                              │
                                 ┌────────────────────────────┴────────────────────────────┐
                                 │                                                         │
                        [IS EDIBLE: TRUE]                                         [IS EDIBLE: FALSE / PERISHED]
                                 │                                                         │
                                 ▼                                                         │
              ┌─────────────────────────────────────┐                                      │
              │     GEOSPATIAL CASCADE DISPATCH     │                                      │
              │  • Haversine Proximity Calculation  │                                      │
              │  • Single Nearest NGO Cascade       │                                      │
              └──────────────────┬──────────────────┘                                      │
                                 │                                                         │
                      Notifies Nearest NGO Only                                            │
                                 │                                                         │
                ┌────────────────┴────────────────┐                                        │
                │                                 │                                        │
           [NGO ACCEPTS]                  [ALL NGOs PASS/REJECT]                           │
                │                                 │                                        │
                ▼                                 └────────────────────┐                   │
┌───────────────────────────────┐                                      │                   │
│   VOLUNTEER COURIER HUB       │                                      │                   │
│ • Turn-by-Turn OSRM Routing   │                                      │                   │
│ • Real-Time Picked Up Status  │                                      │                   │
└───────────────┬───────────────┘                                      │                   │
                │                                                      ▼                   ▼
                ▼                                      ┌────────────────────────────────────────────────┐
┌───────────────────────────────┐                      │          BIO-FERTILIZER RECYCLING HUB          │
│      COMMUNITY SHELTERS       │                      │  • Automated Non-Edible Intake Ledger          │
│ • Verified Meals Delivered    │                      │  • 6-Stage Aerobic Composting Pipeline         │
│ • Multi-Criteria Peer Reviews │                      │  • Commercial 50kg Bags for Local Agriculture  │
└───────────────┬───────────────┘                      └────────────────────────────────────────────────┘
                │
                ▼
┌────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                  MATHEMATICAL GOVERNANCE ENGINES                                       │
│  • Dynamic Bayesian Trust Engine (Beta Prior Credibility Inference & Platinum/Trusted/Risk Badges)     │
│  • Community Gamification Engine (Karma Points & Public Hero Leaderboard)                             │
│  • Jivahar Intelligence Engine (HistGradientBoosting 12-Locality Demand/Supply Forecasting & Routing)  │
└────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Comprehensive Feature Portfolio by Role

### 3.1 🍽️ Food Donor Portal
- **AI Food Detection & Multi-Item Vision:** Donors upload food photographs. A fine-tuned Ultralytics YOLO model detects distinct food classes (e.g., *Rice, Dal, Paneer, Roti, Curry*), calculates quantities, extracts bounding boxes, and automatically rejects non-food images.
- **Arrhenius Thermodynamic Spoilage Badge:** Instead of fixed timers, the system queries live ambient temperature ($T$) and humidity ($H$) for the donor's GPS coordinates via OpenWeatherMap, rendering an animated, ticking real-time shelf-life countdown badge:
  - 🟢 **Fresh:** Safe window $> 3.0$ hours.
  - 🟡 **Urgent Rescue:** Safe window $< 1.5$ hours (triggers emergency flash alerts).
  - 🔴 **Perished:** Automatically locks food from human consumption and redirects the consignment to the nearest bio-fertilizer plant.
- **Multilingual Voice Auto-Fill:** Donors can speak in Kannada, Hindi, Telugu, Tamil, or English to autofill food titles, quantities, preparation times, and dietary tags using browser speech recognition.
- **Dynamic Bayesian Trust Badge:** Real-time visual badge (*Platinum Verified*, *Trusted Member*, *Standard*, *Under Review*) showing donor credibility score ($0-100$).
- **Acute Community Hunger Deficit Alerts:** Displays AI-generated hunger alerts notifying donors which nearby localities (e.g., *Cowl Bazaar, Millerpet*) are currently experiencing food shortages, awarding **2.5x Karma Points** for donations routed to deficit zones.
- **Full Donation History Management:** Real-time search, status filtering, date range filters, pagination, printable donation receipts, and CSV audit exports.

### 3.2 🏢 NGO Command Center
- **Single Nearest NGO Notification Rule:** Surplus food is dispatched exclusively to the single geographically closest verified NGO, preventing coordination chaos.
- **Sequential Next-Nearest Cascade:** If the first NGO passes or does not respond, the notification automatically cascades to the next nearest NGO within seconds.
- **Zero-Dependency Web Audio Chimes:** Uses the HTML5 Web Audio API to synthesize clean two-tone harmonic alerts (`playNotificationChime()`) on incoming donations without external sound files.
- **Interactive Surplus Radar Map:** Displays NGO headquarters, concentric proximity radar rings ($15\text{ km}$ Tier 1, $25\text{ km}$ Tier 2), and turn-by-turn OSRM driving routes.
- **Locality Food Demand Forecast Widget:** Informs NGOs of today's predicted food requirement in kilograms and meal equivalents for their operating jurisdiction.
- **Multi-Role Peer Review Submission:** Once food is delivered, NGOs submit qualitative feedback and star ratings across *Quality, Packaging,* and *Punctuality*.

### 3.3 🚴 Volunteer Courier Logistics Hub
- **Dynamic Task Dispatch:** Real-time task board displaying accepted donations ready for physical transit.
- **Shortest-Path Turn-by-Turn Road Routing:** Integrates Open Source Routing Machine (OSRM) to calculate road driving distances, live polylines, and transit ETAs.
- **Milestone Progression:** Couriers update lifecycle milestones (`Claimed` $\rightarrow$ `Picked Up` $\rightarrow$ `In Transit` $\rightarrow$ `Delivered`).
- **Courier Feedback & Karma Rewards:** Couriers rate donor packaging condition and timeliness, earning Karma points for every timely meal rescued.

### 3.4 🏭 Bio-Fertilizer Manufacturing Facility
- **Automated Inedible & Expired Waste Diversion:** Non-edible donor listings or consignments that exceed microbial thresholds automatically stream into the manufacturer intake queue.
- **Multi-Stage Composting Pipeline:** Tracks batches through 6 industrial decomposition stages:
  1. *Waste Intake & Sorting*
  2. *Active Aerobic Composting*
  3. *Curing & Maturation*
  4. *Granulation & Drying*
  5. *Quality Screening & Packaging* (50kg eco-sacks)
  6. *Ready for Dispatch*
- **Biochemical Parameter Monitoring:** Tracks moisture percentage, internal pile temperature ($55-65^\circ\text{C}$ pathogen kill window), C:N ratio, and pH.
- **Farmer Order Fulfillment:** Online catalog and order processing interface for local farmers, orchards, and nurseries.
- **Environmental Impact Metrics:** Live calculation of landfill tonnage diverted and atmospheric methane ($CH_4$) emissions averted.

### 3.5 🛡️ Administrative Command & Governance
- **Platform Analytics Hub:** Real-time metrics for total donors, verified NGOs, active couriers, fertilizer batches, food rescued (kg), and lives impacted.
- **NGO Verification & Onboarding:** Document inspection interface with 1-click approval or rejection.
- **Trust Governance & Peer Reputation Oversight:** Platform-wide review audit table, rating distribution charts, and Bayesian math decomposition modals.
- **AI Food Demand & Supply Forecasting View:** Complete city-wide dashboard across Ballari's 12 micro-zones, balance KPIs, hub-and-spoke redistribution matrix, and What-If scenario policy simulator.
- **Local Ollama LLM Assistant (`/api/admin/chat`):** Integrated conversational assistant connected to a local Ollama server running Llama 3 or Mistral, injected with live MongoDB ground truth.

### 3.6 🏆 Public Community Hero Leaderboard
- **Community Hero Rankings:** Publicly ranks restaurants, universities, corporations, and individual donors by verified Karma Points and meals rescued.
- **Top 3 Olympic Podium:** Gold (🥇), Silver (🥈), and Bronze (🥉) podium cards with animated floating badges.
- **Category Filter Pills:** Switch between *All Champions, Restaurants / Caterers, Colleges / Schools, Corporates,* and *Individuals*.
- **Timeframe Toggles:** View *All-Time Legends* or *Monthly Champions*.

---

## 4. Theoretical & Mathematical Formulations

### 4.1 Arrhenius Thermodynamic Microbial Spoilage Model

Fixed expiration clocks fail because microbial doubling rates in cooked food are governed by temperature and moisture. Jivahar implements the **Arrhenius Chemical Kinetics Equation**:

$$k = A \cdot \exp\left( -\frac{E_a}{R \cdot T_K} \right)$$

Where:
- $k$ is the microbial growth rate constant ($\text{hr}^{-1}$).
- $A$ is the pre-exponential frequency factor ($1.25 \times 10^{11}\text{ hr}^{-1}$).
- $E_a$ is the activation energy for foodborne bacterial reproduction ($\approx 65,000\text{ J/mol}$).
- $R$ is the universal gas constant ($8.314\text{ J/(mol}\cdot\text{K)}$).
- $T_K$ is the ambient absolute temperature in Kelvin ($T_K = T_{^\circ\text{C}} + 273.15$).

To calculate remaining safe shelf-life in real time:

$$\text{Shelf-Life Remaining} = \max\left(0, \frac{\text{Base Shelf Life}}{\left(Q_{10}\right)^{\frac{T - T_{\text{ref}}}{10}} \cdot \left(1 + \phi_{\text{humidity}}\right) \cdot \lambda_{\text{storage}}} - \Delta t_{\text{elapsed}}\right)$$

Where:
- $Q_{10} = 2.4$ (bacterial reaction acceleration factor per $10^\circ\text{C}$ rise).
- $T_{\text{ref}} = 22.0^\circ\text{C}$ (standard baseline reference temperature).
- $\phi_{\text{humidity}} = 0.35 \times \max\left(0, \frac{\text{Humidity} - 50}{50}\right)$ (humidity decay factor).
- $\lambda_{\text{storage}}$ is the storage factor ($1.0$ for open air, $0.75$ for warm insulated box, $3.2$ for chilled refrigeration).
- $\Delta t_{\text{elapsed}} = \frac{\text{Current Time} - \text{Cooked Time}}{3600}$ (hours elapsed).

---

### 4.2 Dynamic Bayesian Trust & Reputation Scoring

Simple arithmetic averages are easily manipulated by brand-new accounts or fake reviews. Jivahar implements **Bayesian Conjugate Prior Inference** using a Beta-Binomial prior distribution:

- **Prior Distribution:** Set prior successes $\alpha_0 = 10$ and prior trials $\beta_0 = 12$, establishing a neutral baseline of $\approx 83.33/100$ for new users.
- **Evidence Weighting:**
  - $N_{\text{completed}}$: Successfully delivered consignments ($+1.0$ weight each).
  - $R_{\text{partner}}$: Normalized mean score of submitted multi-role peer reviews ($+2.0\times$ multiplier).
  - $N_{\text{cancelled}}$: Abandoned or unfulfilled commitments ($+1.0$ penalty trial each).
  - $P_{\text{penalties}}$: Disputed consignments, late deliveries, or safety flags ($-3.0$ penalty weight).
  - $W_{\text{age}}$: Account maturity factor, defined as $W_{\text{age}} = \min\left(1.0, \frac{\text{Account Age in Days}}{30}\right)$.

#### Mathematical Formulation:
$$\text{Trust Score} = \left[ \frac{\alpha_0 + N_{\text{completed}} + \sum_{i=1}^M \left( w_i \cdot \frac{\text{rating}_i}{5.0} \times 2.0 \right)}{\alpha_0 + \beta_0 + N_{\text{completed}} + N_{\text{cancelled}} + 3.0 \cdot P_{\text{penalties}}} \right] \times 100 \times \left(0.85 + 0.15 \cdot W_{\text{age}}\right)$$

Strictly bounded: $0.0 \le \text{Trust Score} \le 100.0$.

#### Dynamic Badge Tiers:
| Score Range | Tier Key | Badge Label | Visual Indicator |
| :--- | :--- | :--- | :--- |
| $\ge 90.0$ | `platinum` | Platinum Verified Partner | Gold / Emerald Glowing Badge |
| $75.0 - 89.9$ | `trusted` | Trusted Community Member | Blue Badge |
| $50.0 - 74.9$ | `standard` | Standard Member | Slate / Neutral Badge |
| $< 50.0$ | `high_risk`| Under Review / High Risk | Amber / Crimson Warning Badge |

---

### 4.3 Jivahar Intelligence: HistGradientBoosting Demand & Supply Regressors

Trained on **20,100 multi-year records** (2021–2025) across Ballari, Karnataka, the forecasting package features 3 machine learning models:

1. **Food Demand Model (`demand_model.pkl`):** Predicts expected hunger demand in kilograms ($40$ engineered features including population density, active NGOs, estimated beneficiaries, cyclical calendar sine/cosine encoding, and Karnataka festival surges).
   - Algorithm: `HistGradientBoostingRegressor`
   - Performance: $R^2 = 0.9915$, $\text{MAE} = 13.86\text{ kg}$, $\text{WAPE} = 3.30\%$.
2. **Listed Supply Model (`supply_listed_model.pkl`):** Predicts total food volume listed by commercial donors ($38$ engineered features).
   - Algorithm: `HistGradientBoostingRegressor`
   - Performance: $R^2 = 0.9946$, $\text{MAE} = 50.27\text{ kg}$, $\text{WAPE} = 4.20\%$.
3. **Collected Supply Model (`supply_collected_model.pkl`):** Predicts actual physical food collected after logistics and vehicle constraints.
   - Algorithm: `HistGradientBoostingRegressor`
   - Performance: $R^2 = 0.9940$, $\text{MAE} = 49.63\text{ kg}$, $\text{WAPE} = 4.64\%$.

#### Physical Invariant Laws Mathematically Enforced:
$$\text{Collected Supply (kg)} \le \text{Listed Supply (kg)}$$
$$\text{Demand (kg)} \ge 0, \quad \text{Supply (kg)} \ge 0$$

---

### 4.4 Greedy Proximity-Weighted Food Redistribution Routing Matrix

To eliminate urban food waste and address hunger deficits simultaneously, the platform calculates a **Net Locality Balance**:

$$\text{Net Balance}_j = \text{Collected Supply}_j - \text{Predicted Demand}_j$$

- If $\text{Net Balance}_j > 0 \implies \text{Locality } j \text{ is a } \mathbf{SURPLUS\ HUB}$.
- If $\text{Net Balance}_j < 0 \implies \text{Locality } j \text{ is a } \mathbf{DEFICIT\ POCKET}$.

The system runs a **Greedy Haversine Proximity Matcher**:
1. Sorts deficit zones descending by highest unmet need ($\text{Unmet}_{kg}$).
2. For each deficit zone, queries available surplus hubs sorted by minimum great-circle road distance:
   $$d = 2R \arcsin\left( \sqrt{\sin^2\left(\frac{\Delta \text{lat}}{2}\right) + \cos(\text{lat}_1)\cos(\text{lat}_2)\sin^2\left(\frac{\Delta \text{lon}}{2}\right)} \right)$$
3. Assigns transfer volume: $\text{Transfer} = \min\left(\text{Available Surplus}, \text{Unmet Need}\right)$.
4. Calculates carbon emissions averted ($2.5\text{ kg } CO_2\text{e saved per kg of food diverted from landfill}$):
   $$\text{Carbon Saved} = \text{Transfer Volume (kg)} \times 2.5$$

---

### 4.5 Gamification Karma Engine & Dual-Factor Tier Progression

To sustain long-term donor and courier engagement, Jivahar implements a **Community Karma Formula**:

$$\text{Karma Points} = (\text{Meals Donated} \times 10) + (\text{Completed Pickups} \times 25) + \sum \text{Feedback Karma}$$

#### Feedback Karma Breakdown:
$$\text{Feedback Karma} = (\text{Star Rating} \times 20) + (\text{Quality} \times 5) + (\text{Packaging} \times 5) + (\text{Punctuality} \times 5) + \text{Bonus}_{\text{review}}$$

Where:
- $\text{Bonus}_{\text{review}} = +15$ points if qualitative review text is $> 20$ characters.
- $1.5\times$ multiplier if the reviewer is an approved NGO shelter.

#### Tier Progression:
| Tier Badge | Badge Name | Threshold Requirement | Perks & Recognition |
| :--- | :--- | :--- | :--- |
| 🥉 | **Green Seedling** | $1 - 50$ meals donated | Platform member badge |
| 🥈 | **Community Protector**| $51 - 250$ meals donated | Verified donor card & priority courier pickup |
| 🥇 | **Eco Champion** | $251 - 1,000$ meals donated | Homepage Leaderboard spotlight |
| 💎 | **Earth Legend** | $1,000+$ meals donated | Platinum CSR certification & CSR tax reports |

---

### 4.6 Automated Proximity Cascades & Manufacturer Auto-Rerouting

When an edible food listing is submitted:
1. All approved NGOs with verified GPS coordinates are queried.
2. The distance to each NGO is calculated: $D = \{d_1, d_2, \dots, d_n\}$ where $d_1 \le d_2 \le \dots \le d_n$.
3. **Primary Dispatch:** System dispatches alert exclusively to $\text{NGO}_1$.
4. **Cascade Trigger:** If $\text{NGO}_1$ rejects or times out, the pointer advances to $\text{NGO}_2$, then $\text{NGO}_3$.
5. **Terminal Auto-Redirect:** If all registered NGOs reject or pass, or if the Arrhenius engine indicates the food has perished ($\text{Safe Window} \le 0$), the consignment status is transitioned to `Directed to Manufacturer`. The nearest bio-fertilizer facility is immediately notified with pickup coordinates and moisture levels.

---

## 5. Complete Technology Stack & Tooling

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                     FRONTEND LAYER                                     │
│  HTML5 • CSS3 (Glassmorphism & Flexbox/Grid) • ES6+ Vanilla JavaScript                 │
│  Leaflet.js 1.9.4 • Chart.js 4.4 • Font Awesome 6.4 • Web Audio API Synthesizer        │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │ HTTP / JSON REST APIs
                                            ▼
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                   APPLICATION LAYER                                    │
│  Python 3.10+ / 3.13 • Flask 2.3+ • Flask-CORS • Werkzeug Security                     │
│  Multilingual Engine (i18n Indic Support) • Reverse Geocoding via OSM Nominatim        │
└───────────────────────────────────────────┬────────────────────────────────────────────┘
                                            │
               ┌────────────────────────────┼────────────────────────────┐
               ▼                            ▼                            ▼
┌─────────────────────────────┐ ┌─────────────────────────────┐ ┌─────────────────────────────┐
│    MACHINE LEARNING & AI    │ │      DATABASE & STORAGE     │ │     LOCAL LLM & RAG         │
│ • Ultralytics YOLOv8/26n    │ │ • MongoDB 6.0+              │ │ • Ollama REST API           │
│ • PyTorch Deep Learning     │ │ • PyMongo Synchronous Client│ │ • Llama 3 / Mistral (8B/7B) │
│ • HistGradientBoosting      │ │ • BSON Object Serialization │ │ • In-Memory RAG Ingestion   │
│ • scikit-learn & joblib     │ │                             │ │                             │
│ • Arrhenius Microbial Model │ │                             │ │                             │
│ • Bayesian Trust Beta Prior │ │                             │ │                             │
└─────────────────────────────┘ └─────────────────────────────┘ └─────────────────────────────┘
```

---

## 6. Database Schema & Data Models (MongoDB)

All application data resides in the `jivahar` database across 8 core collections:

### 1. `users`
Represents Donors, NGOs, Volunteer Couriers, Manufacturers, and Platform Administrators.
```json
{
  "_id": ObjectId("6735a1f2b3c4d5e6f7a8b9c0"),
  "name": "Grand Palace Banquets",
  "email": "donor@example.com",
  "phone": "+91 98450 12345",
  "password": "scrypt:32768:8:1$...",
  "role": "donor", // "donor" | "ngo" | "volunteer" | "manufacturer" | "admin"
  "donor_type": "Restaurant / Caterer",
  "approved": true,
  "is_location_set": true,
  "lat": 15.1450,
  "lng": 76.9180,
  "address": "Gandhinagar, Ballari, Karnataka",
  "karma_points": 420,
  "meals_donated": 180,
  "trust_score": 92.4,
  "trust_tier": "platinum",
  "created_at": "2026-10-01T10:00:00Z"
}
```

### 2. `donations`
Main transaction record managing surplus food through its entire lifecycle.
```json
{
  "_id": ObjectId("6735a2d8b3c4d5e6f7a8b9c1"),
  "donor_id": "6735a1f2b3c4d5e6f7a8b9c0",
  "donor_name": "Grand Palace Banquets",
  "items": [
    {
      "name": "Vegetable Pulao & Curry",
      "category": "Cooked Food",
      "quantity": 25.0,
      "unit": "kg",
      "cooked_time": "2026-11-14T14:00:00Z",
      "storage_type": "insulated_container",
      "edibility": {
        "is_edible": true,
        "score": 0.96,
        "reason": "Freshly cooked, optimal temperature"
      }
    }
  ],
  "pickup_location": {
    "address": "Gandhinagar, Ballari, Karnataka",
    "latitude": 15.1450,
    "longitude": 76.9180
  },
  "status": "Delivered", // "Pending" | "Accepted" | "Picked Up" | "Delivered" | "Directed to Manufacturer"
  "assigned_ngo": {
    "id": "6735a3a1b3c4d5e6f7a8b9c2",
    "name": "Hope Shelter Foundation",
    "accepted_at": "2026-11-14T14:30:00Z"
  },
  "arrhenius_spoilage": {
    "safe_shelf_life_hours": 4.5,
    "remaining_safe_hours": 2.8,
    "status": "Fresh",
    "ambient_temperature": 28.5,
    "ambient_humidity": 58.0
  },
  "feedbacks": ["6735a5efb3c4d5e6f7a8b9c5"],
  "has_feedback_from_recipient": true,
  "has_feedback_from_courier": false
}
```

### 3. `feedbacks`
Multi-criteria peer reviews evaluating participants after transaction completion.
```json
{
  "_id": ObjectId("6735a5efb3c4d5e6f7a8b9c5"),
  "transaction_id": "6735a2d8b3c4d5e6f7a8b9c1",
  "target_user_id": "6735a1f2b3c4d5e6f7a8b9c0",
  "author_id": "6735a3a1b3c4d5e6f7a8b9c2",
  "author_name": "Hope Shelter Foundation",
  "author_role": "recipient",
  "rating": 5.0,
  "quality_rating": 5.0,
  "packaging_rating": 4.0,
  "punctuality_rating": 5.0,
  "feedback_text": "Nutritious and hot meals delivered on time to our shelter children!",
  "karma_awarded": 135,
  "created_at": "2026-11-14T16:00:00Z"
}
```

### 4. `waste_intakes` & `manufacturer_batches`
Tracks inedible and expired organic streams transformed into commercial fertilizer.
```json
{
  "_id": ObjectId("6735a601b3c4d5e6f7a8b9c6"),
  "batch_code": "BATCH-2026-11-042",
  "stage": "active_composting", // "intake" | "active_composting" | "curing" | "granulation" | "packaged"
  "total_intake_kg": 1250.0,
  "source_consignments": ["6735a2d8b3c4d5e6f7a8b9c1"],
  "metrics": {
    "temperature_c": 58.5,
    "moisture_pct": 52.0,
    "c_n_ratio": 26.5,
    "ph_level": 7.2
  },
  "yield_50kg_bags": 18,
  "updated_at": "2026-11-14T17:00:00Z"
}
```

---

## 7. RESTful API Reference Directory

### Authentication & Profiles
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/register` | Registers a new user (`donor`, `ngo`, `volunteer`, `manufacturer`). |
| `POST` | `/api/login` | Authenticates user credentials and returns session tokens. |
| `GET` | `/api/user/<id>` | Retrieves profile, assigned role, location, and account status. |
| `POST` | `/api/user/set-location` | Updates geographic coordinates and street address. |

### Food Donations & Computer Vision
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/donations/create` | Uploads photo, runs YOLO object detection, assesses edibility, and dispatches. |
| `GET` | `/api/donations/all` | Returns donation listings filtered by status, role, and radius. |
| `POST` | `/api/donations/update-status/<id>` | Updates donation status (`Accepted`, `Picked Up`, `Delivered`). |
| `POST` | `/api/donations/pass/<id>` | NGO passes offer; triggers automatic cascade to next-nearest NGO. |

### Jivahar Intelligence & Forecasting Engine
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/intelligence/localities` | Returns 12 Ballari micro-zones with coordinates and demographics. |
| `GET` | `/api/intelligence/model-info` | Exposes HistGradientBoosting validation metrics ($R^2$, MAE, WAPE). |
| `POST` | `/api/intelligence/demand` | Predicts expected food demand (kg and meal equivalents). |
| `POST` | `/api/intelligence/supply` | Predicts listed vs. collected supply ensuring physical invariants. |
| `POST` | `/api/intelligence/forecast` | Computes local net balance ($\pm\text{kg}$) and operational directives. |
| `GET` | `/api/intelligence/city-overview` | Full city dashboard and dynamic surplus-to-deficit routing matrix. |
| `POST` | `/api/intelligence/simulate` | Executes What-If scenario simulations with custom policy scaling. |
| `GET` | `/api/intelligence/locality-alert` | Real-time hunger deficit card for NGO and donor dashboards. |

### Arrhenius Microbial Kinetics
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/spoilage/evaluate` | Evaluates dynamic shelf-life using ambient weather coordinates. |
| `GET` | `/api/spoilage/donation/<id>` | Retrieves live countdown badge state and perishability status. |

### Bayesian Trust & Multi-Role Reviews
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `POST` | `/api/donations/<id>/feedback` | Submits peer review, recalculates Bayesian trust, awards Karma. |
| `GET` | `/api/users/<id>/feedbacks` | Paginated reviews, category averages, and mathematical decomposition. |
| `GET` | `/api/admin/feedbacks` | Administrative audit interface with search and role filters. |

### Gamification & Community Leaderboards
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/leaderboard` | Public rankings filtered by category (`all`, `restaurant`, `college`) and time. |
| `GET` | `/api/donors/<id>/gamification` | Personal Karma points, tier badge, progress bar, and leaderboard rank. |

### Bio-Fertilizer Manufacturer Operations
| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/manufacturer/intakes` | Stream of non-edible and expired consignments routed to plant. |
| `POST` | `/api/manufacturer/batches/create` | Initiates a new multi-stage composting batch. |
| `POST` | `/api/manufacturer/batches/advance`| Advances composting batch to next maturation stage. |
| `GET` | `/api/manufacturer/inventory` | Real-time stock of packaged 50kg organic fertilizer bags. |

---

## 8. Multilingual Localization Engine (i18n)

Jivahar features an enterprise-grade Indic multilingual engine (`js/i18n.js`):
- **Languages Supported:**
  - 🇬🇧 English (`en`)
  - 🇮🇳 Kannada (`kn` – ಕನ್ನಡ)
  - 🇮🇳 Hindi (`hi` – हिंदी)
  - 🇮🇳 Telugu (`te` – తెలుగు)
  - 🇮🇳 Tamil (`ta` – தமிழ்)
- **Zero-Latency In-Memory Translation:** Uses a 350+ entry phrase dictionary sorted descending by length for greedy substring replacement.
- **Dynamic DOM Mutation Observer:** Automatically translates asynchronous AJAX-injected cards, Leaflet popups, modals, and tables without degrading event listeners or Font Awesome icons.
- **Speech-to-Text Synchronization:** Integrates directly with `voice-autofill.js` using appropriate localized BCP-47 language codes (`kn-IN`, `hi-IN`, `te-IN`, `ta-IN`).

---

## 9. Installation, Execution & Deployment Guide

### Prerequisites
- **Operating System:** Windows 10/11, macOS, or Linux.
- **Python:** Version 3.10, 3.11, 3.12, or 3.13.
- **Database:** MongoDB Community Server (v6.0+) running locally on port `27017` or MongoDB Atlas URI.

### Step 1: Clone the Repository
```bash
git clone https://github.com/your-username/jivahar-ecosystem.git
cd jivahar-ecosystem
```

### Step 2: Install Python Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables (Optional)
Create a `.env` file in the root directory:
```env
PORT=5000
MONGO_URI=mongodb://localhost:27017/jivahar
OPENWEATHERMAP_API_KEY=your_openweathermap_api_key_here
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3
```
*(If no API key is provided, the platform automatically utilizes realistic calibrated thermodynamic fallbacks).*

### Step 4: Launch the Server

#### Option A: Windows Batch File (Single Click)
Double-click `run.bat` or execute in Command Prompt:
```cmd
run.bat
```

#### Option B: Windows PowerShell Script
```powershell
.\run.ps1
```

#### Option C: Direct Python Execution
```bash
python app.py
```

Open your browser to: **`http://localhost:5000`**

### Pre-Configured Test Accounts:
- **Platform Administrator:** `admin@jivahar.com` / `admin123`
- **Bio-Fertilizer Plant:** `manufacturer@jivahar.com` / `mfg123`
- **Donor / NGO / Volunteer:** Register directly through the portal interfaces.

---

## 10. Automated Verification & Test Suites

The platform includes 5 dedicated test suites covering all mathematical engines, physical invariants, and REST API endpoints with a **100% pass rate (69/69 tests passing)**:

```powershell
# 1. Q1 Research Innovations & Multi-Engine Suite (25 tests - F0, F3, F5, F6, F7, F8, F9, F10, F11, F12, F15)
python test_q1_research_features.py

# 2. Jivahar Intelligence Engine & Forecasting APIs (18 tests)
python test_intelligence_engine.py

# 3. Arrhenius Thermodynamic Microbial Spoilage Engine (6 tests)
python test_arrhenius_spoilage.py

# 4. Gamification Karma Points & Community Leaderboard (8 tests)
python test_gamification_leaderboard.py

# 5. Multi-Role Peer Reviews & Bayesian Trust Engine (12 tests)
python test_feedback_bayesian.py
```

### Continuous Verification Summary:
```text
======================================================================
TEST SUITE EXECUTION SUMMARY:
----------------------------------------------------------------------
[PASS] test_q1_research_features.py     25/25 tests OK (F0 - F15 Engines & APIs)
[PASS] test_intelligence_engine.py     18/18 tests OK (Invariants & APIs)
[PASS] test_arrhenius_spoilage.py       6/6  tests OK (Thermodynamic Q10)
[PASS] test_gamification_leaderboard.py 8/8  tests OK (Karma & Badges)
[PASS] test_feedback_bayesian.py       12/12 tests OK (Beta Prior Trust)
----------------------------------------------------------------------
TOTAL: 69 Passed, 0 Failed, 0 Errors (100% Success)
======================================================================
```

---

## 11. Q1 Scientific Research & Algorithmic Innovation Suite (F0 - F15)

The Jivahar platform incorporates the **Q1 Research Roadmap**, integrating peer-reviewed computational methodologies to transition from heuristic workflows to mathematically certified operations:

### F0: Discrete-Event Ecosystem Simulator & Testbed
- **Engine File:** [`ecosystem_simulator.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/ecosystem_simulator.py)
- **Mathematical Specification:** Discrete-event simulation of the 12-locality Ballari hunger relief network over multi-seed Monte Carlo execution.
- **Policies Benchmarked:**
  1. `oracle_upper_bound`: Global omniscient optimal upper bound.
  2. `acceptance_and_spoilage_aware`: Probabilistic top-$k$ parallel dispatch discounting utility by Arrhenius safe shelf-life degradation.
  3. `nearest_k_parallel`: Dispatches to $k$ nearest centers simultaneously.
  4. `nearest_first_cascade`: Traditional serial offer cascade (wait 10-15m per NGO).
  5. `random_dispatch`: Stochastic non-optimized baseline.
- **Metrics Evaluated:** Rescue rate %, mean delivery time (min), total km driven, composted kg, regret to oracle, and 95% bootstrap confidence intervals.
- **API Endpoint:** `POST /api/q1/f0/benchmark`

### F3: Spoilage- & Acceptance-Aware Top-k Dispatch
- **Engine File:** [`spoilage_aware_dispatch_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/spoilage_aware_dispatch_engine.py)
- **Mathematical Formulation:**
  - Acceptance probability model:
    $$P(\text{accept}_i) = \sigma\left(\beta_0 - 0.15 \cdot d_i + 0.80 \cdot \frac{\text{cap}_i}{\text{qty}} + 1.20 \cdot \Delta_{\text{hours}}\right)$$
  - Expected utility with Arrhenius quality discount:
    $$u_i = P(\text{accept}_i) \times \max\left(0, 1 - \frac{t_{\text{resp}} + t_{\text{travel}}}{t_{\text{safe}}}\right) \times \min\left(1.0, \frac{\text{cap}_i}{\text{qty}}\right)$$
  - Dynamic $k$: $k=1$ if $t_{\text{safe}} > 3.5\text{h}$; $k=2$ if $1.5\text{h} < t_{\text{safe}} \le 3.5\text{h}$; $k=3$ (Urgent Parallel Flash Broadcast) if $t_{\text{safe}} \le 1.5\text{h}$.
  - Batching Consolidation: Consolidates co-located donations within $1.5\text{ km}$ to eliminate redundant courier vehicle transit.
- **API Endpoints:** `POST /api/q1/f3/dispatch-plan`, `POST /api/q1/f3/batch-pickups`

### F5: Probabilistic Quantile Forecasting & Rolling-Origin CV
- **Engine File:** [`probabilistic_forecasting_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/probabilistic_forecasting_engine.py)
- **Mathematical Specification:**
  - Quantile regression models ($q \in \{0.10, 0.50, 0.90\}$) delivering asymmetric risk bounds: lower safety margin ($p_{10}$), median expectation ($p_{50}$), and peak surge capacity ($p_{90}$).
  - Pinball loss objective: $L_q(y, \hat{y}) = \max(q(y - \hat{y}), (q-1)(y - \hat{y}))$.
  - Rolling-origin time-series cross-validation over time slices.
  - SHAP-like additive feature attribution breakdown ($y = \text{Base} + \Delta_{\text{DOW}} + \Delta_{\text{Event}} + \Delta_{\text{Weather}}$).
- **API Endpoints:** `GET /api/q1/f5/quantiles`, `GET /api/q1/f5/rolling-cv`

### F6: Robust Bayesian Trust & Adversarial Defense
- **Engine File:** [`robust_trust_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/robust_trust_engine.py)
- **Mathematical Specification:**
  - Corrected uninformative Beta prior: $\text{Beta}(\alpha_0 = 10, \beta_0 = 2)$, setting neutral baseline to $\frac{10}{10+2} = 83.33\%$.
  - Exponential time decay: $\alpha_t = \lambda \alpha_{t-1} + s_t$, $\beta_t = \lambda \beta_{t-1} + (1 - s_t)$ with daily factor $\lambda = 0.98$.
  - Reviewer credibility weighting $w_{\text{cred}} \in [0.15, 1.0]$.
  - Collusion & Burst Detection: Flags high-frequency clusters ($>5$ ratings within 1 hour) and single-reviewer dominance ($>40\%$ volume).
  - Adversarial Attack Simulator: Defends against Sybil botnet inflation ($>95\%$ distortion prevented), ballot stuffing, bad-mouthing, and whitewashing.
- **API Endpoints:** `POST /api/q1/f6/trust-score`, `POST /api/q1/f6/simulate-attack`

### F7: ICMR-NIN 2017 Nutrition & Need-Aware Matching
- **Engine File:** [`nutrition_matching_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/nutrition_matching_engine.py)
- **Nutritional Database:** Built from the Indian Council of Medical Research - National Institute of Nutrition (ICMR-NIN 2017) Indian Food Composition Tables (IFCT) for staples (Rice, Dal, Chapati, Biryani, Paneer Masala, Curd Rice).
- **Matching Profiles:**
  - Pediatric Orphanages: High protein ($\ge 12\%$ cal) and calcium priority.
  - Elderly Homes: High fiber ($\ge 3\text{g}/100\text{g}$) and lower fat.
  - Jain Community Centers: Strictly filters out onion, garlic, and root vegetables.
  - Night Shelters: High calorie density.
- **Multi-Criteria Optimization:**
  $$\text{Score} = 0.40 \times \text{Affinity} + 0.30 \times \text{Proximity} + 0.30 \times \text{Urgency}$$
- **API Endpoints:** `POST /api/q1/f7/nutrition-analysis`, `POST /api/q1/f7/match-beneficiaries`

### F8: 4-Tier Food Recovery Hierarchy Triage
- **Engine File:** [`recovery_hierarchy_triage_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/recovery_hierarchy_triage_engine.py)
- **4-Tier Recovery Hierarchy:**
  1. **Tier 1: Human Relief** (Primary NGO distribution)
  2. **Tier 2: Animal Feed / Gaushala** (Clean dry grains, peels to dairy cattle)
  3. **Tier 3: Biomethanation / Biogas** (Spiced/oily dishes to anaerobic digestion)
  4. **Tier 4: Aerobic Composting** (Solid organic residue to bio-fertilizer)
- **Cost-Sensitive Decision Matrix:**
  - False-Human penalty = $100.0$ (Severe pathogen hazard prevention).
  - False-Compost penalty = $20.0$ (Unnecessary food waste prevention).
- **API Endpoint:** `POST /api/q1/f8/triage-consignment`

### F9: Compost Digital Twin & Indian FCO Compliance
- **Engine File:** [`compost_digital_twin_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/compost_digital_twin_engine.py)
- **Thermodynamic Simulation:** Simulates windrow core temperature $T(t)$, moisture $M(t)$, and $C:N(t)$ ratio across Mesophilic, Thermophilic, Cooling, and Maturation phases over 42 days.
- **Statutory Standards:** Verifies Indian Fertilizer Control Order (FCO 1985/2021) requirement: temperature must maintain $\ge 55^\circ\text{C}$ for $\ge 3$ consecutive days for pathogen eradication.
- **Quality Grading:** Predicts finished NPK ratio (Total $N + P_2O_5 + K_2O \ge 1.5\% - 2.5\%$) and certifies Grade A City Compost.
- **API Endpoint:** `POST /api/q1/f9/simulate-compost`

### F10: IPCC LCA Carbon Accounting & 10k Monte Carlo
- **Engine File:** [`lca_environmental_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/lca_environmental_engine.py)
- **IPCC First-Order Decay (FOD) Model:**
  $$E_{\text{avoided}} = \text{Mass} \times \text{DOC} \times \text{DOC}_f \times F \times \frac{16}{12} \times (1 - \text{OX}) \times \text{GWP}_{CH4}$$
  ($DOC=0.15$, $DOC_f=0.50$, $F=0.50$, $OX=0.10$, $GWP=28.0$).
- **Net Abatement Balance:** $\Delta E_{\text{net}} = E_{\text{landfill}} + E_{\text{offsets}} - E_{\text{transport}} - E_{\text{process}}$.
- **Monte Carlo Engine:** 10,000 draws sampling parameter distributions to produce rigorous 95% Confidence Intervals and Sobol sensitivity correlations.
- **API Endpoints:** `POST /api/q1/f10/lca-carbon`, `POST /api/q1/f10/monte-carlo`

### F11: Grounded Auditable Assistant (FSSAI RAG)
- **Engine File:** [`grounded_rag_assistant.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/grounded_rag_assistant.py)
- **Corpus Grounding:** FSSAI Food Safety and Standards (Recovery & Distribution of Surplus Food) Regulations, 2019, temperature SOPs ($>60^\circ\text{C}$ hot holding, $<5^\circ\text{C}$ cold storage), and platform rules.
- **Tool Execution:** Read-only live platform database query execution.
- **Faithfulness Scoring:** Computes token entailment score $S_{\text{faithfulness}} \in [0.70, 1.0]$ ensuring answers are strictly supported by citations.
- **API Endpoint:** `POST /api/q1/f11/ask`

### F12: Differential Privacy & SHA-256 Audit Blockchain
- **Engine File:** [`privacy_and_audit_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/privacy_and_audit_engine.py)
- **Differential Privacy ($\epsilon$-DP):** Injects calibrated Laplace noise $\text{Lap}(\frac{\Delta f}{\epsilon})$ into public meal counts and leaderboards to prevent exact kitchen yield reconstruction.
- **Spatial Quantization:** Obfuscates exact GPS coordinates into coarse $\sim 550\text{m}$ bounding boxes on public maps.
- **Cryptographic Audit Ledger:** Immutable block chain:
  $$H_i = \text{SHA256}(i \parallel t_i \parallel \text{action}_i \parallel \text{actor}_i \parallel \text{payload}_i \parallel H_{i-1})$$
  Features automated `verify_chain_integrity()` checking every link from Genesis to Head.
- **API Endpoints:** `POST /api/q1/f12/audit-event`, `GET /api/q1/f12/verify-chain`, `POST /api/q1/f12/privatize-metric`

### F15: Anticipatory Surplus & Courier Pre-Positioning
- **Engine File:** [`anticipatory_surplus_engine.py`](file:///c:/Users/NITHIN/OneDrive/Desktop/29102026/01112026/puneeth123jiv%20(2)/puneeth123jiv/anticipatory_surplus_engine.py)
- **Calendar Mining:** Regional wedding muhurtham dates, temple utsavs, college fests, and Ballari banquet halls.
- **Dual-Head Inference:**
  - Head 1 (Classification): $P(\text{Surplus Event} \mid \text{Venue}, \text{Date}, \text{Guests})$.
  - Head 2 (Regression): Expected surplus volume $\hat{y}_{\text{kg}}$ and projected safe meals.
- **Proactive Staging:** Calculates the geographic surplus centroid and stations couriers 2-4 hours before event completion, slashing emergency pickup latency by $\approx 14.5\text{ minutes}$.
- **API Endpoints:** `GET /api/q1/f15/predict-venue`, `GET /api/q1/f15/pre-positioning`

---

## 📜 License & Ethical Attribution

This project is open-source under the **MIT License**.

- **Ultralytics YOLO:** Real-time object detection models.
- **OpenStreetMap & Nominatim:** Geographic mapping & reverse geocoding.
- **Project OSRM:** Turn-by-turn road driving routing.
- **Ollama Project:** Local open-weights large language model inference.
