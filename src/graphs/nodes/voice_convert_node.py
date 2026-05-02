"""
声音转换节点

使用TTS和音色特征将歌词转换为人声音频
"""

import json
import os
import time
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import TTSClient
from coze_coding_utils.runtime_ctx.context import new_context

from graphs.state import VoiceConvertInput, VoiceConvertOutput


# 常用音色列表
COMMON_VOICES = [
    "zh_female_xiaoyang",        # 女声-小雅
    "zh_female_xiangxiang",      # 女声-萧萧
    "zh_male_shaun",             # 男声-沈诺
    "zh_male_tianjun",           # 男声-天军
    "zh_female_xiaohe_uranus_bigtts",  # 女声-小禾天王星
    "zh_male_baoman",            # 男声-暴漫
    "zh_female_yuer",            # 女声-悦儿
]


def voice_convert_node(
    state: VoiceConvertInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VoiceConvertOutput:
    """
    title: 声音转换
    desc: 使用TTS根据音色特征将歌词转换为人声音频
    integrations: 语音合成(TTS)
    """
    ctx = runtime.context
    
    # 准备歌词文本
    lyrics = state.lyrics
    if not lyrics or len(lyrics) < 10:
        lyrics = f"这是一首{state.song_name}，由{state.target_singer}演唱。"
    
    # 准备提示文本，包含音色特征
    voice_prompt = f"请用{state.target_singer}的音色风格朗读：" + lyrics
    
    # 调用TTS生成音频
    tts_ctx = new_context(method="tts.synthesize")
    tts_client = TTSClient(ctx=tts_ctx)
    
    vocal_url = None
    selected_voice = ""
    
    # 优先使用推荐音色，然后尝试其他音色
    voices_to_try = []
    
    if state.target_voice_feature:
        # 从音色特征中提取推荐的voice_id
        import re
        voice_match = re.search(r'voice_id["\s:]+([a-zA-Z0-9_]+)', state.target_voice_feature)
        if voice_match:
            voices_to_try.append(voice_match.group(1))
    
    # 添加通用音色列表作为备选
    voices_to_try.extend(COMMON_VOICES)
    
    last_error = None
    max_retries = 3
    
    for retry in range(max_retries):
        for voice_to_try in voices_to_try:
            try:
                vocal_url, audio_size = tts_client.synthesize(
                    uid=f"song_{state.song_name}",
                    text=voice_prompt,
                    speaker=voice_to_try,
                    audio_format="mp3",
                    sample_rate=24000
                )
                selected_voice = voice_to_try
                break
            except Exception as e:
                last_error = e
                error_str = str(e)
                # 如果是资源不足错误，等待后重试
                if "资源点不足" in error_str or "临时不可用" in error_str:
                    time.sleep(2)
                    continue
                else:
                    continue
        if vocal_url:
            break
        # 重试前等待
        if retry < max_retries - 1:
            time.sleep(3)
    
    if not vocal_url:
        # 如果TTS完全失败，返回None，让混音节点处理
        return VoiceConvertOutput(
            converted_vocal_url=None,
            has_accompaniment=state.accompaniment_url is not None
        )
    
    return VoiceConvertOutput(
        converted_vocal_url=vocal_url,
        has_accompaniment=state.accompaniment_url is not None
    )
