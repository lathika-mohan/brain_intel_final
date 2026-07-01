"""Phase 1 ontology compilation and semantic validation engine.

This module deliberately stays local-only: it parses the Turtle blueprint,
seeds historical audit records into an in-memory RDF graph, and validates
schema/domain/range/datatype constraints without calling Neo4j, Cypher, APIs,
or any unstructured document pipeline.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Iterable

from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef, XSD
from rdflib.term import Node


ONTOLOGY_PATH = Path(__file__).with_name("base_ontology.ttl")
IOB = Namespace("http://iob.industrial.ai/ontology/")
IOBI = Namespace("http://iob.industrial.ai/instances/")


def _is_class_or_subclass(graph: Graph, actual_class: Node, expected_class: URIRef) -> bool:
    """Return True when actual_class is expected_class or an RDFS subclass of it."""
    if actual_class == expected_class:
        return True
    return expected_class in set(graph.transitive_objects(actual_class, RDFS.subClassOf))


def _is_instance_of(graph: Graph, individual: Node, expected_class: URIRef) -> bool:
    """Check rdf:type plus RDFS subclass declarations for an individual."""
    return any(
        _is_class_or_subclass(graph, actual_type, expected_class)
        for actual_type in graph.objects(individual, RDF.type)
    )


def _format_violation(message: str, triple: tuple[Node, Node, Node] | None = None) -> str:
    if triple is None:
        return f"[CRITICAL ERROR] {message}"
    s, p, o = triple
    return f"[CRITICAL ERROR] {message} :: ({s}, {p}, {o})"


def _validate_object_property_bounds(graph: Graph) -> list[str]:
    """Validate object-property domain and range contracts declared in TTL."""
    violations: list[str] = []

    for prop in graph.subjects(RDF.type, OWL_OBJECT_PROPERTY):
        domains = list(graph.objects(prop, RDFS.domain))
        ranges = list(graph.objects(prop, RDFS.range))

        for s, p, o in graph.triples((None, prop, None)):
            for domain in domains:
                if isinstance(domain, URIRef) and not _is_instance_of(graph, s, domain):
                    violations.append(
                        _format_violation(
                            f"Object property domain violation: subject must be an instance of {domain}",
                            (s, p, o),
                        )
                    )
            for range_class in ranges:
                if isinstance(range_class, URIRef) and not _is_instance_of(graph, o, range_class):
                    violations.append(
                        _format_violation(
                            f"Object property range violation: object must be an instance of {range_class}",
                            (s, p, o),
                        )
                    )

    return violations


def _literal_has_datatype(literal: Node, expected_datatype: URIRef) -> bool:
    return isinstance(literal, Literal) and literal.datatype == expected_datatype


def _validate_datatype_property_bounds(graph: Graph) -> list[str]:
    """Validate datatype-property domain and literal datatype contracts declared in TTL."""
    violations: list[str] = []

    for prop in graph.subjects(RDF.type, OWL_DATATYPE_PROPERTY):
        domains = list(graph.objects(prop, RDFS.domain))
        ranges = list(graph.objects(prop, RDFS.range))

        for s, p, o in graph.triples((None, prop, None)):
            for domain in domains:
                if isinstance(domain, URIRef) and not _is_instance_of(graph, s, domain):
                    violations.append(
                        _format_violation(
                            f"Datatype property domain violation: subject must be an instance of {domain}",
                            (s, p, o),
                        )
                    )
            for datatype in ranges:
                if isinstance(datatype, URIRef) and not _literal_has_datatype(o, datatype):
                    violations.append(
                        _format_violation(
                            f"Datatype property range violation: literal must use datatype {datatype}",
                            (s, p, o),
                        )
                    )

    return violations


def _seed_spatial_layer(graph: Graph) -> None:
    """Seed plant/process footprint instances used by the asset layer."""
    plant_alpha = URIRef(IOBI + "plant_alpha")
    compression_area = URIRef(IOBI + "compression_area")
    turbine_area = URIRef(IOBI + "turbine_area")
    line_cc_02 = URIRef(IOBI + "line_cc_02")
    line_gt_01 = URIRef(IOBI + "line_gt_01")

    graph.add((plant_alpha, RDF.type, IOB.PlantSite))
    graph.add((plant_alpha, IOB.siteUID, Literal("PLANT-ALPHA", datatype=XSD.string)))

    graph.add((compression_area, RDF.type, IOB.ProcessArea))
    graph.add((compression_area, IOB.areaUID, Literal("AREA-COMP", datatype=XSD.string)))
    graph.add((plant_alpha, IOB.hasProcessArea, compression_area))

    graph.add((turbine_area, RDF.type, IOB.ProcessArea))
    graph.add((turbine_area, IOB.areaUID, Literal("AREA-TURB", datatype=XSD.string)))
    graph.add((plant_alpha, IOB.hasProcessArea, turbine_area))

    graph.add((line_cc_02, RDF.type, IOB.ProcessLine))
    graph.add((line_cc_02, IOB.lineUID, Literal("LINE-CC-02", datatype=XSD.string)))
    graph.add((compression_area, IOB.hasProcessLine, line_cc_02))

    graph.add((line_gt_01, RDF.type, IOB.ProcessLine))
    graph.add((line_gt_01, IOB.lineUID, Literal("LINE-GT-01", datatype=XSD.string)))
    graph.add((turbine_area, IOB.hasProcessLine, line_gt_01))


def _seed_historical_audit_records(graph: Graph) -> None:
    """Insert Phase 0 historical audit records into the semantic graph."""
    # ---------------------------------------------------------------------
    # Audit Record 1: Q3-2025 Alignment Record (maint-q3) bound to Turbine G-101
    # ---------------------------------------------------------------------
    g101 = URIRef(IOBI + "g101")
    line_gt_01 = URIRef(IOBI + "line_gt_01")
    bearing_b1 = URIRef(IOBI + "bearing_b1")
    maint_q3 = URIRef(IOBI + "maint_q3")

    graph.add((g101, RDF.type, IOB.GasTurbine))
    graph.add((g101, IOB.assetUID, Literal("G-101", datatype=XSD.string)))
    graph.add((line_gt_01, IOB.containsAsset, g101))
    graph.add((g101, IOB.deployedOnLine, line_gt_01))

    graph.add((bearing_b1, RDF.type, IOB.AssetComponent))
    graph.add((bearing_b1, IOB.componentUID, Literal("B-B1", datatype=XSD.string)))
    graph.add((bearing_b1, IOB.componentName, Literal("Drive-end bearing assembly", datatype=XSD.string)))
    graph.add((g101, IOB.hasComponent, bearing_b1))

    graph.add((maint_q3, RDF.type, IOB.MaintenanceRecord))
    graph.add((maint_q3, IOB.eventUID, Literal("maint-q3", datatype=XSD.string)))
    graph.add((maint_q3, IOB.eventTimestamp, Literal("2025-09-15T08:30:00Z", datatype=XSD.dateTime)))
    graph.add((maint_q3, IOB.shaftOffsetAdjustment, Literal(0.12, datatype=XSD.float)))
    graph.add(
        (
            maint_q3,
            IOB.eventLogDetails,
            Literal(
                "Shaft offset adjusted by +0.12mm. Replaced with Mobil SHC 320.",
                datatype=XSD.string,
            ),
        )
    )
    graph.add((g101, IOB.hasLoggedEvent, maint_q3))

    # ---------------------------------------------------------------------
    # Audit Record 2: Oct-2025 Failure Log (oct-25) bound to Compressor C-204
    # ---------------------------------------------------------------------
    c204 = URIRef(IOBI + "c204")
    line_cc_02 = URIRef(IOBI + "line_cc_02")
    asv_204 = URIRef(IOBI + "asv_204")
    oct_25 = URIRef(IOBI + "oct_25")

    graph.add((c204, RDF.type, IOB.CentrifugalCompressor))
    graph.add((c204, IOB.assetUID, Literal("C-204", datatype=XSD.string)))
    graph.add((line_cc_02, IOB.containsAsset, c204))
    graph.add((c204, IOB.deployedOnLine, line_cc_02))

    graph.add((asv_204, RDF.type, IOB.AssetComponent))
    graph.add((asv_204, IOB.componentUID, Literal("ASV-204", datatype=XSD.string)))
    graph.add((asv_204, IOB.componentName, Literal("Anti-surge valve assembly", datatype=XSD.string)))
    graph.add((c204, IOB.hasComponent, asv_204))

    graph.add((oct_25, RDF.type, IOB.FailureLog))
    graph.add((oct_25, IOB.eventUID, Literal("oct-25", datatype=XSD.string)))
    graph.add((oct_25, IOB.eventTimestamp, Literal("2025-10-25T02:45:00Z", datatype=XSD.dateTime)))
    graph.add((oct_25, IOB.downtimeHours, Literal(4.0, datatype=XSD.float)))
    graph.add(
        (
            oct_25,
            IOB.eventLogDetails,
            Literal(
                "Severe aerodynamic surge caused by downstream blockages.",
                datatype=XSD.string,
            ),
        )
    )
    graph.add((c204, IOB.hasLoggedEvent, oct_25))

    # ---------------------------------------------------------------------
    # Audit Record 3: Jan-2026 Surge Recurrence (jan-26) bound to C-204
    # ---------------------------------------------------------------------
    jan_26 = URIRef(IOBI + "jan_26")
    jan_26_mitigation = URIRef(IOBI + "jan_26_mitigation")

    graph.add((jan_26, RDF.type, IOB.FailureLog))
    graph.add((jan_26, IOB.eventUID, Literal("jan-26", datatype=XSD.string)))
    graph.add((jan_26, IOB.eventTimestamp, Literal("2026-01-26T11:20:00Z", datatype=XSD.dateTime)))
    graph.add((jan_26, IOB.downtimeHours, Literal(5.5, datatype=XSD.float)))
    graph.add(
        (
            jan_26,
            IOB.eventLogDetails,
            Literal(
                "Repeat compressor surge signature; anti-surge valve response lag observed during transient loading.",
                datatype=XSD.string,
            ),
        )
    )
    graph.add((c204, IOB.hasLoggedEvent, jan_26))

    graph.add((jan_26_mitigation, RDF.type, IOB.MaintenanceRecord))
    graph.add((jan_26_mitigation, IOB.eventUID, Literal("jan-26-mitigation", datatype=XSD.string)))
    graph.add((jan_26_mitigation, IOB.eventTimestamp, Literal("2026-01-27T09:10:00Z", datatype=XSD.dateTime)))
    graph.add(
        (
            jan_26_mitigation,
            IOB.eventLogDetails,
            Literal(
                "Anti-surge valve calibration verified; downstream blockage inspection and recycle loop response tuning completed.",
                datatype=XSD.string,
            ),
        )
    )
    graph.add((c204, IOB.hasLoggedEvent, jan_26_mitigation))
    graph.add((jan_26, IOB.mitigatedBy, jan_26_mitigation))


def _seed_telemetry_contract_examples(graph: Graph) -> None:
    """Seed representative telemetry channels so IoT payload bindings are testable."""
    g101 = URIRef(IOBI + "g101")
    c204 = URIRef(IOBI + "c204")

    vib_g101 = URIRef(IOBI + "telemetry_g101_vibration")
    surge_c204 = URIRef(IOBI + "telemetry_c204_surge_index")
    surge_obs_c204 = URIRef(IOBI + "obs_c204_surge_index_2026_01_26")

    graph.add((vib_g101, RDF.type, IOB.TelemetryChannel))
    graph.add((vib_g101, IOB.telemetryTag, Literal("G101.BRG_B1.VIB_MM_S", datatype=XSD.string)))
    graph.add((vib_g101, IOB.engineeringUnit, Literal("mm/s", datatype=XSD.string)))
    graph.add((g101, IOB.hasTelemetryChannel, vib_g101))
    graph.add((vib_g101, IOB.observesAsset, g101))

    graph.add((surge_c204, RDF.type, IOB.TelemetryChannel))
    graph.add((surge_c204, IOB.telemetryTag, Literal("C204.SURGE.INDEX", datatype=XSD.string)))
    graph.add((surge_c204, IOB.engineeringUnit, Literal("ratio", datatype=XSD.string)))
    graph.add((c204, IOB.hasTelemetryChannel, surge_c204))
    graph.add((surge_c204, IOB.observesAsset, c204))

    graph.add((surge_obs_c204, RDF.type, IOB.TelemetryObservation))
    graph.add((surge_obs_c204, IOB.observedValue, Literal(0.91, datatype=XSD.float)))
    graph.add((surge_obs_c204, IOB.observedAt, Literal("2026-01-26T11:18:30Z", datatype=XSD.dateTime)))
    graph.add((surge_c204, IOB.generatedObservation, surge_obs_c204))


def _validate_required_event_binding(graph: Graph) -> list[str]:
    """Explicit project rule: every hasLoggedEvent target is an OperationalEvent."""
    violations: list[str] = []

    for s, p, o in graph.triples((None, IOB.hasLoggedEvent, None)):
        if not _is_instance_of(graph, o, IOB.OperationalEvent):
            violations.append(
                _format_violation(
                    "Semantic domain violation: target bound to an asset via hasLoggedEvent is not cast as OperationalEvent or a subclass",
                    (s, p, o),
                )
            )

    return violations


def _run_constraints(graph: Graph) -> Iterable[str]:
    yield from _validate_required_event_binding(graph)
    yield from _validate_object_property_bounds(graph)
    yield from _validate_datatype_property_bounds(graph)


def run_ontology_compilation() -> Graph:
    """Load, seed, and validate the Phase 1 ontology graph."""
    graph = Graph()

    # Parse the local static structural ontology definition.
    graph.parse(str(ONTOLOGY_PATH), format="turtle")

    graph.bind("iob", IOB)
    graph.bind("iobi", IOBI)

    print("[INFO] Seeding ontology instance with spatial footprint and historical project audit records...")
    _seed_spatial_layer(graph)
    _seed_historical_audit_records(graph)
    _seed_telemetry_contract_examples(graph)

    print("[INFO] Executing constraint validation rules...")
    violations = list(_run_constraints(graph))

    for violation in violations:
        print(violation)

    if violations:
        print(f"[FAIL] Phase 1 Ontology Verification finished with {len(violations)} compliance errors.")
        sys.exit(1)

    print(
        "[SUCCESS] Phase 1 Ontology Compilation successful. "
        f"Zero semantic domain schema errors detected across {len(graph)} RDF triples."
    )
    return graph


# URI constants are kept after function definitions to avoid making rdflib's OWL
# namespace import implicit and harder to grep in contract tests.
OWL_OBJECT_PROPERTY = URIRef("http://www.w3.org/2002/07/owl#ObjectProperty")
OWL_DATATYPE_PROPERTY = URIRef("http://www.w3.org/2002/07/owl#DatatypeProperty")


if __name__ == "__main__":
    run_ontology_compilation()
