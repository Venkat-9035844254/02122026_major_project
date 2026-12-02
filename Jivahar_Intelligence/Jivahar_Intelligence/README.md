# Jivahar Intelligence 🌾

**Standalone Machine Learning Forecasting Engine for Food Redistribution**

`Jivahar Intelligence` is a standalone, lightweight, and modular Machine Learning package developed for the **Jivahar** food redistribution ecosystem. It forecasts hyper-local daily food demand and food supply across urban localities, empowering automated surplus routing and deficit alleviation.

> [!NOTE]
> This module is intentionally decoupled from web frameworks, user interfaces, and database drivers. It contains only trained machine learning pipelines, preprocessing objects, serialization artifacts, and a pure Python inference API ready for seamless integration into future services (e.g., Flask backends, batch jobs, AWS Lambda, or Celery workers).

---

## 1. Core Objectives & Capabilities

1. **Food Demand Prediction (Model 1):**
   - Forecasts the expected food requirement (in kilograms) for a given locality on a given date.
   - Captures community vulnerability, beneficiary counts, active NGO capacity, historical lag demands, and festival feeding surges.

2. **Food Supply Prediction (Model 2):**
   - **Listed Food Supply (kg):** Forecasts gross food donations pledged by restaurants, banquet halls, choultries, APMC markets, and catering services.
   - **Collected Food Supply (kg):** Forecasts actual recoverable food volume post-collection logistics, volunteer routing, and weather impact.

3. **Physical Invariant Enforcement:**
   - Mathematically enforces: $$\text{Collected Supply (kg)} \le \text{Listed Supply (kg)}$$ under all operational scenarios and model predictions.

4. **Food Redistribution Balance Engine:**
   - Synthesizes demand and collected supply to compute net balance:
     $$\text{Net Balance (kg)} = \text{Collected Supply (kg)} - \text{Demand (kg)}$$
   - Designates operational status (`SURPLUS` vs. `DEFICIT`) and provides automated logistics routing recommendations.

---

## 2. Simulated Geography: Ballari Locality Cluster

Simulates 12 distinct localities in and around **Ballari, Karnataka**:

| Area ID | Locality Name | Population | Density (/km²) | Base NGOs | Base Donors | Profile Archetype |
|---|---|---|---|---|---|---|
| `LOC_01_GANDHINAGAR` | Gandhinagar | 46,000 | 8,200 | 5 | 28 | Commercial & Residential Hub |
| `LOC_02_COWL_BAZAAR` | Cowl Bazaar | 54,000 | 13,500 | 7 | 22 | High-Density Slum & Traditional Market |
| `LOC_03_BRUCEPET` | Brucepet | 39,000 | 10,500 | 4 | 26 | High-Density Commercial/Residential |
| `LOC_04_CANTONMENT` | Cantonment | 33,000 | 5,800 | 3 | 18 | Institutional & Transport Hub |
| `LOC_05_MILLERPET` | Millerpet | 29,000 | 11,200 | 4 | 16 | Dense Historic Pockets |
| `LOC_06_PATEL_NAGAR` | Patel Nagar | 23,000 | 4,900 | 2 | 14 | Medium-Density Residential |
| `LOC_07_RAGHAVENDRA_COLONY` | Raghavendra Colony | 26,000 | 5,200 | 2 | 15 | Emerging Residential Colony |
| `LOC_08_SATYANARAYANAPET` | Satyanarayanapet | 36,000 | 9,800 | 4 | 20 | Market Streets & Residences |
| `LOC_09_RADIO_PARK` | Radio Park | 21,000 | 4,600 | 2 | 12 | Low-Density Residential |
| `LOC_10_HAVAMBHAVI` | Havambhavi | 27,000 | 5,100 | 3 | 17 | Semi-Urban Suburb |
| `LOC_11_KOLAGAL_ROAD` | Kolagal Road | 31,000 | 6,400 | 3 | 19 | Peri-Urban / Migrant Worker Hub |
| `LOC_12_APMC_YARD` | APMC Market Yard | 16,000 | 3,200 | 2 | 48 | Wholesale Grain & Vegetable Market Hub |

