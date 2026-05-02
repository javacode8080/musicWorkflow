"""
声音转换节点

使用TTS将歌词转换为目标歌手的声音风格
"""

import json
import os
import requests
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import TTSClient
from coze_coding_utils.runtime_ctx.context import new_context

from graphs.state import VoiceConvertInput, VoiceConvertOutput
from utils.llm.llm_client import chat as llm_chat


def voice_convert_node(
    state: VoiceConvertInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VoiceConvertOutput:
    """
    title: 声音转换
    desc: 使用TTS将歌词转换为目标歌手的声音风格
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
    
    voice_llm_config = voice_cfg.get("config", {})
    voice_sp = voice_cfg.get("sp", "")
    voice_up = voice_cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(voice_up)
    gender = state.target_singer_gender or ("女" if "女" in state.target_singer else "男")
    user_prompt_content = up_tpl.render({
        "target_singer": state.target_singer,
        "gender": gender
    })
    
    # 调用LLM选择音色
    response = llm_chat(
        messages=[
            {"role": "system", "content": voice_sp},
            {"role": "user", "content": user_prompt_content}
        ],
        **voice_llm_config
    )
    
    # 提取音色ID
    selected_voice = "zh_female_xiaohe_uranus_bigtts"  # 默认女声
    try:
        voice_id = response.content if hasattr(response, 'content') else str(response)
        voice_id = voice_id.strip().strip('`').strip()
        
        # 验证音色ID
        valid_voices = [
            "zh_female_xiaohe_uranus_bigtts",
            "zh_female_vv_uranus_bigtts",
            "zh_male_m191_uranus_bigtts",
            "zh_male_taocheng_uranus_bigtts",
            "zh_female_xueayi_saturn_bigtts",
            "zh_male_dayi_saturn_bigtts",
            "zh_female_mizai_saturn_bigtts",
            "zh_female_jitangnv_saturn_bigtts",
            "zh_female_meilinvyou_saturn_bigtts",
            "zh_female_santongyongns_saturn_bigtts",
            "saturn_zh_female_keainvsheng_tob",
            "saturn_zh_female_tiaopigongzhu_tob",
            "saturn_zh_female_cancan_tob",
            "saturn_zh_male_shuanglangshaonian_tob",
            "saturn_zh_male_tiancaitongzhuo_tob",
            "saturn_zh_male_ruyayichen_saturn_bigtts"
        ]
        
        if voice_id in valid_voices:
            selected_voice = voice_id
            
    except Exception:
        pass  # 使用默认音色
    
    # 准备歌词文本
    lyrics = state.lyrics
    if not lyrics or len(lyrics) < 10:
        lyrics = f"这是一首{state.song_name}，由{state.target_singer}演唱。"
    
    # 调用TTS生成音频
    tts_ctx = new_context(method="tts.synthesize")
    tts_client = TTSClient(ctx=tts_ctx)
    
    audio_url, audio_size = tts_client.synthesize(
        uid=f"song_{state.song_name}",
        text=lyrics,
        speaker=selected_voice,
        audio_format="mp3",
        sample_rate=24000
    )
    
    # 构建音频信息
    audio_info = {
        "url": audio_url,
        "size": audio_size,
        "format": "mp3",
        "voice": selected_voice,
        "song_name": state.song_name,
        "target_singer": state.target_singer
    }
    
    return VoiceConvertOutput(
        audio_url=audio_url,
        selected_voice=selected_voice,
        audio_info=audio_info
    )
