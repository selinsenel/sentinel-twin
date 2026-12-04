
import os
import psycopg
import pandas as pd
import numpy as np
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "PG_DSN",
    "postgresql://sentinel:change_me_locally@127.0.0.1:5434/sentinel_twin"
)

SENSOR_RISK_DIRECTION = {
    "temperature": 1,
    "vibration": 1,
    "current": 1,
    "utilization": 1,
    "voltage": -1,
    "signal_quality": -1,
}


def load_sensor_data():
    query = """
        SELECT component_id, sensor_type, measured_value,
               anomaly_score, is_anomaly, detected_at
        FROM anomaly_results
        ORDER BY component_id, sensor_type, detected_at;
    """

    with psycopg.connect(DATABASE_URL) as conn:
        df = pd.read_sql_query(query, conn)

    return df


def calculate_trend_risk(group):
    group = group.sort_values("detected_at")

    direction = SENSOR_RISK_DIRECTION.get(
        group["sensor_type"].iloc[0], 1
    )

    values = group["measured_value"].astype(float).to_numpy()

    if len(values) < 3:
        return 0.0

    x = np.arange(len(values))
    slope = np.polyfit(x, values, 1)[0]
    scale = np.std(values)

    if scale == 0:
        return 0.0

    normalized_slope = direction * slope / scale

    return float(np.clip(normalized_slope * 100, 0, 100))


def calculate_severity_risk(group):
    scores = group["anomaly_score"].astype(float)
    anomaly_scores = scores[group["is_anomaly"] == True]

    if anomaly_scores.empty:
        return 0.0

    threshold = scores.quantile(0.05)
    worst_score = anomaly_scores.min()

    if threshold >= 0 or worst_score >= threshold:
        return 0.0

    severity = (threshold - worst_score) / abs(threshold)

    return float(np.clip(severity * 100, 0, 100))


def calculate_component_health(df):
    results = []

    for component_id, component_data in df.groupby("component_id"):
        sensor_results = []

        for sensor_type, sensor_data in component_data.groupby("sensor_type"):
            anomaly_frequency = (
                sensor_data["is_anomaly"].astype(bool).mean() * 100
            )

            severity_risk = calculate_severity_risk(sensor_data)
            trend_risk = calculate_trend_risk(sensor_data)

            sensor_risk = (
                0.20 * anomaly_frequency
                + 0.40 * severity_risk
                + 0.40 * trend_risk
            )

            sensor_results.append({
                "sensor_type": sensor_type,
                "anomaly_frequency": anomaly_frequency,
                "severity_risk": severity_risk,
                "trend_risk": trend_risk,
                "sensor_risk": sensor_risk
            })

        sensor_df = pd.DataFrame(sensor_results)
        component_risk = sensor_df["sensor_risk"].mean()
        health_score = round(100 - component_risk, 2)

        if health_score >= 90:
            status = "Healthy"
        elif health_score >= 75:
            status = "Warning"
        else:
            status = "Critical"

        results.append({
            "component_id": component_id,
            "health_score": health_score,
            "health_status": status,
            "average_anomaly_frequency": round(
                sensor_df["anomaly_frequency"].mean(), 2
            ),
            "average_severity_risk": round(
                sensor_df["severity_risk"].mean(), 2
            ),
            "average_trend_risk": round(
                sensor_df["trend_risk"].mean(), 2
            )
        })

    return pd.DataFrame(results)


if __name__ == "__main__":
    print("Loading SENTINEL TWIN sensor data...")

    try:
        data = load_sensor_data()

        if data.empty:
            print("No sensor data found.")
        else:
            health_results = calculate_component_health(data)

            print("\nCOMPONENT HEALTH SCORES")
            print(health_results.to_string(index=False))

    except Exception as error:
        print(f"Health score calculation failed: {error}")