---

## 3. Synthetic Datasets & Leakage-Free Preprocessing

Two synthetic datasets cover 4.5+ complete calendar years (**2021-06-01 to 2025-12-31**, **20,100 rows each** across 12 simulated Ballari localities):
- `datasets/synthetic_demand.csv` (20,100 rows, 15 columns)
- `datasets/synthetic_supply.csv` (20,100 rows, 14 columns)

### Feature Schemas

#### Demand Dataset Features:
- `area_id`: Categorical locality identifier (e.g. `LOC_01_GANDHINAGAR`)
- `date`: Calendar date (`YYYY-MM-DD`)
- `population`: Locality census population
- `population_density`: Population density (per km²)
- `active_ngo_count`: Number of active partner NGOs
- `estimated_beneficiaries`: Vulnerable individuals requiring food assistance
- `average_meals_per_day`: Daily meal factor per beneficiary (1.8 - 2.5)
- `distribution_frequency`: NGO feeding drives per week (1 - 7)
- `day_of_week`: 0 (Monday) to 6 (Sunday)
- `month`: 1 to 12
- `weekend_indicator`: 1 if Saturday/Sunday, else 0
- `festival_indicator`: 1 on major Karnataka/Indian festivals, else 0
- `previous_demand`: Prior day's food demand in kg ($t-1$)
- `historical_demand_average`: Past 30-day rolling average demand ($t-30$ to $t-1$)
- **Target:** `demand_kg`

#### Supply Dataset Features:
- `area_id`: Categorical locality identifier
- `date`: Calendar date (`YYYY-MM-DD`)
- `active_donor_count`: Active restaurant, choultry, and market donors
- `average_donation_quantity`: Average kg donated per donor event
- `donation_frequency`: Average donation events per week (1 - 7)
- `day_of_week`: 0 to 6
- `month`: 1 to 12
- `weekend_indicator`: 1 on weekends (banquet/wedding surplus surge)
- `festival_indicator`: 1 on festivals (temple/community feast surplus surge)
- `seasonal_indicator`: 1 (Winter), 2 (Summer), 3 (Monsoon), 4 (Post-Monsoon)
- `previous_listed_supply`: Prior day's listed supply in kg ($t-1$)
- `historical_supply_average`: Past 30-day rolling average listed supply ($t-30$ to $t-1$)
- **Targets:**
  - `listed_supply_kg` (Gross listed volume)
  - `collected_supply_kg` (Net collected volume, $\le \text{listed}$)

### Data Leakage Prevention & Feature Engineering
- **Strict Chronological Splitting:**
  - **Train Period:** 2021-06-01 to 2024-12-31 (43 months, 15,720 rows, ~78%)
  - **Validation Period:** 2025-01-01 to 2025-06-30 (6 months, 2,172 rows, ~11%)
  - **Holdout Test Period:** 2025-07-01 to 2025-12-31 (6 months, 2,208 rows, ~11%)
- **Zero Future Leakage:** All lag and rolling averages use strictly past observations via a 35-day warm-up window before the start date.
- **Engineered Signals:** Cyclical calendar encodings ($\sin/\cos$ of day of week and month), ratio interactions (`demand_to_hist_ratio`, `beneficiaries_per_ngo`, `meals_load`, `potential_supply_volume`), and locality one-hot encodings.

---

## 4. Benchmark & Model Selection

Candidate algorithms evaluated on the 6-month holdout test set (July – December 2025):
1. Random Forest Regressor (`n_estimators=100`, `max_depth=12`)
2. Gradient Boosting Regressor (`n_estimators=100`, `learning_rate=0.05`, `max_depth=5`)
3. HistGradientBoosting Regressor (`max_iter=100`, `learning_rate=0.05`, `max_depth=6`)

### Holdout Test Set Performance (Enhanced ~20,000 Records Benchmark)

