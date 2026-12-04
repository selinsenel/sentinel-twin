# SENTINEL TWIN — Software Requirements Specification (Draft 0.1)

## 1. Purpose
Build a software-only digital-twin prototype that demonstrates asset traceability, synthetic telemetry ingestion, AI-assisted anomaly analysis, and maintenance decision support for a fictional electronic test unit.

## 2. Scope
The first release models one fictional asset (ESTU-001) and four fictional components. It uses synthetic telemetry and public equipment-health datasets for model experimentation. It does not connect to real defense equipment or issue control commands.

## 3. Users
- Reliability analyst: reviews asset health and trends.
- Test engineer: records and compares test outcomes.
- Maintenance planner: reviews maintenance history and AI-generated prioritization suggestions.
- Administrator: manages asset and component metadata.

## 4. Functional requirements
- FR-01: register and retrieve assets.
- FR-02: register components belonging to an asset.
- FR-03: ingest timestamped sensor readings with units and quality flags.
- FR-04: record test runs and outcomes.
- FR-05: record maintenance history.
- FR-06: calculate descriptive health indicators.
- FR-07: flag anomalous observations for human review.
- FR-08: provide model explanations and evaluation metrics.
- FR-09: update the virtual asset state from validated observations.
- FR-10: run offline what-if scenarios on the synthetic model.

## 5. Non-functional requirements
- NFR-01: reproducible synthetic data generation using a fixed random seed.
- NFR-02: all measurements include timestamps, units, and source labels.
- NFR-03: separate raw observations from derived AI outputs.
- NFR-04: API endpoints expose health and version information.
- NFR-05: containerized local database setup.
- NFR-06: no autonomous control or actuation; human review is required for decisions.

## 6. Data provenance
NASA C-MAPSS, NASA IMS Bearings, and Paderborn bearing data may be used as general equipment-health research benchmarks. They are not defense-platform datasets. Synthetic ESTU data is fictional and must be labeled as such in the application and reports.

## 7. Acceptance criteria for Phase 01
- PostgreSQL starts through Docker Compose.
- SQL schema creates all five initial tables.
- Synthetic generator inserts one asset, four components, and telemetry records.
- FastAPI starts and `/health` returns an OK response.
- API documentation is available at `/docs`.
