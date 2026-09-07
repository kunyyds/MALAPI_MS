"""
数据库更新器
"""

import logging
from typing import Dict, List, Optional
from datetime import datetime

from sqlmodel import Session, select

from app.models.attack_models import (
    AttackTactic,
    AttackTechnique,
    AttackTechniqueTacticLink
)
from app.models.model_mitre import AttackTacticBase, AttackTechniqueBase

from .parser import ParsedTactic, ParsedTechnique

logger = logging.getLogger(__name__)


class UpdateStats:
    """
    更新统计信息
    """
    
    def __init__(self):
        self.tactics_added = 0
        self.tactics_updated = 0
        self.tactics_deleted = 0
        self.techniques_added = 0
        self.techniques_updated = 0
        self.techniques_deleted = 0
        self.links_added = 0
        self.links_deleted = 0


class AttackDataUpdater:
    """
    ATT&CK 数据更新器类
    """

    def __init__(self, db: Session):
        """
        初始化更新器
        
        Args:
            db: 数据库会话
        """
        self.db = db
        self.stats = UpdateStats()

    def update_tactics(self, parsed_tactics: List[ParsedTactic]) -> None:
        """
        更新战术数据

        Args:
            parsed_tactics: 解析后的战术列表
        """
        logger.info(f"开始更新战术数据，共 {len(parsed_tactics)} 条")

        # 获取现有战术
        existing_tactics = self._get_existing_tactics()
        logger.info(f"现有战术数量: {len(existing_tactics)}")

        # 更新或插入新战术
        for parsed in parsed_tactics:
            if parsed.tactic_id in existing_tactics:
                self._update_tactic(existing_tactics[parsed.tactic_id], parsed)
            else:
                self._insert_tactic(parsed)

        # 删除已不存在的战术
        parsed_ids = {p.tactic_id for p in parsed_tactics}
        for existing_id, existing in existing_tactics.items():
            if existing_id not in parsed_ids:
                self._delete_tactic(existing)

        logger.info(f"战术更新完成: 新增 {self.stats.tactics_added}, 更新 {self.stats.tactics_updated}, 删除 {self.stats.tactics_deleted}")

    def update_techniques(self, parsed_techniques: List[ParsedTechnique]) -> None:
        """
        更新技术数据

        Args:
            parsed_techniques: 解析后的技术列表
        """
        logger.info(f"开始更新技术数据，共 {len(parsed_techniques)} 条")

        # 获取现有技术
        existing_techniques = self._get_existing_techniques()
        logger.info(f"现有技术数量: {len(existing_techniques)}")

        # 更新或插入新技术
        for parsed in parsed_techniques:
            if parsed.technique_id in existing_techniques:
                self._update_technique(existing_techniques[parsed.technique_id], parsed)
            else:
                self._insert_technique(parsed)

        # 删除已不存在的技术
        parsed_ids = {p.technique_id for p in parsed_techniques}
        for existing_id, existing in existing_techniques.items():
            if existing_id not in parsed_ids:
                self._delete_technique(existing)

        logger.info(f"技术更新完成: 新增 {self.stats.techniques_added}, 更新 {self.stats.techniques_updated}, 删除 {self.stats.techniques_deleted}")

    def update_technique_tactic_links(self, parsed_techniques: List[ParsedTechnique]) -> None:
        """
        更新技术-战术关联

        Args:
            parsed_techniques: 解析后的技术列表（包含战术关联）
        """
        logger.info("开始更新技术-战术关联")

        # 获取现有关联
        existing_links = self._get_existing_links()
        logger.info(f"现有关联数量: {len(existing_links)}")

        # 构建期望的关联集合 (technique_id, tactic_id)
        expected_links = set()
        for parsed in parsed_techniques:
            for tactic_id in parsed.tactics:
                expected_links.add((parsed.technique_id, tactic_id))

        logger.info(f"期望关联数量: {len(expected_links)}")

        # 添加新关联
        for tech_id, tactic_id in expected_links:
            if (tech_id, tactic_id) not in existing_links:
                self._insert_link(tech_id, tactic_id)

        # 删除已不存在的关联
        for (tech_id, tactic_id), link in existing_links.items():
            if (tech_id, tactic_id) not in expected_links:
                self._delete_link(link)

        logger.info(f"关联更新完成: 新增 {self.stats.links_added}, 删除 {self.stats.links_deleted}")

    def _get_existing_tactics(self) -> Dict[str, AttackTactic]:
        """获取现有战术字典"""
        tactics = self.db.exec(select(AttackTactic)).all()
        return {t.tactic_id: t for t in tactics}

    def _get_existing_techniques(self) -> Dict[str, AttackTechnique]:
        """获取现有技术字典"""
        techniques = self.db.exec(select(AttackTechnique)).all()
        return {t.technique_id: t for t in techniques}

    def _get_existing_links(self) -> Dict[tuple, AttackTechniqueTacticLink]:
        """获取现有技术-战术关联字典"""
        links = self.db.exec(select(AttackTechniqueTacticLink)).all()
        return {(l.technique_id, l.tactic_id): l for l in links}

    def _insert_tactic(self, parsed: ParsedTactic) -> None:
        """插入新战术"""
        tactic = AttackTactic(
            tactic_id=parsed.tactic_id,
            tactic_name_en=parsed.tactic_name_en,
            tactic_name_cn=parsed.tactic_name_cn,
            description=parsed.description,
            stix_id=parsed.stix_id,
            created_at=parsed.created_at or datetime.now(),
            updated_at=parsed.updated_at or datetime.now(),
        )
        self.db.add(tactic)
        self.stats.tactics_added += 1

    def _update_tactic(self, existing: AttackTactic, parsed: ParsedTactic) -> None:
        """更新现有战术"""
        updated = False
        
        if existing.tactic_name_en != parsed.tactic_name_en:
            existing.tactic_name_en = parsed.tactic_name_en
            updated = True
        if existing.tactic_name_cn != parsed.tactic_name_cn:
            existing.tactic_name_cn = parsed.tactic_name_cn
            updated = True
        if existing.description != parsed.description:
            existing.description = parsed.description
            updated = True
        if existing.stix_id != parsed.stix_id:
            existing.stix_id = parsed.stix_id
            updated = True
        if parsed.updated_at:
            existing.updated_at = parsed.updated_at
            updated = True
        
        if updated:
            self.db.add(existing)
            self.stats.tactics_updated += 1

    def _delete_tactic(self, tactic: AttackTactic) -> None:
        """删除战术"""
        self.db.delete(tactic)
        self.stats.tactics_deleted += 1

    def _insert_technique(self, parsed: ParsedTechnique) -> None:
        """插入新技术"""
        # 需要先找到父技术的数据库 ID
        parent_db_id = None
        if parsed.parent_technique_id:
            parent_query = select(AttackTechnique.id).where(
                AttackTechnique.technique_id == parsed.parent_technique_id
            )
            result = self.db.exec(parent_query).first()
            if result:
                parent_db_id = result
        
        technique = AttackTechnique(
            technique_id=parsed.technique_id,
            technique_name=parsed.technique_name,
            is_sub_technique=parsed.is_sub_technique,
            parent_technique_id=parent_db_id,
            description=parsed.description,
            mitre_description=parsed.mitre_description,
            mitre_url=parsed.mitre_url,
            mitre_detection=parsed.mitre_detection,
            mitre_mitigation=parsed.mitre_mitigation,
            mitre_data_sources=parsed.mitre_data_sources,
            stix_id=parsed.stix_id,
            platforms=parsed.platforms,
            revoked=parsed.revoked,
            deprecated=parsed.deprecated,
            mitre_updated_at=parsed.mitre_updated_at,
            created_at=parsed.created_at or datetime.now(),
            updated_at=parsed.updated_at or datetime.now(),
        )
        self.db.add(technique)
        self.stats.techniques_added += 1

    def _update_technique(self, existing: AttackTechnique, parsed: ParsedTechnique) -> None:
        """更新现有技术"""
        updated = False
        
        if existing.technique_name != parsed.technique_name:
            existing.technique_name = parsed.technique_name
            updated = True
        if existing.is_sub_technique != parsed.is_sub_technique:
            existing.is_sub_technique = parsed.is_sub_technique
            updated = True
        if existing.description != parsed.description:
            existing.description = parsed.description
            updated = True
        if existing.mitre_description != parsed.mitre_description:
            existing.mitre_description = parsed.mitre_description
            updated = True
        if existing.mitre_url != parsed.mitre_url:
            existing.mitre_url = parsed.mitre_url
            updated = True
        if existing.mitre_detection != parsed.mitre_detection:
            existing.mitre_detection = parsed.mitre_detection
            updated = True
        if existing.mitre_mitigation != parsed.mitre_mitigation:
            existing.mitre_mitigation = parsed.mitre_mitigation
            updated = True
        if existing.mitre_data_sources != parsed.mitre_data_sources:
            existing.mitre_data_sources = parsed.mitre_data_sources
            updated = True
        if existing.stix_id != parsed.stix_id:
            existing.stix_id = parsed.stix_id
            updated = True
        if existing.platforms != parsed.platforms:
            existing.platforms = parsed.platforms
            updated = True
        if existing.revoked != parsed.revoked:
            existing.revoked = parsed.revoked
            updated = True
        if existing.deprecated != parsed.deprecated:
            existing.deprecated = parsed.deprecated
            updated = True
        if parsed.mitre_updated_at:
            existing.mitre_updated_at = parsed.mitre_updated_at
            updated = True
        if parsed.updated_at:
            existing.updated_at = parsed.updated_at
            updated = True
        
        # 更新父技术关联
        if parsed.parent_technique_id:
            parent_query = select(AttackTechnique.id).where(
                AttackTechnique.technique_id == parsed.parent_technique_id
            )
            result = self.db.exec(parent_query).first()
            if result and existing.parent_technique_id != result:
                existing.parent_technique_id = result
                updated = True
        
        if updated:
            self.db.add(existing)
            self.stats.techniques_updated += 1

    def _delete_technique(self, technique: AttackTechnique) -> None:
        """删除技术"""
        self.db.delete(technique)
        self.stats.techniques_deleted += 1

    def _insert_link(self, technique_id: str, tactic_id: str) -> None:
        """插入技术-战术关联"""
        link = AttackTechniqueTacticLink(
            technique_id=technique_id,
            tactic_id=tactic_id,
        )
        self.db.add(link)
        self.stats.links_added += 1

    def _delete_link(self, link: AttackTechniqueTacticLink) -> None:
        """删除技术-战术关联"""
        self.db.delete(link)
        self.stats.links_deleted += 1

    def commit(self) -> None:
        """提交数据库事务"""
        self.db.commit()

    def rollback(self) -> None:
        """回滚数据库事务"""
        self.db.rollback()

    def get_stats(self) -> UpdateStats:
        """获取更新统计信息"""
        return self.stats
