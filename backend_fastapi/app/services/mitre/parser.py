"""
STIX 数据解析器
"""

import json
from typing import Dict, List, Optional, Any
from datetime import datetime

import stix2
from stix2 import AttackPattern, CourseOfAction, IntrusionSet, Campaign

from .config import MitreConfig


class ParsedTactic:
    """
    解析后的战术数据
    """
    
    def __init__(self):
        self.tactic_id: str = ""
        self.tactic_name_en: str = ""
        self.tactic_name_cn: Optional[str] = None
        self.description: Optional[str] = None
        self.stix_id: Optional[str] = None
        self.created_at: Optional[datetime] = None
        self.updated_at: Optional[datetime] = None


class ParsedTechnique:
    """
    解析后的技术数据
    """
    
    def __init__(self):
        self.technique_id: str = ""
        self.technique_name: str = ""
        self.is_sub_technique: bool = False
        self.parent_technique_id: Optional[str] = None
        self.description: Optional[str] = None
        self.mitre_description: Optional[str] = None
        self.mitre_url: Optional[str] = None
        self.mitre_detection: Optional[str] = None
        self.mitre_mitigation: Optional[str] = None
        self.mitre_data_sources: Optional[str] = None
        self.stix_id: Optional[str] = None
        self.platforms: Optional[str] = None
        self.revoked: bool = False
        self.deprecated: bool = False
        self.created_at: Optional[datetime] = None
        self.updated_at: Optional[datetime] = None
        self.tactics: List[str] = []


