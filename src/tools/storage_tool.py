"""
对象存储工具

封装S3兼容对象存储操作
"""

import os
from typing import Optional
from coze_coding_dev_sdk.s3 import S3SyncStorage


class StorageTool:
    """对象存储工具类"""
    
    def __init__(self):
        """初始化存储客户端"""
        self.storage = S3SyncStorage(
            endpoint_url=os.getenv("COZE_BUCKET_ENDPOINT_URL"),
            access_key="",
            secret_key="",
            bucket_name=os.getenv("COZE_BUCKET_NAME"),
            region="cn-beijing"
        )
    
    def upload_file(self, file_path: str, file_name: str, content_type: str = "audio/mpeg") -> str:
        """
        上传文件到对象存储
        
        Args:
            file_path: 本地文件路径
            file_name: 上传后的文件名
            content_type: 文件MIME类型
            
        Returns:
            返回对象key
        """
        with open(file_path, 'rb') as f:
            file_content = f.read()
        
        key = self.storage.upload_file(
            file_content=file_content,
            file_name=file_name,
            content_type=content_type
        )
        
        return key
    
    def generate_url(self, key: str, expire_time: int = 86400) -> str:
        """
        生成文件访问URL
        
        Args:
            key: 对象key
            expire_time: 有效期（秒），默认1天
            
        Returns:
            签名URL
        """
        return self.storage.generate_presigned_url(
            key=key,
            expire_time=expire_time
        )
    
    def upload_and_get_url(self, file_path: str, file_name: str, content_type: str = "audio/mpeg") -> str:
        """
        上传文件并返回访问URL
        
        Args:
            file_path: 本地文件路径
            file_name: 上传后的文件名
            content_type: 文件MIME类型
            
        Returns:
            文件访问URL
        """
        key = self.upload_file(file_path, file_name, content_type)
        return self.generate_url(key)
