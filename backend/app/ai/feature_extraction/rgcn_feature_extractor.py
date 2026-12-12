import networkx as nx
from urllib.parse import urljoin


def extract_rgcn_graph(report):

    graph = nx.MultiDiGraph()

    # Get website URL
    target_url = report.get(
        "scan_information", {}
    ).get("target_url", "")

    pages = report.get("discovered_pages", [])
    endpoints = report.get("endpoints", [])

    html = report.get("html_information", {})

    forms = html.get("forms", [])
    scripts = html.get("scripts", [])

    vulnerabilities = report.get("vulnerabilities", [])

    # 1. Website node
    graph.add_node(
        target_url,
        node_type="website"
    )

    # 2. Page nodes
    for page in pages:

        graph.add_node(
            page,
            node_type="page"
        )

        graph.add_edge(
            target_url,
            page,
            relation="has_page"
        )

    # 3. Endpoint nodes
    for endpoint in endpoints:

        graph.add_node(
            endpoint,
            node_type="endpoint"
        )

        graph.add_edge(
            target_url,
            endpoint,
            relation="has_endpoint"
        )

    # 4. Form nodes
    for index, form in enumerate(forms):

        form_id = f"form_{index}"

        graph.add_node(
            form_id,
            node_type="form",
            method=form.get("method", "GET")
        )

        graph.add_edge(
            target_url,
            form_id,
            relation="contains_form"
        )

        action = form.get("action")

        if action:

            action_url = urljoin(target_url, action)

            if action_url in endpoints:

                graph.add_edge(
                    form_id,
                    action_url,
                    relation="submits_to"
                )

    # 5. JavaScript nodes
    for index, script in enumerate(scripts):

        script_id = f"script_{index}"

        graph.add_node(
            script_id,
            node_type="script",
            source=script
        )

        graph.add_edge(
            target_url,
            script_id,
            relation="loads_script"
        )

    # 6. Vulnerability nodes
    for index, vulnerability in enumerate(vulnerabilities):

        vulnerability_id = f"vulnerability_{index}"

        graph.add_node(
            vulnerability_id,
            node_type="vulnerability",

            category=(
                vulnerability.get("category")
                or vulnerability.get("type")
                or "unknown"
            ),

            title=(
                vulnerability.get("title")
                or vulnerability.get("name")
                or vulnerability.get("type")
                or "Unknown Finding"
            ),

            severity=vulnerability.get("severity", "unknown"),

            description=vulnerability.get("description", ""),

            evidence=vulnerability.get("evidence", ""),

            recommendation=vulnerability.get("recommendation", ""),

            validation_status=vulnerability.get(
                "validation_status", "unknown"
            ),

            validation_message=vulnerability.get(
                "validation_message", ""
            ),

            false_positive_status=vulnerability.get(
                "false_positive_status", "unknown"
            ),

            false_positive_reason=vulnerability.get(
                "false_positive_reason", ""
            )
        )

        graph.add_edge(
            target_url,
            vulnerability_id,
            relation="has_vulnerability"
        )

    return graph