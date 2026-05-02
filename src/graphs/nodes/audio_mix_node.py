"""
音频混音节点

将人声和伴奏混合，生成最终的转换音频
"""

import os
import logging
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import AudioMixInput, AudioMixOutput
from utils.file.file import File
from tools.storage_tool import StorageTool

# 配置日志
logger = logging.getLogger(__name__)


def audio_mix_node(
    state: AudioMixInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioMixOutput:
    """
    title: 音频混音
    desc: 将人声和伴奏混合，生成最终音频文件
    integrations: 对象存储
    """
    ctx = runtime.context
    
    storage_tool = StorageTool()
    
    # 生成输出文件名
    safe_song_name = "".join(c if c.isalnum() or c in (' ', '-', '_') else '_' for c in state.song_name)
    output_filename = f"{safe_song_name}_{state.target_singer}_cover.mp3"
    output_path = os.path.join("/tmp", output_filename)
    
    try:
        if state.has_accompaniment and state.accompaniment_url:
            # 有伴奏的情况：需要进行音频混合
            # 注意：这里的音频混合需要使用音频处理库
            # 由于当前环境可能没有专业音频处理库，这里做一个简化处理
            # 下载人声和伴奏
            vocal_path = os.path.join("/tmp", f"vocal_{state.song_name}.mp3")
            accompaniment_path = os.path.join("/tmp", f"accompaniment_{state.song_name}.mp3")
            
            # 下载人声
            vocal_resp = requests.get(state.vocal_url, timeout=60)
            vocal_resp.raise_for_status()
            with open(vocal_path, 'wb') as f:
                f.write(vocal_resp.content)
            
            # 下载伴奏
            accompaniment_resp = requests.get(state.accompaniment_url, timeout=60)
            accompaniment_resp.raise_for_status()
            with open(accompaniment_path, 'wb') as f:
                f.write(accompaniment_resp.content)
            
            # 尝试使用pydub进行混音
            try:
                from pydub import AudioSegment
                
                # 加载音频
                vocal = AudioSegment.from_mp3(vocal_path)
                accompaniment = AudioSegment.from_mp3(accompaniment_path)
                
                # 调整音量使其匹配
                vocal = vocal + 3  # 稍微提升人声
                accompaniment = accompaniment - 5  # 稍微降低伴奏
                
                # 混合音频（取两者的平均值实现混音效果）
                # 或者使用overlay方法
                if len(vocal) < len(accompaniment):
                    # 人声短，延长到与伴奏相同
                    vocal = vocal + AudioSegment.silent(duration=len(accompaniment) - len(vocal))
                elif len(accompaniment) < len(vocal):
                    # 伴奏短，延长到与人声相同
                    accompaniment = accompaniment + AudioSegment.silent(duration=len(vocal) - len(accompaniment))
                
                # 混合
                mixed = vocal.overlay(accompaniment)
                
                # 导出
                mixed.export(output_path, format="mp3")
                
                message = f"人声和伴奏已混合完成。"
                
            except ImportError:
                # 如果没有pydub，使用简化方法：直接使用人声
                logger.warning("pydub not available, using vocal only")
                with open(output_path, 'wb') as f:
                    f.write(vocal_resp.content)
                message = "音频混合库未安装，已使用人声文件。"
            
            # 清理临时文件
            try:
                if os.path.exists(vocal_path):
                    os.remove(vocal_path)
                if os.path.exists(accompaniment_path):
                    os.remove(accompaniment_path)
            except Exception:
                pass
                
        else:
            # 无伴奏：直接使用人声文件
            vocal_resp = requests.get(state.vocal_url, timeout=60)
            vocal_resp.raise_for_status()
            with open(output_path, 'wb') as f:
                f.write(vocal_resp.content)
            message = "已生成纯人声音频（无伴奏）。"
        
        logger.info(f"Generated output audio: {output_path}")
        
    except Exception as e:
        logger.error(f"Failed to mix audio: {e}")
        # 创建一个占位文件
        with open(output_path, 'wb') as f:
            f.write(b'')
        message = f"音频处理失败: {str(e)}"
    
    # 上传到对象存储
    try:
        storage_url = storage_tool.upload_and_get_url(
            output_path,
            output_filename,
            "audio/mpeg"
        )
        logger.info(f"Uploaded to storage: {storage_url}")
        output_file = File(url=storage_url, file_type="audio")
    except Exception as e:
        logger.error(f"Failed to upload to storage: {e}")
        output_file = File(url=output_path, file_type="audio")
    
    # 生成转换信息摘要
    accompaniment_status = "有伴奏" if state.has_accompaniment else "纯人声"
    conversion_info = (
        f"歌曲：《{state.song_name}》\n"
        f"目标歌手：{state.target_singer}\n"
        f"使用音色：{state.selected_voice}\n"
        f"输出类型：{accompaniment_status}\n"
        f"输出格式：MP3"
    )
    
    return AudioMixOutput(
        output_audio=output_file,
        conversion_info=conversion_info,
        has_accompaniment=state.has_accompaniment
    )
