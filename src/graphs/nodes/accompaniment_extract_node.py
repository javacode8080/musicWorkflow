"""
伴奏提取节点

从原歌曲中提取伴奏，或者标记需要生成纯人声
"""

import os
import logging
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import AccompanimentExtractInput, AccompanimentExtractOutput
from utils.file.file import File, FileOps

# 配置日志
logger = logging.getLogger(__name__)


def accompaniment_extract_node(
    state: AccompanimentExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AccompanimentExtractOutput:
    """
    title: 伴奏提取
    desc: 从原歌曲中提取伴奏，如无原歌曲则标记为纯人声模式
    integrations: 对象存储
    """
    ctx = runtime.context
    
    # 如果没有提供原歌曲文件，返回空伴奏
    if state.original_song_file is None:
        return AccompanimentExtractOutput(
            accompaniment_url=None,
            has_accompaniment=False,
            message="未提供原歌曲文件，将生成纯人声版本。如需保留伴奏，请上传原歌曲文件。"
        )
    
    try:
        # 下载原歌曲文件到本地
        song_path = FileOps.save_to_local(
            state.original_song_file,
            f"original_{state.song_name}.mp3"
        )
        
        logger.info(f"Downloaded original song to: {song_path}")
        
        # 注意：这里需要进行人声分离处理
        # 由于没有专门的音频分离技能，我们暂时标记需要保留伴奏
        # 实际的人声分离需要使用Demucs、Spleeter等工具
        # 这里将原文件URL作为伴奏参考
        
        # 生成伴奏URL（这里需要后续音频处理）
        # 暂时使用原文件URL，在混音节点进行处理
        accompaniment_url = state.original_song_file.url if state.original_song_file.is_remote else song_path
        
        return AccompanimentExtractOutput(
            accompaniment_url=accompaniment_url,
            has_accompaniment=True,
            message=f"已获取原歌曲文件，准备进行人声分离和声音转换。"
        )
        
    except Exception as e:
        logger.error(f"Failed to process original song: {e}")
        return AccompanimentExtractOutput(
            accompaniment_url=None,
            has_accompaniment=False,
            message=f"处理原歌曲失败: {str(e)}，将生成纯人声版本。"
        )
