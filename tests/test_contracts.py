from rdflib import Literal, Namespace, RDF, URIRef, XSD

from src.ontology.ontology_validator import run_ontology_compilation


def test_ontology_historical_integrity_bounds():
    # Compile the active schema state.
    graph = run_ontology_compilation()

    IOB = Namespace("http://iob.industrial.ai/ontology/")
    IOBI = Namespace("http://iob.industrial.ai/instances/")

    # Check that Turbine G-101 data loaded into the semantic layout correctly.
    g101_uri = URIRef(IOBI + "g101")
    assert (g101_uri, IOB.assetUID, Literal("G-101", datatype=XSD.string)) in graph, (
        "Ontology failed to retain literal asset identity mappings for physical components."
    )

    # Verify that the downtime hours attribute on the oct_25 instance is exactly 4.0.
    oct_25_uri = URIRef(IOBI + "oct_25")
    downtime = graph.value(oct_25_uri, IOB.downtimeHours)
    assert float(downtime) == 4.0, "Ontology state verification error: failure log downtime mismatch."


def test_ontology_spatial_asset_event_contracts():
    graph = run_ontology_compilation()

    IOB = Namespace("http://iob.industrial.ai/ontology/")
    IOBI = Namespace("http://iob.industrial.ai/instances/")

    c204_uri = URIRef(IOBI + "c204")
    line_cc_02_uri = URIRef(IOBI + "line_cc_02")
    jan_26_uri = URIRef(IOBI + "jan_26")
    jan_26_mitigation_uri = URIRef(IOBI + "jan_26_mitigation")

    assert (c204_uri, RDF.type, IOB.CentrifugalCompressor) in graph
    assert (line_cc_02_uri, IOB.containsAsset, c204_uri) in graph
    assert (c204_uri, IOB.hasLoggedEvent, jan_26_uri) in graph
    assert (jan_26_uri, IOB.mitigatedBy, jan_26_mitigation_uri) in graph


def test_ontology_telemetry_channel_asset_binding():
    graph = run_ontology_compilation()

    IOB = Namespace("http://iob.industrial.ai/ontology/")
    IOBI = Namespace("http://iob.industrial.ai/instances/")

    c204_uri = URIRef(IOBI + "c204")
    surge_channel_uri = URIRef(IOBI + "telemetry_c204_surge_index")

    assert (surge_channel_uri, RDF.type, IOB.TelemetryChannel) in graph
    assert (c204_uri, IOB.hasTelemetryChannel, surge_channel_uri) in graph
    assert (surge_channel_uri, IOB.observesAsset, c204_uri) in graph
