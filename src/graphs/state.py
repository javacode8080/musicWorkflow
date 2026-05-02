"""
状态定义文件

定义工作流的全局状态、输入输出、节点出入参
"""

import os
from typing import Literal, Optional, List
from pydantic import BaseModel, Field
from utils.file.file import File


class GlobalState(BaseModel):
    """全局状态定义"""
    # 输入参数
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手名称")
    target_singer: str = Field(default="", description="目标歌手名称")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    
    # 音频文件
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频文件")
    target_voice_sample: Optional[File] = Field(default=None, description="目标歌手声音样本")
    
    # 中间状态
    song_info: str = Field(default="", description="歌曲信息")
    lyrics: str = Field(default="", description="歌曲歌词")
    accompaniment_url: Optional[str] = Field(default=None, description="提取的伴奏URL")
    target_voice_feature: str = Field(default="", description="目标歌手音色特征描述")
    converted_vocal_url: Optional[str] = Field(default=None, description="转换后的人声音频URL")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
    
    # 输出
    output_audio: Optional[File] = Field(default=None, description="最终输出音频")
    conversion_info: str = Field(default="", description="转换信息")


class GraphInput(BaseModel):
    """工作流的输入"""
    song_name: str = Field(..., description="歌曲名称")
    original_singer: str = Field(..., description="原唱歌手名称")
    target_singer: str = Field(..., description="目标歌手名称")
    target_singer_gender: Optional[str] = Field(default="", description="目标歌手性别，可选")
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频文件URL")
    target_voice_sample: Optional[File] = Field(default=None, description="目标歌手声音样本文件URL")


class GraphOutput(BaseModel):
    """工作流的输出"""
    output_audio: File = Field(..., description="最终转换后的音频文件")
    song_name: str = Field(..., description="歌曲名称")
    target_singer: str = Field(..., description="目标歌手名称")
    conversion_info: str = Field(default="", description="转换信息摘要")
    has_accompaniment: bool = Field(default=False, description="是否包含伴奏")


class InitStateInput(BaseModel):
    """初始化状态节点的输入"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手")
    target_singer: str = Field(default="", description="目标歌手")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频")
    target_voice_sample: Optional[File] = Field(default=None, description="目标歌手声音样本")


class InitStateOutput(BaseModel):
    """初始化状态节点的输出"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手")
    target_singer: str = Field(default="", description="目标歌手")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频")
    target_voice_sample: Optional[File] = Field(default=None, description="目标歌手声音样本")
    lyrics: str = Field(default="", description="歌曲歌词")


class AccompanimentExtractInput(BaseModel):
    """伴奏提取节点的输入"""
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频")
    song_name: str = Field(default="", description="歌曲名称")


class AccompanimentExtractOutput(BaseModel):
    """伴奏提取节点的输出"""
    accompaniment_url: Optional[str] = Field(default=None, description="提取的伴奏URL")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
    lyrics: str = Field(default="", description="歌曲歌词")


class VoiceFeatureExtractInput(BaseModel):
    """音色特征提取节点的输入"""
    target_voice_sample: Optional[File] = Field(default=None, description="目标歌手声音样本")
    target_singer: str = Field(default="", description="目标歌手名称")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频")
    original_audio: Optional[File] = Field(default=None, description="原歌曲音频（用于对比）")


class VoiceFeatureExtractOutput(BaseModel):
    """音色特征提取节点的输出"""
    target_voice_feature: str = Field(default="", description="目标歌手音色特征描述")
    recommended_voice_id: str = Field(default="", description="推荐的音色ID")


class LyricsFetchInput(BaseModel):
    """歌词获取节点的输入"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手")


class LyricsFetchOutput(BaseModel):
    """歌词获取节点的输出"""
    lyrics: str = Field(default="", description="歌曲歌词")
    song_info: str = Field(default="", description="歌曲信息")


class VoiceConvertInput(BaseModel):
    """声音转换节点的输入"""
    lyrics: str = Field(default="", description="歌词文本")
    song_name: str = Field(default="", description="歌曲名称")
    target_singer: str = Field(default="", description="目标歌手")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    target_voice_feature: str = Field(default="", description="音色特征")
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏URL")


class VoiceConvertOutput(BaseModel):
    """声音转换节点的输出"""
    converted_vocal_url: Optional[str] = Field(default=None, description="转换后的人声音频")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")


class AudioMixInput(BaseModel):
    """音频混音节点的输入"""
    vocal_url: Optional[str] = Field(default=None, description="人声音频URL")
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏URL")
    song_name: str = Field(default="", description="歌曲名称")
    target_singer: str = Field(default="", description="目标歌手")


class AudioMixOutput(BaseModel):
    """音频混音节点的输出"""
    output_audio: File = Field(..., description="最终混音输出")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
