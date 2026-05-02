"""
歌词获取节点

获取指定歌曲的完整歌词
"""

import json
import os
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import LyricsFetchInput, LyricsFetchOutput
from utils.llm.llm_client import chat as llm_chat


def lyrics_fetch_node(
    state: LyricsFetchInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> LyricsFetchOutput:
    """
    title: 歌词获取
    desc: 根据歌曲信息获取完整歌词
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 如果已有歌词，直接使用
    if state.song_info and state.song_info.get("lyrics"):
        lyrics = state.song_info.get("lyrics", "")
        if lyrics and len(lyrics) > 50:  # 确保歌词足够完整
            return LyricsFetchOutput(lyrics=lyrics)
    
    # 读取LLM配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH"),
        config['metadata']['llm_cfg']
    )
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt_content = up_tpl.render({
        "song_name": state.song_name,
        "original_singer": state.original_singer
    })
    
    # 调用大语言模型获取歌词
    response = llm_chat(
        messages=[
            {"role": "system", "content": sp},
            {"role": "user", "content": user_prompt_content}
        ],
        **llm_config
    )
    
    # 提取歌词内容
    lyrics = ""
    try:
        content = response.content if hasattr(response, 'content') else str(response)
        
        # 清理可能的标记
        if "未找到歌词" in content:
            lyrics = "（纯音乐）"
        else:
            # 去掉可能的JSON包装
            if content.startswith("```"):
                lines = content.split("\n")
                content = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])
            
            lyrics = content.strip()
            
    except Exception as e:
        lyrics = "（无法获取歌词）"
    
    return LyricsFetchOutput(lyrics=lyrics)
