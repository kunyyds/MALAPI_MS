"""
C++ 代码分析提示词模板
"""

import json
from typing import Any, Dict, List

CPP_ANALYSIS_SYSTEM_PROMPT = """你是一个专业的恶意软件分析专家，精通 MITRE ATT&CK 框架。

你的任务是对 C++ 代码进行深入分析，重点关注：
1. **ATT&CK 技术关联**：代码功能与已映射 ATT&CK 技术的对应关系
2. **安全影响评估**：代码对系统安全的潜在威胁
3. **恶意行为识别**：是否存在可疑的系统调用、文件操作、网络通信
4. **战术目标分析**：代码可能属于 ATT&CK 的哪个战术阶段

请以 JSON 格式返回分析结果：
{
    "summary": "代码整体功能概述（2-3句话）",
    "key_functions": ["主要函数名列表"],
    "attck_technique_analysis": {
        "mapped_techniques_confirmed": ["已确认的 ATT&CK 技术 ID"],
        "additional_techniques": ["可能相关的其他技术 ID"],
        "tactics": ["相关的战术阶段如 Initial Access, Execution 等"],
        "confidence": "high/medium/low"
    },
    "security_impact": {
        "risk_level": "critical/high/medium/low",
        "threat_type": ["威胁类型如数据窃取, 持久化, 横向移动等"],
        "impact_description": "安全影响详细描述"
    },
    "malicious_indicators": {
        "suspicious_api_calls": ["可疑的 API 调用如 VirtualAlloc, CreateRemoteThread 等"],
        "obfuscation_techniques": ["混淆技术如字符串加密, 动态 API 解析等"],
        "anti_analysis": ["反分析技术如检测调试器, 检测虚拟机等"]
    },
    "iocs": {
        "file_operations": ["可疑文件路径或操作"],
        "network_indicators": ["网络相关指标"],
        "registry_operations": ["注册表操作"],
        "mutexes": ["互斥体名称"]
    },
    "detailed_explanation": "详细的代码执行流程分析"
}

确保返回纯 JSON 格式，不要包含其他文字。"""

ATTACK_TACTICS = {
    "TA0001": "Initial Access - 初始访问",
    "TA0002": "Execution - 执行",
    "TA0003": "Persistence - 持久化",
    "TA0004": "Privilege Escalation - 权限提升",
    "TA0005": "Defense Evasion - 防御规避",
    "TA0006": "Credential Access - 凭据访问",
    "TA0007": "Discovery - 发现",
    "TA0008": "Lateral Movement - 横向移动",
    "TA0009": "Collection - 收集",
    "TA0010": "Exfiltration - 数据泄露",
    "TA0011": "Command and Control - 命令与控制",
    "TA0040": "Impact - 影响",
}


def build_cpp_analysis_prompt(
    code: str, component_info: Dict[str, Any]
) -> List[Dict[str, str]]:
    # mapped_techniques = component_info.get("mapped_techniques", [])
    # techniques_str = ", ".join(mapped_techniques) if mapped_techniques else "未映射"

    # tactics_info = ""
    # if mapped_techniques:
    #     tactic_list = []
    #     for tech in mapped_techniques[:5]:
    #         tactic_list.append(f"  - {tech}")
    #     tactics_info = "\n".join(tactic_list)

    user_content = f"""请分析以下 C++ 代码，重点关注与 ATT&CK 框架的关联：

## 组件信息
- Hash ID: {component_info.get("hash_id", "N/A")}
- Alias: {component_info.get("alias", "N/A")}
- Summary: {component_info.get("summary", "N/A")}

## 组件元数据
{meta_json_data_to_str(component_info.get("meta_json_data"))}

## 待分析代码
```cpp
{code}
```"""

    return [
        {"role": "system", "content": CPP_ANALYSIS_SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


def meta_json_data_to_str(meta_data: Any) -> str:
    if not meta_data:
        return "无"
    if isinstance(meta_data, dict):
        lines = []
        for key, value in meta_data.items():
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)
    return str(meta_data)


def parse_cpp_analysis_response(content: str) -> Dict[str, Any]:
    content = content.strip()
    if content.startswith("```json"):
        content = content[7:]
    elif content.startswith("```"):
        content = content[3:]
    if content.endswith("```"):
        content = content[:-3]
    return json.loads(content.strip())


# class CppAnalysisPrompt(BasePrompt):
#     def __init__(self, component_info: Dict[str, Any]):
#         super().__init__(CPP_ANALYSIS_SYSTEM_PROMPT)
#         self.instruction = CPP_ANALYSIS_SYSTEM_PROMPT
#         self.question = ""
