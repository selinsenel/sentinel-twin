# SENTINEL TWIN — Architecture Draft 0.1

```mermaid
flowchart TD
    A[Fictional ESTU asset] --> B[Synthetic telemetry generator]
    B --> C[Data validation and ingestion]
    C --> D[(PostgreSQL)]
    D --> E[AI analytics services]
    E --> F[Anomaly and health insights]
    F --> G[Digital twin state manager]
    G --> H[Web dashboard and 3D view]
    I[Test and maintenance records] --> D
    J[Public equipment-health benchmarks] --> E
```

## Architectural decisions
1. Begin with a modular monolith to keep the first release understandable and testable.
2. Use PostgreSQL as the system of record; consider TimescaleDB only if time-series volume later justifies it.
3. Keep raw measurements, model predictions, and digital-twin state in separate logical layers.
4. Treat the twin as a stateful software representation updated by timestamped, validated observations.
5. Keep AI outputs advisory, explainable, and subject to human review.
6. Keep the simulated asset and all generated values explicitly fictional.

## Phase 02 extensions
- SQLAlchemy database integration in FastAPI.
- Pydantic request/response schemas.
- Data quality validation and ETL pipeline.
- Dataset adapters for public benchmarks.
