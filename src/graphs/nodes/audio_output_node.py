"""
音频输出节点

将生成的音频上传到对象存储并返回最终结果
"""

import os
import logging
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import AudioOutputInput, AudioOutputOutput
from utils.file.file import File

# 配置日志
logger = logging.getLogger(__name__)


def audio_output_node(
    state: AudioOutputInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioOutputOutput:
    """
    title: 音频输出
    desc: 将生成的音频上传到对象存储并输出最终结果
    integrations: 对象存储
    """
    ctx = runtime.context
    
    # 生成输出文件名
    safe_song_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in state.song_name)
    output_filename = f"{safe_song_name}_{state.target_singer}_cover.mp3"
    output_path = os.path.join("/tmp", output_filename)
    
    try:
        # 下载音频文件
        if state.audio_url.startswith('http'):
            response = requests.get(state.audio_url, timeout=60)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"Downloaded audio to {output_path}")
        else:
            logger.warning(f"Unexpected audio_url format: {state.audio_url}")
    
    except Exception as e:
        logger.error(f"Failed to download audio: {e}")
        # 创建一个占位文件
        with open(output_path, 'wb') as f:
            f.write(b'')
    
    # 上传到对象存储
    try:
        from tools.storage_tool import StorageTool
        storage_tool = StorageTool()
        
        # 上传文件并获取访问URL
        storage_url = storage_tool.upload_and_get_url(
            output_path,
            output_filename,
            "audio/mpeg"
        )
        
        logger.info(f"Uploaded to storage: {storage_url}")
        
        output_file = File(url=storage_url, file_type="audio")
        
    except Exception as e:
        logger.error(f"Failed to upload to storage: {e}")
        # 返回本地文件
        output_file = File(url=output_path, file_type="audio")
    
    # 生成转换信息摘要
    conversion_info = (
        f"歌曲：《{state.song_name}》\n"
        f"目标歌手：{state.target_singer}\n"
        f"使用音色：{state.selected_voice}\n"
        f"输出格式：MP3"
    )
    
    return AudioOutputOutput(
        output_audio=output_file,
        song_name=state.song_name,
        target_singer=state.target_singer,
        conversion_info=conversion_info
    )
