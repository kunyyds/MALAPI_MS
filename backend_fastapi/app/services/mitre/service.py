"""
MITRE ATT&CK 更新服务
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from sqlmodel import Session

from .config import MitreConfig
from .downloader import StixDownloader
from .parser import StixParser
from .updater import AttackDataUpdater, UpdateStats

logger = logging.getLogger(__name__)


class MitreUpdateService:
    """
    MITRE ATT&CK 数据更新服务类
    """

    def __init__(self, db: Session, config: Optional[MitreConfig] = None):
        """
        初始化更新服务
        
        Args:
            db: 数据库会话
            config: MITRE 配置，默认为 None，会使用默认配置
        """
        self.db = db
        self.config = config or MitreConfig()
        self.downloader = StixDownloader(self.config)
        self._is_running = False
        self._last_update_time: Optional[datetime] = None
        self._last_update_stats: Optional[UpdateStats] = None
        self._last_update_error: Optional[str] = None

    async def run_update(self, use_cache: bool = True, batch_size: int = 100) -> UpdateStats:
        """
        执行完整的 ATT&CK 数据更新流程
        
        Args:
            use_cache: 是否使用缓存，默认为 True
            batch_size: 每批次更新的数据量，默认为 100
            
        Returns:
            更新统计信息
            
        Raises:
            Exception: 更新失败时抛出
        """
        if self._is_running:
            raise Exception("更新任务正在运行中")
        
        self._is_running = True
        self._last_update_error = None
        
        try:
            logger.info("=== 开始 MITRE 数据更新流程 ===")

            # 1. 下载 STIX 数据
            logger.info("步骤 1/3: 下载 STIX 数据...")
            if use_cache and self.downloader.is_cache_exists():
                filepath = self.downloader.get_cached_filepath()
                logger.info(f"使用缓存文件: {filepath}")
            else:
                logger.info("正在从 MITRE GitHub 下载 STIX 数据...")
                filepath = self.downloader.download_and_save()
                logger.info(f"下载完成，保存到: {filepath}")

            # 2. 解析 STIX 数据
            logger.info("步骤 2/3: 解析 STIX 数据...")
            parser = StixParser(self.config)
            parser.parse_from_file(filepath)
            logger.info(f"解析完成: {parser.get_tactics_count()} 个战术, {parser.get_techniques_count()} 个技术")
            
            # 3. 更新数据库（使用分批更新避免连接超时）
            logger.info("步骤 3/3: 更新数据库...")
            updater = AttackDataUpdater(self.db)

            # 更新战术
            logger.info("更新战术数据...")
            tactics = parser.get_tactics()
            self._update_tactics_in_batches(updater, tactics, batch_size)
            self.db.commit()
            logger.info("战术数据更新完成")

            # 更新技术（分批处理）
            logger.info("更新技术数据...")
            techniques = parser.get_techniques()
            self._update_techniques_in_batches(updater, techniques, batch_size)
            self.db.commit()
            logger.info("技术数据更新完成")

            # 更新技术-战术关联（分批处理）
            logger.info("更新技术-战术关联...")
            self._update_links_in_batches(updater, techniques, batch_size)
            self.db.commit()
            logger.info("技术-战术关联更新完成")

            # 更新状态
            self._last_update_time = datetime.now()
            self._last_update_stats = updater.get_stats()

            logger.info(f"=== MITRE 数据更新完成 === 统计: {self._format_stats(self._last_update_stats)}")
            
        except Exception as e:
            logger.error(f"MITRE 数据更新失败: {str(e)}")
            self._last_update_error = str(e)
            try:
                self.db.rollback()
            except Exception:
                pass
            raise
        finally:
            self._is_running = False

        return self._last_update_stats

    def _update_tactics_in_batches(self, updater: AttackDataUpdater, tactics: list, batch_size: int) -> None:
        """
        分批更新战术数据
        
        Args:
            updater: 数据库更新器
            tactics: 战术列表
            batch_size: 每批次大小
        """
        # 获取现有战术
        existing_tactics = updater._get_existing_tactics()
        parsed_ids = {p.tactic_id for p in tactics}
        
        # 分批处理新增和更新
        for i in range(0, len(tactics), batch_size):
            batch = tactics[i:i + batch_size]
            for parsed in batch:
                if parsed.tactic_id in existing_tactics:
                    updater._update_tactic(existing_tactics[parsed.tactic_id], parsed)
                else:
                    updater._insert_tactic(parsed)
            self.db.commit()
        
        # 处理删除（单独处理）
        for existing_id, existing in existing_tactics.items():
            if existing_id not in parsed_ids:
                updater._delete_tactic(existing)
        self.db.commit()

    def _update_techniques_in_batches(self, updater: AttackDataUpdater, techniques: list, batch_size: int) -> None:
        """
        分批更新技术数据
        
        Args:
            updater: 数据库更新器
            techniques: 技术列表
            batch_size: 每批次大小
        """
        # 获取现有技术
        existing_techniques = updater._get_existing_techniques()
        parsed_ids = {p.technique_id for p in techniques}
        
        # 先处理父技术（非子技术）
        parent_techniques = [t for t in techniques if not t.is_sub_technique]
        for i in range(0, len(parent_techniques), batch_size):
            batch = parent_techniques[i:i + batch_size]
            for parsed in batch:
                if parsed.technique_id in existing_techniques:
                    updater._update_technique(existing_techniques[parsed.technique_id], parsed)
                else:
                    updater._insert_technique(parsed)
            self.db.commit()
        
        # 再处理子技术
        sub_techniques = [t for t in techniques if t.is_sub_technique]
        for i in range(0, len(sub_techniques), batch_size):
            batch = sub_techniques[i:i + batch_size]
            for parsed in batch:
                if parsed.technique_id in existing_techniques:
                    updater._update_technique(existing_techniques[parsed.technique_id], parsed)
                else:
                    updater._insert_technique(parsed)
            self.db.commit()
        
        # 处理删除
        for existing_id, existing in existing_techniques.items():
            if existing_id not in parsed_ids:
                updater._delete_technique(existing)
        self.db.commit()

    def _update_links_in_batches(self, updater: AttackDataUpdater, techniques: list, batch_size: int) -> None:
        """
        分批更新技术-战术关联
        
        Args:
            updater: 数据库更新器
            techniques: 技术列表（包含战术关联）
            batch_size: 每批次大小
        """
        # 获取现有关联
        existing_links = updater._get_existing_links()
        
        # 构建期望的关联集合
        expected_links = set()
        for parsed in techniques:
            for tactic_id in parsed.tactics:
                expected_links.add((parsed.technique_id, tactic_id))
        
        # 分批添加新关联
        new_links = expected_links - set(existing_links.keys())
        new_links_list = list(new_links)
        
        for i in range(0, len(new_links_list), batch_size):
            batch = new_links_list[i:i + batch_size]
            for tech_id, tactic_id in batch:
                updater._insert_link(tech_id, tactic_id)
            self.db.commit()
        
        # 分批删除已不存在的关联
        old_links = set(existing_links.keys()) - expected_links
        old_links_list = list(old_links)
        
        for i in range(0, len(old_links_list), batch_size):
            batch = old_links_list[i:i + batch_size]
            for tech_id, tactic_id in batch:
                if (tech_id, tactic_id) in existing_links:
                    updater._delete_link(existing_links[(tech_id, tactic_id)])
            self.db.commit()

    def is_running(self) -> bool:
        """
        检查更新任务是否正在运行
        
        Returns:
            True 如果更新任务正在运行，否则 False
        """
        return self._is_running

    def get_status(self) -> Dict[str, any]:
        """
        获取更新状态信息
        
        Returns:
            状态信息字典
        """
        return {
            "is_running": self._is_running,
            "last_update": self._last_update_time.isoformat() if self._last_update_time else None,
            "next_scheduled_update": self._calculate_next_update_time().isoformat() if self.config.enable_scheduled_update else None,
            "last_status": "success" if self._last_update_time and not self._last_update_error else "failed",
            "last_error": self._last_update_error,
            "last_update_stats": self._format_stats(self._last_update_stats) if self._last_update_stats else None,
        }

    def _calculate_next_update_time(self) -> datetime:
        """
        计算下次计划更新时间
        
        Returns:
            下次更新时间
        """
        if self._last_update_time:
            return self._last_update_time + timedelta(hours=self.config.update_interval_hours)
        else:
            now = datetime.now()
            next_update = now.replace(hour=self.config.scheduled_update_hour, minute=0, second=0)
            if next_update <= now:
                next_update += timedelta(days=7)
            return next_update

    def _format_stats(self, stats: UpdateStats) -> Dict[str, int]:
        """
        格式化更新统计信息
        
        Args:
            stats: 更新统计信息
            
        Returns:
            格式化后的统计字典
        """
        return {
            "tactics_added": stats.tactics_added,
            "tactics_updated": stats.tactics_updated,
            "tactics_deleted": stats.tactics_deleted,
            "techniques_added": stats.techniques_added,
            "techniques_updated": stats.techniques_updated,
            "techniques_deleted": stats.techniques_deleted,
            "links_added": stats.links_added,
            "links_deleted": stats.links_deleted,
        }
