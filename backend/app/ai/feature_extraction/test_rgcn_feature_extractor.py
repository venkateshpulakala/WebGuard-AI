import json

from app.ai.feature_extraction.rgcn_feature_extractor import extract_rgcn_graph


report_path = r"app\scanner\reports\scan_report_20261210_063629_648258.json"

with open(report_path, "r", encoding="utf-8") as file:

    report = json.load(file)


graph = extract_rgcn_graph(report)


print("\n========== RGCN GRAPH ==========")

print("Total Nodes:", graph.number_of_nodes())

print("Total Edges:", graph.number_of_edges())


print("\nNode Information:")

for node, data in graph.nodes(data=True):

    print(node, data)


print("\nRelationship Information:")

for source, destination, data in graph.edges(data=True):

    print(source, "->", destination, data["relation"])