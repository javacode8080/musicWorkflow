"""
歌曲识别节点

根据用户提供的歌名和演唱者信息，识别并返回歌曲详细信息
"""

import json
import os
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import SongIdentifyInput, SongIdentifyOutput
from utils.llm.llm_client import create_llm_client, chat as llm_chat


def song_identify_node(
    state: SongIdentifyInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> SongIdentifyOutput:
    """
    title: 歌曲识别
    desc: 根据歌名和演唱者识别歌曲，返回歌曲信息和歌词
    integrations: 大语言模型
    """
    ctx = runtime.context
    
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
    
    # 调用大语言模型
    response = llm_chat(
        messages=[
            {"role": "system", "content": sp},
            {"role": "user", "content": user_prompt_content}
        ],
        **llm_config
    )
    
    # 解析响应
    song_info = {}
    lyrics = ""
    
    try:
        # 尝试解析JSON响应
        content = response.content if hasattr(response, 'content') else str(response)
        # 提取JSON部分（如果有）
        if "```json" in content:
            start = content.find("```json") + 7
            end = content.find("```", start)
            content = content[start:end].strip()
        elif "```" in content:
            start = content.find("```") + 3
            end = content.rfind("```")
            content = content[start:end].strip()
        
        song_info = json.loads(content)
        lyrics = song_info.get("lyrics", "") or ""
        
    except (json.JSONDecodeError, Exception) as e:
        # 记录错误但不中断执行
        song_info = {}
    
    return SongIdentifyOutput(
        song_info=song_info,
        lyrics=lyrics if lyrics else None
    )
