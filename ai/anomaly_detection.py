"""SENTINEL TWIN - Anomaly Detection Engine."""

import os

import pandas as pd
import psycopg
from dotenv import load_dotenv
from sklearn.ensemble import IsolationForest
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

load_dotenv()

DATABASE_URL = os.getenv(
    "PG_DSN",
    "postgresql://sentinel:change_me_locally@127.0.0.1:5434/sentinel_twin",
)


def load_sensor_data():
    query = """
        WITH ranked_readings AS (
            SELECT
                component_id,
                sensor_type,
                measured_value,
                recorded_at,
                ROW_NUMBER() OVER (
                    PARTITION BY component_id, sensor_type
                    ORDER BY recorded_at DESC
                ) AS row_num
            FROM sensor_readings
        )
        SELECT
            component_id,
            sensor_type,
            measured_value,
            recorded_at
        FROM ranked_readings
        WHERE row_num <= 240
        ORDER BY component_id, sensor_type, recorded_at
    """

    with psycopg.connect(DATABASE_URL) as conn:
        return pd.read_sql_query(query, conn)


def detect_anomalies(data):
    results = []

    for (component_id, sensor_type), group in data.groupby(
        ["component_id", "sensor_type"]
    ):
        group = group.copy()
        values = group[["measured_value"]]

        if len(values) < 20:
            continue

        model = Pipeline([
            ("scaler", StandardScaler()),
            ("isolation_forest", IsolationForest(
                n_estimators=200,
                contamination=0.05,
                random_state=42,
            )),
        ])

        model.fit(values)

        group["prediction"] = model.predict(values)
        group["anomaly_score"] = model.decision_function(values)
        group["is_anomaly"] = group["prediction"] == -1

        results.append(group)

        print(
            f"{component_id} | {sensor_type} | "
            f"Anomalies: {int(group['is_anomaly'].sum())}"
        )

    if not results:
        raise ValueError("No suitable sensor groups found.")

    return pd.concat(results, ignore_index=True)


def save_results(results):
    query = """
        INSERT INTO anomaly_results (
            component_id,
            sensor_type,
            measured_value,
            anomaly_score,
            is_anomaly,
            detected_at,
            model_name
        )
        VALUES (%s, %s, %s, %s, %s, %s, 'IsolationForest')
        ON CONFLICT (component_id, sensor_type, detected_at)
        DO UPDATE SET
            measured_value = EXCLUDED.measured_value,
            anomaly_score = EXCLUDED.anomaly_score,
            is_anomaly = EXCLUDED.is_anomaly,
            model_name = EXCLUDED.model_name
    """

    records = [
        (
            row.component_id,
            row.sensor_type,
            float(row.measured_value),
            float(row.anomaly_score),
            bool(row.is_anomaly),
            row.recorded_at,
        )
        for row in results.itertuples(index=False)
    ]

    with psycopg.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.executemany(query, records)

    print(f"Saved anomaly results: {len(records)}")


def main():
    print("SENTINEL TWIN - Anomaly Detection")
    print("---------------------------------")

    data = load_sensor_data()
    print(f"Loaded observations: {len(data)}")

    results = detect_anomalies(data)
    save_results(results)

    print("---------------------------------")
    print(f"Total anomalies: {int(results['is_anomaly'].sum())}")
    print("Anomaly detection completed successfully.")


if __name__ == "__main__":
    main()
