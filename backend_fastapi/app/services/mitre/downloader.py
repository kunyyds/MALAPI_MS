"""
STIX 数据下载器
"""

import os
import requests
from typing import Optional

from .config import MitreConfig


class StixDownloader:
    """
    STIX 数据下载器类
    """

    def __init__(self, config: Optional[MitreConfig] = None):
        """
        初始化下载器
        
        Args:
            config: MITRE 配置，默认为 None，会使用默认配置
        """
        self.config = config or MitreConfig()
        self._ensure_cache_dir()

    def _ensure_cache_dir(self) -> None:
        """确保缓存目录存在"""
        os.makedirs(self.config.cache_dir, exist_ok=True)

    def download(self, url: Optional[str] = None) -> str:
        """
        下载 STIX 数据
        
        Args:
            url: STIX 数据下载地址，默认为配置中的地址
            
        Returns:
            下载的 STIX JSON 数据字符串
            
        Raises:
            requests.exceptions.RequestException: 下载失败时抛出
        """
        download_url = url or self.config.mitre_stix_url
        
        response = requests.get(
            download_url,
            timeout=self.config.download_timeout
        )
        response.raise_for_status()
        
        return response.text

    def download_and_save(self, filename: Optional[str] = None) -> str:
        """
        下载并保存 STIX 数据到本地缓存
        
        Args:
            filename: 保存的文件名，默认为 "enterprise-attack.json"
            
        Returns:
            保存的文件路径
        """
        if filename is None:
            filename = "enterprise-attack.json"
            
        filepath = os.path.join(self.config.cache_dir, filename)
        content = self.download()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        return filepath

    def get_cached_filepath(self, filename: Optional[str] = None) -> str:
        """
        获取缓存文件路径
        
        Args:
            filename: 文件名，默认为 "enterprise-attack.json"
            
        Returns:
            缓存文件路径
        """
        if filename is None:
            filename = "enterprise-attack.json"
            
        return os.path.join(self.config.cache_dir, filename)

    def is_cache_exists(self, filename: Optional[str] = None) -> bool:
        """
        检查缓存文件是否存在
        
        Args:
            filename: 文件名，默认为 "enterprise-attack.json"
            
        Returns:
            True 如果缓存文件存在，否则 False
        """
        filepath = self.get_cached_filepath(filename)
        return os.path.exists(filepath)