| Target | Model | MAE (kg) | RMSE (kg) | R² Score | WAPE (%) | Selection Status |
|---|---|---|---|---|---|---|
| **Demand (`demand_kg`)** | **HistGradientBoosting** | **13.86** | **19.59** | **0.9915** | **3.30%** | **SELECTED BEST** |
| | Gradient Boosting | 14.09 | 20.09 | 0.9910 | 3.35% | Runner-up |
| | Random Forest | 14.64 | 20.89 | 0.9903 | 3.48% | Baseline |
| **Listed Supply (`listed_supply_kg`)** | **HistGradientBoosting** | **50.27** | **86.12** | **0.9946** | **4.20%** | **SELECTED BEST** |
| | Gradient Boosting | 51.57 | 91.07 | 0.9939 | 4.31% | Runner-up |
| | Random Forest | 51.71 | 91.87 | 0.9938 | 4.32% | Baseline |
| **Collected Supply (`collected_supply_kg`)** | **HistGradientBoosting** | **49.63** | **85.65** | **0.9940** | **4.64%** | **SELECTED BEST** |
| | Gradient Boosting | 50.45 | 89.91 | 0.9933 | 4.72% | Runner-up |
| | Random Forest | 50.72 | 89.83 | 0.9933 | 4.74% | Baseline |

> [!NOTE]
> Detailed metrics across Train, Validation, and Test splits are saved in `reports/model_comparison.csv` and `reports/evaluation_report.txt`.

---

## 5. Project Structure

```
Jivahar_Intelligence/
│
├── datasets/
│   ├── synthetic_demand.csv               # 2-year synthetic demand dataset (8,772 rows)
│   └── synthetic_supply.csv               # 2-year synthetic supply dataset (8,772 rows)
│
├── notebooks/
│   └── model_experiments.ipynb           # Comprehensive exploratory & evaluation notebook
│
├── models/
│   ├── demand_model.pkl                   # Exported best Demand model & preprocessor package
│   ├── supply_listed_model.pkl            # Exported best Listed Supply model & preprocessor
│   └── supply_collected_model.pkl         # Exported best Collected Supply model & preprocessor
│
├── src/
│   ├── __init__.py                        # Top-level exports
│   ├── data_generator.py                  # Domain-realistic synthetic data generator
│   ├── preprocessing.py                   # Imputation, feature engineering, and temporal split
│   ├── train_demand.py                    # Demand model benchmarking & training script
│   ├── train_supply.py                    # Supply model benchmarking & training script
│   ├── train_all.py                       # Master orchestrator for training & reporting
│   ├── evaluation.py                      # Regression metrics (MAE, RMSE, R², WAPE) & plotting
│   └── predict.py                         # Standalone Python inference API
│
├── reports/
│   ├── figures/
│   │   ├── demand_actual_vs_pred.png              # Parity & sequence tracking for demand
│   │   ├── demand_feature_importance.png          # Top predictive features for demand
│   │   ├── supply_listed_actual_vs_pred.png       # Parity plot for listed supply
│   │   ├── supply_listed_feature_importance.png   # Top predictive features for listed supply
│   │   ├── supply_collected_actual_vs_pred.png    # Parity plot for collected supply
│   │   ├── supply_collected_feature_importance.png# Top predictive features for collected supply
│   │   └── model_metrics_comparison.png           # Multi-metric benchmark bar charts
│   ├── model_comparison.csv               # Complete numerical metrics table
│   └── evaluation_report.txt              # Formatted evaluation audit report
│
├── feature_names.json                     # Machine-readable input and engineered schemas
├── model_metadata.json                    # Full metadata, training timestamps, and test metrics
├── requirements.txt                       # Minimal standalone dependencies
└── README.md                              # Complete engineering documentation
```

---

## 6. Inference Guide (Standalone Usage)

The inference API works in pure Python without web server dependencies.

### Step 1: Install Dependencies
```bash
pip install -r Jivahar_Intelligence/requirements.txt
```

