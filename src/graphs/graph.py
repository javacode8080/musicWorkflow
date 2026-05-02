"""
主图编排

定义工作流的整体结构和节点流向
"""

from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from langchain_core.runnables import RunnableConfig
from coze_coding_utils.runtime_ctx.context import Context

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    InitStateInput,
    InitStateOutput,
    AccompanimentExtractInput,
    AccompanimentExtractOutput,
    VoiceFeatureExtractInput,
    VoiceFeatureExtractOutput,
    VoiceConvertInput,
    VoiceConvertOutput,
    AudioMixInput,
    AudioMixOutput,
)
from graphs.nodes.accompaniment_extract_node import accompaniment_extract_node
from graphs.nodes.voice_feature_node import voice_feature_extract_node
from graphs.nodes.voice_convert_node import voice_convert_node
from graphs.nodes.audio_mix_node import audio_mix_node


def init_state_node(
    state: InitStateInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> InitStateOutput:
    """
    title: 初始化状态
    desc: 初始化工作流状态，保存输入参数
    integrations: []
    """
    return InitStateOutput(
        song_name=state.song_name,
        original_singer=state.original_singer,
        target_singer=state.target_singer,
        target_singer_gender=state.target_singer_gender or "",
        original_audio=state.original_audio,
        target_voice_sample=state.target_voice_sample,
        lyrics=""
    )


# 创建状态图
builder = StateGraph(GlobalState, input_schema=GraphInput, output_schema=GraphOutput)

# 添加节点
builder.add_node("init_state", init_state_node)
builder.add_node("accompaniment_extract", accompaniment_extract_node, metadata={"type": "task"})
builder.add_node("voice_feature_extract", voice_feature_extract_node, metadata={"type": "agent", "llm_cfg": "config/voice_feature_llm_cfg.json"})
builder.add_node("voice_convert", voice_convert_node, metadata={"type": "task"})
builder.add_node("audio_mix", audio_mix_node, metadata={"type": "task"})

# 设置入口点
builder.set_entry_point("init_state")

# 添加边 - 初始化后并行执行两个节点
builder.add_edge("init_state", "accompaniment_extract")
builder.add_edge("init_state", "voice_feature_extract")

# 并行节点汇聚 - 伴奏提取和音色特征提取完成后汇聚到声音转换
builder.add_edge(["accompaniment_extract", "voice_feature_extract"], "voice_convert")

# 添加后续边
builder.add_edge("voice_convert", "audio_mix")
builder.add_edge("audio_mix", END)

# 编译图
main_graph = builder.compile()
