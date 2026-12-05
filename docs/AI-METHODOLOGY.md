# SENTINEL TWIN – AI & Predictive Maintenance Methodology

## 1. Overview

SENTINEL TWIN integrates machine learning-based anomaly detection and a rule-based component health scoring mechanism to explore equipment reliability monitoring and predictive maintenance concepts.

The prototype uses synthetically generated sensor data from a fictional electronic systems test unit.

## 2. Anomaly Detection – Isolation Forest

The anomaly detection module uses the Isolation Forest algorithm from Scikit-learn.

### Data Preparation

- Sensor readings are retrieved from PostgreSQL.
- The latest 240 readings are selected for each component and sensor type.
- Data is grouped by component and sensor type.
- Groups containing fewer than 20 observations are excluded.

### Preprocessing

`StandardScaler` is applied to standardize sensor measurements before model training.

### Model Configuration

| Parameter | Value |
|---|---|
| Algorithm | Isolation Forest |
| Number of Estimators | 200 |
| Contamination | 0.05 |
| Random State | 42 |
| Minimum Observations | 20 |
| Observation Window | Latest 240 readings |

### Detection Process

1. A separate model is trained for each component and sensor type group.
2. The model identifies observations that deviate from the learned data distribution.
3. Predictions are generated for each observation.
4. An output of `-1` represents an anomaly, while `1` represents a normal observation.
5. Anomaly scores and detection results are stored in PostgreSQL.

### Output

Detected results are stored in the `anomaly_results` table, including:

- Component ID
- Sensor type
- Measured value
- Anomaly score
- Anomaly classification
- Detection timestamp
- Model name

## 3. Component Health Scoring

The health scoring module calculates a component-level health indicator using three risk dimensions.

### 3.1 Anomaly Frequency Risk

Measures the percentage of observations classified as anomalies within each component and sensor type group.

### 3.2 Severity Risk

Evaluates anomaly score values relative to the 5th percentile of the group's anomaly scores.

More negative anomaly scores indicate greater isolation-based deviation within the model's output.

### 3.3 Trend Risk

Uses linear regression to calculate the slope of sensor measurements over time.

The slope is normalized by the standard deviation of measurements and adjusted according to sensor-specific risk direction.

Configured sensor risk directions:

| Sensor Type | Risk Direction |
|---|---|
| Temperature | Increasing values |
| Vibration | Increasing values |
| Current | Increasing values |
| Utilization | Increasing values |
| Voltage | Decreasing values |
| Signal Quality | Decreasing values |

Groups with fewer than three observations or zero standard deviation receive a trend risk of zero.

### 3.4 Weighted Risk Calculation

The weighted sensor risk is calculated as:

`Sensor Risk = (0.20 × Anomaly Frequency) + (0.40 × Severity Risk) + (0.40 × Trend Risk)`

Component risk is calculated as the arithmetic mean of its sensor risks.

`Health Score = 100 − Component Risk`

### 3.5 Health Classification

| Health Score | Status |
|---|---|
| 90–100 | Healthy |
| 75–89.99 | Warning |
| Below 75 | Critical |

## 4. Technology Stack

- Python
- Pandas
- NumPy
- Scikit-learn
- Isolation Forest
- PostgreSQL
- FastAPI

## 5. Important Limitations

- The prototype uses synthetic sensor data.
- Isolation Forest detects statistical deviations; it does not predict an exact equipment failure date.
- Health scores are prototype indicators, not calibrated failure probabilities.
- Risk directions and weighting coefficients are configurable design assumptions.
- The model has not been validated against real industrial or defense equipment datasets.

## 6. Future Improvements

- Model evaluation using labeled datasets
- Comparative analysis of anomaly detection algorithms
- Time-series forecasting
- Component-specific model calibration
- Integration of real sensor telemetry
- Validation of health score weights against operational data