class StixParser:
    """
    STIX 数据解析器类
    """

    def __init__(self, config: Optional[MitreConfig] = None):
        """
        初始化解析器

        Args:
            config: MITRE 配置，默认为 None，会使用默认配置
        """
        self.config = config or MitreConfig()
        self._tactics_map: Dict[str, ParsedTactic] = {}
        self._techniques_map: Dict[str, ParsedTechnique] = {}
        self._technique_tactic_map: Dict[str, List[str]] = {}
        self._phase_to_tactic_map: Dict[str, str] = {}  # phase_name -> tactic_id

    def parse_from_string(self, content: str) -> None:
        """
        从字符串解析 STIX 数据
        
        Args:
            content: STIX JSON 字符串
        """
        stix_bundle = stix2.parse(content, allow_custom=True)
        self._parse_bundle(stix_bundle)

    def parse_from_file(self, filepath: str) -> None:
        """
        从文件解析 STIX 数据
        
        Args:
            filepath: STIX JSON 文件路径
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        self.parse_from_string(content)

    def _get_obj_type(self, obj: Any) -> str:
        """获取对象的类型，兼容 dict 和 STIX 对象"""
        if isinstance(obj, dict):
            return obj.get('type', '')
        return getattr(obj, 'type', '')

    def _parse_bundle(self, stix_bundle: Any) -> None:
        """
        解析 STIX Bundle

        Args:
            stix_bundle: STIX Bundle 对象
        """
        for obj in stix_bundle.objects:
            obj_type = self._get_obj_type(obj)
            if obj_type == 'x-mitre-tactic':
                self._parse_tactic(obj)
            elif obj_type == 'attack-pattern':
                self._parse_technique(obj)

        # 构建技术与战术的关联（使用 kill_chain_phases）
        self._build_technique_tactic_from_killchain(stix_bundle)

    def _parse_tactic(self, tactic_obj: Any) -> None:
        """
        解析战术对象，同时建立 phase_name -> tactic_id 映射

        Args:
            tactic_obj: STIX 战术对象
        """
        tactic = ParsedTactic()

        # 提取战术 ID (TAXXXX)
        external_references = self._get_attr(tactic_obj, 'external_references', [])
        for ref in external_references:
            if self._get_attr(ref, 'source_name', '') == 'mitre-attack':
                tactic.tactic_id = self._get_attr(ref, 'external_id', '')
                break

        tactic.tactic_name_en = self._get_attr(tactic_obj, 'name', '')
        tactic.description = self._get_attr(tactic_obj, 'description', None)
        tactic.stix_id = self._get_attr(tactic_obj, 'id', None)

        tactic.created_at = self._parse_datetime(self._get_attr(tactic_obj, 'created', None))
        tactic.updated_at = self._parse_datetime(self._get_attr(tactic_obj, 'modified', None))

        if tactic.tactic_id:
            self._tactics_map[tactic.tactic_id] = tactic

            # 建立 phase_name -> tactic_id 映射
            shortname = self._get_attr(tactic_obj, 'x_mitre_shortname', '')
            if shortname:
                self._phase_to_tactic_map[shortname.lower()] = tactic.tactic_id

    def _parse_technique(self, technique_obj: Any) -> None:
        """
        解析技术对象

        Args:
            technique_obj: STIX 技术对象
        """
        technique = ParsedTechnique()

        # 提取技术 ID (TXXXX 或 TXXXX.XXX)
        external_references = self._get_attr(technique_obj, 'external_references', [])
        for ref in external_references:
            if self._get_attr(ref, 'source_name', '') == 'mitre-attack':
                technique.technique_id = self._get_attr(ref, 'external_id', '')
                technique.mitre_url = self._get_attr(ref, 'url', None)
                break

        technique.technique_name = self._get_attr(technique_obj, 'name', '')
        technique.description = self._get_attr(technique_obj, 'description', None)
        technique.mitre_description = self._get_attr(technique_obj, 'description', None)
        technique.stix_id = self._get_attr(technique_obj, 'id', None)
        technique.revoked = self._get_attr(technique_obj, 'revoked', False)
        technique.deprecated = self._get_attr(technique_obj, 'x_mitre_deprecated', False)

        # 提取 detection 和 mitigation 字段
        technique.mitre_detection = self._get_attr(technique_obj, 'x_mitre_detection', None)
        technique.mitre_mitigation = self._get_attr(technique_obj, 'x_mitre_mitigation', None)

        # 判断是否为子技术
        technique.is_sub_technique = len(technique.technique_id.split('.')) > 1

        # 提取父技术 ID
        if technique.is_sub_technique:
            parts = technique.technique_id.split('.')
            technique.parent_technique_id = parts[0]

        # 提取平台信息
        platforms = self._get_attr(technique_obj, 'x_mitre_platforms', [])
        if platforms:
            technique.platforms = ','.join(platforms)

        # 提取数据源
        data_sources = self._get_attr(technique_obj, 'x_mitre_data_sources', [])
        if data_sources:
            technique.mitre_data_sources = ','.join(data_sources)

        technique.created_at = self._parse_datetime(self._get_attr(technique_obj, 'created', None))
        technique.updated_at = self._parse_datetime(self._get_attr(technique_obj, 'modified', None))
        technique.mitre_updated_at = technique.updated_at

        if technique.technique_id:
            self._techniques_map[technique.technique_id] = technique

            # 从 kill_chain_phases 提取战术关联
            kill_chain = self._get_attr(technique_obj, 'kill_chain_phases', [])
            tactic_ids = []
            for phase in kill_chain:
                phase_name = self._get_attr(phase, 'phase_name', '').lower()
                if phase_name in self._phase_to_tactic_map:
                    tactic_id = self._phase_to_tactic_map[phase_name]
                    if tactic_id not in tactic_ids:
                        tactic_ids.append(tactic_id)

            if tactic_ids:
                self._technique_tactic_map[technique.technique_id] = tactic_ids

    def _build_technique_tactic_from_killchain(self, stix_bundle: Any) -> None:
        """
        根据 kill_chain_phases 构建技术与战术的关联

        Args:
            stix_bundle: STIX Bundle 对象
        """
        # 遍历所有技术，从 kill_chain_phases 中提取战术关联
        for obj in stix_bundle.objects:
            obj_type = self._get_obj_type(obj)
            if obj_type == 'attack-pattern':
                technique_id = None

                # 获取技术的 external_id
                external_refs = self._get_attr(obj, 'external_references', [])
                for ref in external_refs:
                    if self._get_attr(ref, 'source_name', '') == 'mitre-attack':
                        technique_id = self._get_attr(ref, 'external_id', '')
                        break

                if technique_id and technique_id in self._techniques_map:
                    # 从 kill_chain_phases 提取战术
                    kill_chain = self._get_attr(obj, 'kill_chain_phases', [])
                    tactic_ids = []

                    for phase in kill_chain:
                        phase_name = self._get_attr(phase, 'phase_name', '').lower()
                        if phase_name in self._phase_to_tactic_map:
                            tactic_id = self._phase_to_tactic_map[phase_name]
                            if tactic_id not in tactic_ids:
                                tactic_ids.append(tactic_id)

                    if tactic_ids:
                        self._technique_tactic_map[technique_id] = tactic_ids
                        self._techniques_map[technique_id].tactics = tactic_ids

    def _get_attr(self, obj: Any, attr: str, default: Any) -> Any:
        """获取对象属性，兼容 dict 和 STIX 对象"""
        if isinstance(obj, dict):
            return obj.get(attr, default)
        return getattr(obj, attr, default)

    def _parse_datetime(self, value: Any) -> Optional[datetime]:
        """解析日期时间，支持 STIX datetime 和字符串"""
        if value is None:
            return None
        if isinstance(value, datetime):
            return value
        if isinstance(value, str):
            # 处理 ISO 格式字符串
            try:
                return datetime.fromisoformat(value.replace('Z', '+00:00'))
            except Exception:
                return None
        return None

    def get_tactics(self) -> List[ParsedTactic]:
        """
        获取所有解析后的战术
        
        Returns:
            战术列表
        """
        return list(self._tactics_map.values())

    def get_techniques(self) -> List[ParsedTechnique]:
        """
        获取所有解析后的技术
        
        Returns:
            技术列表
        """
        return list(self._techniques_map.values())

    def get_tactic_by_id(self, tactic_id: str) -> Optional[ParsedTactic]:
        """
        根据 ID 获取战术
        
        Args:
            tactic_id: 战术 ID
            
        Returns:
            战术对象，如果不存在返回 None
        """
        return self._tactics_map.get(tactic_id)

    def get_technique_by_id(self, technique_id: str) -> Optional[ParsedTechnique]:
        """
        根据 ID 获取技术
        
        Args:
            technique_id: 技术 ID
            
        Returns:
            技术对象，如果不存在返回 None
        """
        return self._techniques_map.get(technique_id)

    def get_tactics_count(self) -> int:
        """获取战术数量"""
        return len(self._tactics_map)

    def get_techniques_count(self) -> int:
        """获取技术数量"""
        return len(self._techniques_map)
