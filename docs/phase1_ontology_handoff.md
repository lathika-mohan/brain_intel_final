# Phase 1 — Industrial Ontology Engineering Hand-off

## Scope completed

This hand-off adds a local W3C OWL/RDF Turtle ontology and a Python validation engine for the factory semantic blueprint. It intentionally does **not** call Neo4j, run Cypher, parse unstructured maintenance manuals, add API middleware, or modify UI configuration.

## Namespace contract

- Base ontology namespace: `http://iob.industrial.ai/ontology/` (`iob:`)
- Individual instances namespace: `http://iob.industrial.ai/instances/` (`iobi:`)

## Files added

- `src/ontology/base_ontology.ttl` — OWL/RDF schema for spatial, asset, component, telemetry, maintenance, and failure-log entities.
- `src/ontology/ontology_validator.py` — local RDF graph compiler, historical audit seeder, and semantic validation engine.
- `tests/test_contracts.py` — regression tests that compile the ontology and verify historical audit integrity bounds.
- `pyproject.toml` / `poetry.lock` — Python toolchain contract for `rdflib==7.0.0` and `pytest`.

## Historical audit records seeded

- `iobi:g101` (`iob:GasTurbine`) with Q3-2025 maintenance event `iobi:maint_q3`.
- `iobi:c204` (`iob:CentrifugalCompressor`) with Oct-2025 failure event `iobi:oct_25`.
- `iobi:c204` with Jan-2026 surge recurrence event `iobi:jan_26` and mitigation record `iobi:jan_26_mitigation`.

## Teammate guidance

### Member 1 — Backend

The Turtle structure dictates relational mappings for physical assets. PostgreSQL columns must shadow the ontology property names where applicable, especially:

- `assetUID`
- `componentUID`
- `eventUID`
- `eventTimestamp`
- `shaftOffsetAdjustment`
- `downtimeHours`
- `eventLogDetails`

### Member 2 — IoT / Edge

Telemetry payloads must be explicitly organized around ontology entities. A sensor payload from the edge gateway must include a parent asset binding equivalent to `iob:GasTurbine` or `iob:CentrifugalCompressor`, and channel identity should map to `iob:TelemetryChannel` with `telemetryTag` and `engineeringUnit`.

### Member 4 — Frontend

Dashboard model filters can safely use the core ontology labels below for conditional panel rendering and GraphRAG filtering:

- `GasTurbine`
- `CentrifugalCompressor`
- `MaintenanceRecord`
- `FailureLog`
- `TelemetryChannel`
- `TelemetryObservation`

## Local verification

```bash
poetry install
poetry run python -m src.ontology.ontology_validator
poetry run pytest tests/
```
