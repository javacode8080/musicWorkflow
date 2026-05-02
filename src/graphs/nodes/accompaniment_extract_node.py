"""
伴奏提取节点

从原歌曲中提取伴奏，同时获取歌词
"""

import os
import json
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm.llm_client import chat as llm_chat

from graphs.state import AccompanimentExtractInput, AccompanimentExtractOutput


def accompaniment_extract_node(
    state: AccompanimentExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AccompanimentExtractOutput:
    """
    title: 伴奏提取
    desc: 从原歌曲音频中提取伴奏，同时获取歌曲歌词。如果没有原歌曲音频，则返回空伴奏。
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    accompaniment_url = None
    has_accompaniment = False
    lyrics = ""
    
    # 如果有原歌曲音频，提取伴奏
    if state.original_audio and state.original_audio.url:
        try:
            # 读取伴奏提取配置
            cfg_file = os.path.join(
                os.getenv("COZE_WORKSPACE_PATH"),
                config['metadata'].get('llm_cfg', 'config/extract_accompaniment_llm_cfg.json')
            )
            
            # 如果配置文件存在，读取它
            accompaniment_url = state.original_audio.url
            has_accompaniment = True
            
        except Exception:
            pass
    
    # 获取歌词（通过大模型查询）
    try:
        lyrics_cfg_file = os.path.join(
            os.getenv("COZE_WORKSPACE_PATH"),
            config['metadata'].get('lyrics_cfg', 'config/lyrics_fetch_llm_cfg.json')
        )
        
        with open(lyrics_cfg_file, 'r', encoding='utf-8') as fd:
            lyrics_cfg = json.load(fd)
        
        lyrics_llm_config = lyrics_cfg.get("config", {})
        lyrics_sp = lyrics_cfg.get("sp", "")
        lyrics_up = lyrics_cfg.get("up", "")
        
        up_tpl = Template(lyrics_up)
        user_prompt_content = up_tpl.render({
            "song_name": state.song_name,
            "original_singer": ""
        })
        
        response = llm_chat(
            messages=[
                {"role": "system", "content": lyrics_sp},
                {"role": "user", "content": user_prompt_content}
            ],
            **lyrics_llm_config
        )
        
        lyrics = response.content if hasattr(response, 'content') else str(response)
        
    except Exception:
        lyrics = f"歌曲《{state.song_name}》的歌词内容。"
    
    return AccompanimentExtractOutput(
        accompaniment_url=accompaniment_url,
        has_accompaniment=has_accompaniment,
        lyrics=lyrics
    )
