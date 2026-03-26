from typing import Dict, Optional
import json

from app.services.binary.callgraph_angr import CallGraphBuilder


def build_callgraph(binary_path: str, root_function: str = "main") -> Dict:
    builder = CallGraphBuilder(binary_path, debug=False)
    callgraph = builder.build(root_function, max_depth=8)
    return callgraph.to_dict()


def save_callgraph_to_json(callgraph_data: Dict, output_path: str) -> None:
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(callgraph_data, f, indent=2, ensure_ascii=False)


def load_callgraph_from_json(file_path: str) -> Dict:
    with open(file_path, "r", encoding="utf-8") as f:
        return json.load(f)
