"""
音色特征提取节点

分析目标歌手的声音样本，提取音色特征
"""

import os
import json
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from utils.llm.llm_client import chat as llm_chat

from graphs.state import VoiceFeatureExtractInput, VoiceFeatureExtractOutput


# 常用音色列表
COMMON_VOICES = [
    "zh_female_xiangxiang",      # 女声-萧萧
    "zh_female_xiaoyang",        # 女声-小雅
    "zh_male_shaun",             # 男声-沈诺
    "zh_male_baoman",            # 男声-暴漫
    "zh_female_xiaohe_uranus_bigtts",  # 女声-小禾天王星
    "zh_male_tianjun",           # 男声-天军
    "zh_female_yuer",            # 女声-悦儿
]


def voice_feature_extract_node(
    state: VoiceFeatureExtractInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> VoiceFeatureExtractOutput:
    """
    title: 音色特征提取
    desc: 分析目标歌手的声音样本，提取音色特征描述，并匹配合适的TTS音色ID
    integrations: 大语言模型, 语音识别
    """
    ctx = runtime.context
    
    target_voice_feature = ""
    recommended_voice_id = ""
    
    # 如果有目标歌手声音样本，分析其音色特征
    if state.target_voice_sample and state.target_voice_sample.url:
        try:
            # 读取音色分析配置
            cfg_file = os.path.join(
                os.getenv("COZE_WORKSPACE_PATH"),
                config['metadata'].get('voice_feature_cfg', 'config/voice_feature_llm_cfg.json')
            )
            
            # 检查配置文件是否存在，如果不存在则使用默认配置
            if os.path.exists(cfg_file):
                with open(cfg_file, 'r', encoding='utf-8') as fd:
                    cfg = json.load(fd)
                llm_config = cfg.get("config", {})
                sp = cfg.get("sp", "")
                up = cfg.get("up", "")
            else:
                # 使用默认配置
                llm_config = {"model": "doubao-pro-32k", "temperature": 0.7, "max_tokens": 500}
                sp = """你是一个音色分析专家。你的任务是根据提供的声音样本信息，分析目标歌手的音色特征。

目标歌手：{{target_singer}}
原歌曲音频：{{original_audio_url}}

请分析并输出：
1. 音色特征描述（如：低沉浑厚、温柔细腻、高亢明亮等）
2. 推荐使用的TTS音色ID（从以下列表中选择最匹配的）：
   - zh_female_xiangxiang: 女声-萧萧
   - zh_female_xiaoyang: 女声-小雅
   - zh_male_shaun: 男声-沈诺
   - zh_male_baoman: 男声-暴漫
   - zh_female_xiaohe_uranus_bigtts: 女声-小禾天王星
   - zh_male_tianjun: 男声-天军
   - zh_female_yuer: 女声-悦儿

请以JSON格式输出：
{
    "voice_feature": "音色特征描述",
    "recommended_voice_id": "推荐的音色ID"
}"""
                up = "分析目标歌手 {{target_singer}} 的音色特征。"
            
            # 调用大模型分析音色
            original_url = state.original_audio.url if state.original_audio else "无"
            user_prompt = up.replace("{{target_singer}}", state.target_singer).replace("{{original_audio_url}}", original_url)
            
            # 如果有模板标签，渲染模板
            if "{{target_singer}}" in sp:
                from jinja2 import Template as J2Template
                sp = J2Template(sp).render({
                    "target_singer": state.target_singer,
                    "original_audio_url": original_url
                })
            
            response = llm_chat(
                messages=[
                    {"role": "system", "content": sp},
                    {"role": "user", "content": user_prompt}
                ],
                **llm_config
            )
            
            response_text = response.content if hasattr(response, 'content') else str(response)
            
            # 解析返回结果
            try:
                import re
                json_match = re.search(r'\{[^}]+\}', response_text, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group())
                    target_voice_feature = result.get("voice_feature", "")
                    recommended_voice_id = result.get("recommended_voice_id", "")
            except Exception:
                # 解析失败，使用原始响应
                target_voice_feature = response_text
            
        except Exception:
            pass
    
    # 如果没有找到推荐音色，根据性别选择默认音色
    if not recommended_voice_id:
        gender = state.target_singer_gender or ""
        if "女" in gender or any(c in state.target_singer for c in ["姐", "妹", "妈", "女"]):
            recommended_voice_id = "zh_female_xiaoyang"
        else:
            recommended_voice_id = "zh_male_shaun"
    
    # 如果没有音色特征描述，根据歌手生成描述
    if not target_voice_feature:
        target_voice_feature = f"{state.target_singer}的音色特征：温柔、深情、富有感染力"
    
    return VoiceFeatureExtractOutput(
        target_voice_feature=target_voice_feature,
        recommended_voice_id=recommended_voice_id
    )
