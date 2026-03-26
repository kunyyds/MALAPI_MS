"""
工具函数模块

提供各种辅助工具函数
"""

import json
from pathlib import Path
from typing import Dict, Optional


def extract_component_info_from_directory(directory_path: str) -> Dict:
    """
    从样本目录中提取组件信息

    Args:
        directory_path: 样本目录路径

    Returns:
        组件信息字典，包含 hash_id, manifest_data, cpp_code, cpp_filepath
    """
    path = Path(directory_path)

    # 1. 提取 hash_id（路径的倒数第二项）
    parts = list(path.parts)
    if len(parts) < 2:
        raise ValueError(f"目录路径格式错误，无法提取 hash_id: {directory_path}")

    hash_id = parts[-2]

    # 2. 读取 manifest.json
    manifest_path = path / "manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"manifest.json 文件不存在: {manifest_path}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)
    # TODO 更改C++ 源代码的读取逻辑
    # 3. 查找 C++ 源代码文件
    # 根据 manifest_data 中的 source_hlil 或 generated_cpp 查找
    cpp_filename = manifest_data["alias"] + ".cpp"  # 默认使用 alias 作为文件名
    cpp_filepath = path / cpp_filename
    """
    # 优先使用 source_hlil 中的文件名
    if "source_hlil" in manifest_data:
        source_hlil_path = Path(manifest_data["source_hlil"])
        if source_hlil_path.exists():
            cpp_filename = source_hlil_path.name
            cpp_filepath = str(source_hlil_path)

    # 其次使用 generated_cpp
    elif "generated_cpp" in manifest_data:
        generated_cpp_path = Path(manifest_data["generated_cpp"])
        if generated_cpp_path.exists():
            cpp_filename = generated_cpp_path.name
            cpp_filepath = str(generated_cpp_path)
    """
    # 4. 读取 C++ 源代码
    cpp_code = None
    if cpp_filepath and Path(cpp_filepath).exists():
        with open(cpp_filepath, "r", encoding="utf-8") as f:
            cpp_code = f.read()
    # TODO 处理mainfest_data
    # 5. 构建返回数据
    return_mainfest_data = {}
    """
    manifest_json_data: 组件信息字典，包含以下字段：
            - hash_id: 样本的 hash 值
            - alias: 组件别名（用于定位）
            - summary: 组件摘要
            - root_function: 根函数
            - mapped_techniques: 映射的技术ID列表
            - cpp_filepath: C++ 文件路径（可选）
            - status: 组件状态（可选）
            - tries: 尝试次数（可选）
            - manifest_json: manifest JSON 的文本内容
    """
    mapped_techniques = []  # type: list[str]
    for technique in manifest_data.get("attck", []):
        if isinstance(technique, dict):
            mapped_techniques.append(technique.get("technique_id", ""))
        elif isinstance(technique, str):
            mapped_techniques.append(technique[: technique.find(":")])  # 提取技术ID部分
        else:
            # 提出警告warnning
            raise ValueError(f"attck 字段中的技术格式错误: {technique}")

    # 额外检查mainfest数据是否有效
    if not mapped_techniques:
        raise ValueError(
            f"manifest.json 中的 attck 字段没有有效的技术信息: {manifest_data.get('attck')}"
        )

    return_mainfest_data.update(
        {
            "hash_id": hash_id,
            "alias": manifest_data.get("alias"),
            "summary": manifest_data.get("summary"),
            "root_function": manifest_data.get("root_function"),
            "mapped_techniques": mapped_techniques,
            "cpp_filepath": str(cpp_filepath) if cpp_filepath else None,
            "status": manifest_data.get("status"),
            "tries": manifest_data.get("tries"),
            "manifest_json": manifest_data,
        }
    )
    return {
        "hash_id": hash_id,
        "directory_path": str(path),
        "cpp_code": cpp_code,
        "manifest_data": return_mainfest_data,
        # "cpp_filepath": cpp_filepath,
    }
