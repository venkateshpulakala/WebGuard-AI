import numpy as np


NODE_TYPES = [
    "website",
    "page",
    "endpoint",
    "form",
    "script",
    "vulnerability"
]

SEVERITIES = [
    "info",
    "low",
    "medium",
    "high",
    "critical"
]

VALIDATION_STATUSES = [
    "verified",
    "needs verification",
    "needs review",
    "incomplete",
    "unknown"
]

RELATIONS = [
    "has_page",
    "has_endpoint",
    "contains_form",
    "loads_script",
    "submits_to",
    "has_vulnerability",
    "related_to"
]

# Create forward and reverse relation IDs.
RELATION_TO_ID = {}

for relation in RELATIONS:
    RELATION_TO_ID[relation] = len(RELATION_TO_ID)
    RELATION_TO_ID[relation + "_rev"] = len(RELATION_TO_ID)


def get_node_type(node, attributes):

    value = (
        attributes.get("node_type")
        or attributes.get("entity_type")
        or attributes.get("kind")
    )

    if value is None:
        value = attributes.get("type")

    if value in NODE_TYPES:
        return value

    # Fallback: infer from node ID.
    node_name = str(node).lower()

    for node_type in NODE_TYPES:
        if node_name.startswith(node_type):
            return node_type

    return "website" if node_name == "website" else "unknown"


def encode_node(attributes, node_type):

    features = []

    # Node type encoding.
    for item in NODE_TYPES:
        features.append(int(node_type == item))

    # Severity encoding.
    severity = str(
        attributes.get("severity", "unknown")
    ).lower()

    for item in SEVERITIES:
        features.append(int(severity == item))

    # Information availability.
    for field in [
        "url",
        "description",
        "evidence",
        "recommendation",
        "validation_message"
    ]:
        features.append(
            int(bool(attributes.get(field)))
        )

    # Validation status encoding.
    status = str(
        attributes.get("validation_status", "unknown")
    ).lower()

    for item in VALIDATION_STATUSES:
        features.append(int(status == item))

    return features


def preprocess_graph(graph):

    nodes = list(graph.nodes(data=True))

    node_to_id = {
        node: index
        for index, (node, _) in enumerate(nodes)
    }

    node_features = []

    for node, attributes in nodes:

        node_type = get_node_type(node, attributes)

        features = encode_node(attributes, node_type)

        node_features.append(features)

    edge_index = []
    edge_types = []

    for source, target, key, attributes in graph.edges(
        keys=True, data=True
    ):

        relation = (
            attributes.get("relation")
            or attributes.get("edge_type")
            or str(key)
        )

        if relation not in RELATIONS:
            relation = "related_to"

        source_id = node_to_id[source]
        target_id = node_to_id[target]

        relation_id = RELATION_TO_ID[relation]
        reverse_relation_id = RELATION_TO_ID[
            relation + "_rev"
        ]

        # Forward edge.
        edge_index.append([source_id, target_id])
        edge_types.append(relation_id)

        # Reverse edge.
        edge_index.append([target_id, source_id])
        edge_types.append(reverse_relation_id)

    # Convert into NumPy arrays.
    x = np.array(node_features, dtype=np.float32)

    edge_index = np.array(
        edge_index, dtype=np.int64
    ).T

    edge_type = np.array(
        edge_types, dtype=np.int64
    )

    return {
        "x": x,
        "edge_index": edge_index,
        "edge_type": edge_type,
        "node_to_id": node_to_id,
        "relation_to_id": RELATION_TO_ID
    }