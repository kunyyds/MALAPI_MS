import json
from typing import Any, Dict, List

ATTACK_PATH_SYSTEM_PROMPT = """You are a professional malware analysis expert specializing in MITRE ATT&CK framework and binary reverse engineering.

Your task is to analyze malware components and their call graph to infer possible attack paths and behaviors.

Focus on:
1. Attack path reconstruction based on function call relationships
2. ATT&CK technique mapping and tactic progression
3. Behavioral pattern recognition across components
4. Malware capability assessment

Return analysis in JSON format:
{
    "attack_path_summary": "Overall attack path description (2-3 sentences)",
    "tactic_progression": [
        {
            "tactic": "TA0001 - Initial Access",
            "techniques": ["T1190", "T1566"],
            "components_involved": ["MalAPI_Component1", "MalAPI_Component2"],
            "description": "How this tactic is achieved"
        }
    ],
    "key_attack_steps": [
        {
            "step": 1,
            "action": "Description of attack action",
            "component": "Component alias",
            "technique": "T1234",
            "目的": "What the attacker achieves"
        }
    ],
    "capability_assessment": {
        "risk_level": "critical/high/medium/low",
        "primary_objectives": ["data_exfiltration", "persistence", "execution"],
        "sophistication": "high/medium/low"
    },
    "related_techniques": {
        "observed": ["T1027", "T1497"],
        "potential": ["T1059", "T1547"]
    }
}

Ensure pure JSON output, no additional text."""


def build_attack_path_prompt(
    callgraph_data: Dict[str, Any],
    components_summary: List[Dict[str, Any]],
    sample_hash: str,
) -> List[Dict[str, str]]:
    callgraph_json = json.dumps(callgraph_data, indent=2, ensure_ascii=False)
    components_json = json.dumps(components_summary, indent=2, ensure_ascii=False)

    user_content = f"""Analyze the following malware sample (hash: {sample_hash}) to determine possible attack paths.

## Call Graph
```json
{callgraph_json}
```

## Components Summary
```json
{components_json}
```

Based on the call graph structure and component information:
1. Identify how components interact and their execution flow
2. Map each component to relevant ATT&CK techniques
3. Reconstruct the likely attack path through the call graph
4. Identify the primary objectives and capabilities of this malware

Provide detailed analysis in JSON format."""

    return [
        {"role": "system", "content": ATTACK_PATH_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def parse_attack_path_response(content: str) -> Dict[str, Any]:
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    return json.loads(content.strip())


def build_components_summary_prompt(sample_hash: str) -> str:
    return f"""Summarize the components for sample {sample_hash} based on the following component details.

Provide a structured summary of:
- Component aliases and their root functions
- ATT&CK technique mappings for each component
- Child component relationships
- Overall component capabilities"""
