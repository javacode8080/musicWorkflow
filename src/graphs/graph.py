"""
音乐声音转换工作流主图编排

定义工作流的节点连接和执行流程
支持：
1. 歌曲识别
2. 歌词获取
3. 伴奏提取（如提供原歌曲）
4. 声音转换
5. 音频混音（人声+伴奏）
"""

from typing import Optional
from pydantic import BaseModel, Field
from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from utils.file.file import File

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput
)

# 导入节点函数
from graphs.nodes.song_identify_node import song_identify_node
from graphs.nodes.lyrics_fetch_node import lyrics_fetch_node
from graphs.nodes.accompaniment_extract_node import accompaniment_extract_node
from graphs.nodes.voice_convert_node import voice_convert_node
from graphs.nodes.audio_mix_node import audio_mix_node


class InitStateOutput(BaseModel):
    """初始化状态节点输出"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手名称")
    target_singer: str = Field(default="", description="目标转换歌手名称")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    original_song_file: Optional[File] = Field(default=None, description="原歌曲文件")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")


def init_state_node(
    state: GraphInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InitStateOutput:
    """
    title: 初始化状态
    desc: 将输入参数初始化为全局状态
    """
    has_accompaniment = state.original_song_file is not None
    
    return InitStateOutput(
        song_name=state.song_name,
        original_singer=state.original_singer,
        target_singer=state.target_singer,
        target_singer_gender=state.target_singer_gender or "",
        original_song_file=state.original_song_file,
        has_accompaniment=has_accompaniment
    )


def build_conversion_workflow() -> StateGraph:
    """
    构建音乐声音转换工作流
    
    工作流结构：
    输入 -> 歌曲识别 -> 歌词获取 -> 伴奏提取 -> 声音转换 -> 音频混音 -> 结束
    
    如果提供了原歌曲文件，会保留伴奏；否则生成纯人声版本。
    """
    
    # 创建状态图
    builder = StateGraph(
        GlobalState,
        input_schema=GraphInput,
        output_schema=GraphOutput
    )
    
    # 添加节点
    builder.add_node("init_state", init_state_node, metadata={"type": "task"})
    
    # 歌曲识别节点
    builder.add_node(
        "song_identify",
        song_identify_node,
        metadata={
            "type": "agent",
            "llm_cfg": "config/song_identify_llm_cfg.json"
        }
    )
    
    # 歌词获取节点
    builder.add_node(
        "lyrics_fetch",
        lyrics_fetch_node,
        metadata={
            "type": "agent",
            "llm_cfg": "config/lyrics_fetch_llm_cfg.json"
        }
    )
    
    # 伴奏提取节点
    builder.add_node(
        "accompaniment_extract",
        accompaniment_extract_node,
        metadata={"type": "task"}
    )
    
    # 声音转换节点
    builder.add_node(
        "voice_convert",
        voice_convert_node,
        metadata={
            "type": "agent",
            "llm_cfg": "config/voice_select_llm_cfg.json",
            "voice_select_cfg": "config/voice_select_llm_cfg.json"
        }
    )
    
    # 音频混音节点
    builder.add_node(
        "audio_mix",
        audio_mix_node,
        metadata={"type": "task"}
    )
    
    # 设置入口点
    builder.set_entry_point("init_state")
    
    # 添加边
    builder.add_edge("init_state", "song_identify")
    builder.add_edge("song_identify", "lyrics_fetch")
    builder.add_edge("lyrics_fetch", "accompaniment_extract")
    builder.add_edge("accompaniment_extract", "voice_convert")
    builder.add_edge("voice_convert", "audio_mix")
    builder.add_edge("audio_mix", END)
    
    return builder


# 编译工作流
workflow_builder = build_conversion_workflow()
main_graph = workflow_builder.compile()