### Step 2: Calculate Accuracy & Model Auditing
To calculate comprehensive accuracy metrics (WAPE accuracy, tolerance bands within $\pm 5\%$, $\pm 10\%$, and locality breakdown):
```bash
python Jivahar_Intelligence/calculate_accuracy.py --split test
```

### Step 3: Run Predictions

```python
from Jivahar_Intelligence.src.predict import (
    predict_demand,
    predict_supply,
    forecast_food_balance
)

# 1. Predict Locality Food Demand
demand_features = {
    "population": 46000,
    "population_density": 8200,
    "active_ngo_count": 5,
    "estimated_beneficiaries": 680,
    "average_meals_per_day": 2.1,
    "distribution_frequency": 6,
    "previous_demand": 590.5,
    "historical_demand_average": 585.0
}
demand_kg = predict_demand("LOC_01_GANDHINAGAR", "2026-03-15", demand_features)
print(f"Predicted Food Demand: {demand_kg} kg")

# 2. Predict Locality Food Supply
supply_features = {
    "active_donor_count": 28,
    "average_donation_quantity": 42.0,
    "donation_frequency": 6,
    "previous_listed_supply": 1180.0,
    "historical_supply_average": 1150.0
}
supply = predict_supply("LOC_01_GANDHINAGAR", "2026-03-15", supply_features)
print(f"Listed Food Supply:    {supply['listed_supply_kg']} kg")
print(f"Collected Food Supply: {supply['collected_supply_kg']} kg")

# 3. Complete Locality Balance Forecast
forecast = forecast_food_balance(
    area_id="LOC_01_GANDHINAGAR",
    date="2026-03-15",
    demand_features=demand_features,
    supply_features=supply_features
)
print("Locality Forecast Summary:")
print(f"  Status:         {forecast['status']}")
print(f"  Net Balance:    {forecast['net_balance_kg']} kg")
print(f"  Recommendation: {forecast['recommendation']}")
```

### Sample Output:
```json
{
  "locality_id": "LOC_01_GANDHINAGAR",
  "date": "2026-03-15",
  "predicted_demand_kg": 669.37,
  "predicted_listed_supply_kg": 1701.58,
  "predicted_collected_supply_kg": 1585.06,
  "net_balance_kg": 915.69,
  "status": "SURPLUS",
  "recommendation": "Surplus of 915.69 kg available. Priority: dispatch surplus food to neighboring deficit clusters or food banks."
}
```

---

## 7. Future Flask Backend Integration Blueprint

When ready to integrate `Jivahar Intelligence` into your Flask backend, import the standalone functions directly in your routes:

```python
# In your future Flask app (e.g., app/routes/ml_routes.py):
from flask import Blueprint, request, jsonify
from Jivahar_Intelligence.src.predict import forecast_food_balance

ml_bp = Blueprint("ml_api", __name__, url_prefix="/api/intelligence")

@ml_bp.route("/forecast", methods=["POST"])
def get_locality_forecast():
    data = request.get_json()
    area_id = data.get("area_id")
    date = data.get("date")
    demand_features = data.get("demand_features", {})
    supply_features = data.get("supply_features", {})
    
    result = forecast_food_balance(area_id, date, demand_features, supply_features)
    return jsonify(result), 200
```

---

## 8. Real-World Readiness & Synthetic Data Disclaimer

> [!WARNING]
> **Synthetic Data Notice:**  
> All models were trained and benchmarked against synthetic datasets modeled after Ballari urban food redistribution dynamics. While realistic seasonal patterns, festival spikes, and volunteer logistics efficiencies were incorporated, **these metrics do not represent proven operational accuracy on real-world measurements**.
>
> **Recommended Transition Strategy:**
> 1. Deploy the models in shadow/observational mode alongside Jivahar's live operations.
> 2. Log ground truth donor listings, volunteer collections, and beneficiary deliveries over 60–90 days.
> 3. Fine-tune and calibrate the model weights on observed historical data before enabling autonomous dispatch decisions.
