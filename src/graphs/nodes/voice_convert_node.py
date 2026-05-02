"""
声音转换节点

使用TTS将歌词转换为人声音频
"""

import json
import os
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import TTSClient
from coze_coding_utils.runtime_ctx.context import new_context

from graphs.state import VoiceConvertInput, VoiceConvertOutput
from utils.llm.llm_client import chat as llm_chat


# 常用音色列表（按优先级排序）
COMMON_VOICES = [
    "zh_female_xiangxiang",      # 女声-萧萧
    "zh_female_xiaoyang",        # 女声-小雅
    "zh_male_shaun",             # 男声-沈诺
    "zh_male_baoman",            # 男声-暴漫
    "zh_female_xiaohe_uranus_bigtts",  # 女声-小禾天王星
]


def voice_convert_node(
    state: VoiceConvertInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VoiceConvertOutput:
    """
    title: 声音转换
    desc: 使用TTS将歌词转换为人声音频（后续会与伴奏混合）
    integrations: 大语言模型, 语音合成(TTS)
    """
    ctx = runtime.context
    
    # 读取音色选择配置文件
    voice_cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        config['metadata'].get('voice_select_cfg', 'config/voice_select_llm_cfg.json')
    )
    
    with open(voice_cfg_file, 'r', encoding='utf-8') as fd:
        voice_cfg = json.load(fd)
    
    # 尝试使用大模型选择音色，如果失败则使用默认音色
    selected_voice = COMMON_VOICES[0]  # 默认使用第一个音色
    
    try:
        voice_llm_config = voice_cfg.get("config", {})
        voice_sp = voice_cfg.get("sp", "")
        voice_up = voice_cfg.get("up", "")
        
        up_tpl = Template(voice_up)
        gender = state.target_singer_gender or ("女" if "女" in state.target_singer else "男")
        user_prompt_content = up_tpl.render({
            "target_singer": state.target_singer,
            "gender": gender
        })
        
        response = llm_chat(
            messages=[
                {"role": "system", "content": voice_sp},
                {"role": "user", "content": user_prompt_content}
            ],
            **voice_llm_config
        )
        
        # 解析大模型返回的音色
        try:
            voice_id = response.content if hasattr(response, 'content') else str(response)
            voice_id = voice_id.strip().strip('`').strip()
            
            # 验证音色ID
            if voice_id in COMMON_VOICES:
                selected_voice = voice_id
        except Exception:
            pass
            
    except Exception:
        pass  # 使用默认音色
    
    # 准备歌词文本
    lyrics = state.lyrics
    if not lyrics or len(lyrics) < 10:
        lyrics = f"这是一首{state.song_name}，由{state.target_singer}演唱。"
    
    # 调用TTS生成音频，带重试机制
    tts_ctx = new_context(method="tts.synthesize")
    tts_client = TTSClient(ctx=tts_ctx)
    
    vocal_url = None
    audio_size = 0
    
    # 尝试的音色列表（优先使用选中的音色，然后尝试其他常用音色）
    voices_to_try = [selected_voice] + [v for v in COMMON_VOICES if v != selected_voice]
    
    last_error = None
    for voice_to_try in voices_to_try:
        try:
            vocal_url, audio_size = tts_client.synthesize(
                uid=f"song_{state.song_name}",
                text=lyrics,
                speaker=voice_to_try,
                audio_format="mp3",
                sample_rate=24000
            )
            selected_voice = voice_to_try  # 更新为实际成功的音色
            break
        except Exception as e:
            last_error = e
            continue
    
    if not vocal_url:
        raise Exception(f"TTS合成失败，已尝试所有音色。最后错误: {last_error}")
    
    return VoiceConvertOutput(
        vocal_url=vocal_url,
        selected_voice=selected_voice,
        has_accompaniment=state.accompaniment_url is not None
    )
