"""
音频混音节点

将人声和伴奏混合，生成最终音频
"""

import os
import json
import tempfile
import requests
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from utils.file.file import File
from tools.storage_tool import StorageTool

from graphs.state import AudioMixInput, AudioMixOutput


def download_file(url: str, output_path: str) -> str:
    """下载文件到本地"""
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    with open(output_path, 'wb') as f:
        f.write(response.content)
    return output_path


def audio_mix_node(
    state: AudioMixInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioMixOutput:
    """
    title: 音频混音输出
    desc: 将转换后的人声与伴奏混合，生成最终音频并上传到存储
    integrations: 对象存储
    """
    ctx = runtime.context
    
    output_file = None
    has_accompaniment = False
    
    # 确定输出文件名
    output_filename = f"{state.song_name}_{state.target_singer}_cover.mp3"
    
    # 如果有人声，进行混音或直接使用
    if state.vocal_url:
        try:
            # 下载人声文件
            temp_dir = tempfile.gettempdir()
            vocal_file = download_file(state.vocal_url, os.path.join(temp_dir, "vocal.mp3"))
            
            # 如果也有伴奏，进行混音
            if state.accompaniment_url:
                try:
                    accompaniment_file = download_file(state.accompaniment_url, os.path.join(temp_dir, "accompaniment.mp3"))
                    
                    # 使用pydub进行混音
                    from pydub import AudioSegment
                    
                    # 加载音频文件
                    vocal = AudioSegment.from_file(vocal_file)
                    accompaniment = AudioSegment.from_file(accompaniment_file)
                    
                    # 调整人声音量（适当提高）
                    vocal = vocal + 3  # 增加3dB
                    
                    # 调整伴奏音量（降低作为背景）
                    accompaniment = accompaniment - 6  # 降低6dB
                    
                    # 确保两个音频长度一致
                    if len(vocal) > len(accompaniment):
                        accompaniment = accompaniment + AudioSegment.silent(duration=len(vocal) - len(accompaniment))
                    else:
                        accompaniment = accompaniment[:len(vocal)]
                    
                    # 混合音频
                    mixed = vocal.overlay(accompaniment)
                    
                    # 导出混音结果
                    output_path = os.path.join(temp_dir, output_filename)
                    mixed.export(output_path, format="mp3")
                    
                    # 上传到对象存储
                    storage = StorageTool()
                    storage.upload_file(output_path, output_filename)
                    output_url = storage.generate_url(output_filename)
                    
                    output_file = File(url=output_url, file_type="audio")
                    has_accompaniment = True
                    
                except Exception:
                    # 混音失败，直接使用人声
                    storage = StorageTool()
                    storage.upload_file(vocal_file, output_filename)
                    output_url = storage.generate_url(output_filename)
                    output_file = File(url=output_url, file_type="audio")
                    has_accompaniment = False
            else:
                # 没有伴奏，直接使用人声
                storage = StorageTool()
                storage.upload_file(vocal_file, output_filename)
                output_url = storage.generate_url(output_filename)
                output_file = File(url=output_url, file_type="audio")
                has_accompaniment = False
                
        except Exception as e:
            # 下载失败，使用原URL
            storage = StorageTool()
            storage.upload_file(state.vocal_url, output_filename)
            output_url = storage.generate_url(output_filename)
            output_file = File(url=output_url, file_type="audio")
            has_accompaniment = False
    
    # 如果没有人声但有伴奏，使用伴奏（标记为伴奏音乐）
    elif state.accompaniment_url:
        try:
            storage = StorageTool()
            temp_dir = tempfile.gettempdir()
            accompaniment_file = download_file(state.accompaniment_url, os.path.join(temp_dir, "accompaniment.mp3"))
            storage.upload_file(accompaniment_file, output_filename)
            output_url = storage.generate_url(output_filename)
            output_file = File(url=output_url, file_type="audio")
            has_accompaniment = True
        except Exception:
            raise Exception("无法处理音频文件")
    else:
        raise Exception("没有可用的音频文件进行混音")
    
    return AudioMixOutput(
        output_audio=output_file,
        has_accompaniment=has_accompaniment
    )
