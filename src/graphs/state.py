"""
音乐声音转换工作流状态定义

定义全局状态、图输入输出、以及各节点的输入输出数据结构
"""

from typing import Optional, List
from pydantic import BaseModel, Field
from utils.file.file import File


class GraphInput(BaseModel):
    """工作流输入：歌曲和目标歌手信息"""
    song_name: str = Field(..., description="歌曲名称")
    original_singer: str = Field(..., description="原唱歌手名称")
    target_singer: str = Field(..., description="目标转换歌手名称")
    target_singer_gender: Optional[str] = Field(
        default=None, 
        description="目标歌手性别（男/女），用于选择合适的音色"
    )
    # 新增：可选的原歌曲文件
    original_song_file: Optional[File] = Field(
        default=None, 
        description="原歌曲音频文件（MP3/WAV），如提供将保留伴奏"
    )


class GraphOutput(BaseModel):
    """工作流输出：转换后的音频文件"""
    output_audio: File = Field(..., description="转换后的音频文件（MP3格式）")
    song_name: str = Field(..., description="歌曲名称")
    target_singer: str = Field(..., description="目标歌手名称")
    conversion_info: str = Field(..., description="转换信息摘要")
    has_accompaniment: bool = Field(..., description="是否保留伴奏")


class GlobalState(BaseModel):
    """全局状态：工作流各节点间的数据传递"""
    # 输入参数
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手名称")
    target_singer: str = Field(default="", description="目标转换歌手名称")
    target_singer_gender: Optional[str] = Field(default=None, description="目标歌手性别")
    original_song_file: Optional[File] = Field(default=None, description="原歌曲文件")
    
    # 中间状态
    song_info: Optional[dict] = Field(default=None, description="歌曲识别结果")
    lyrics: Optional[str] = Field(default=None, description="歌曲歌词")
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏音频URL")
    selected_voice: Optional[str] = Field(default=None, description="选中的TTS音色ID")
    vocal_url: Optional[str] = Field(default=None, description="生成的人声音频URL")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
    
    # 输出结果
    output_audio: Optional[File] = Field(default=None, description="转换后的音频文件")
    conversion_info: str = Field(default="", description="转换信息摘要")


class InitStateInput(BaseModel):
    """初始化状态节点输入"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手名称")
    target_singer: str = Field(default="", description="目标转换歌手名称")
    target_singer_gender: Optional[str] = Field(default="", description="目标歌手性别")
    original_song_file: Optional[File] = Field(default=None, description="原歌曲文件")


class InitStateOutput(BaseModel):
    """初始化状态节点输出"""
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手名称")
    target_singer: str = Field(default="", description="目标转换歌手名称")
    target_singer_gender: str = Field(default="", description="目标歌手性别")
    original_song_file: Optional[File] = Field(default=None, description="原歌曲文件")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")


class SongIdentifyInput(BaseModel):
    """歌曲识别节点输入"""
    song_name: str = Field(..., description="歌曲名称")
    original_singer: str = Field(..., description="原唱歌手名称")


class SongIdentifyOutput(BaseModel):
    """歌曲识别节点输出"""
    song_info: dict = Field(..., description="歌曲识别结果，包含歌名、歌手、专辑等")
    lyrics: Optional[str] = Field(default=None, description="歌曲歌词（如果有）")


class LyricsFetchInput(BaseModel):
    """歌词获取节点输入"""
    song_name: str = Field(..., description="歌曲名称")
    original_singer: str = Field(..., description="原唱歌手名称")
    song_info: dict = Field(..., description="歌曲识别结果")


class LyricsFetchOutput(BaseModel):
    """歌词获取节点输出"""
    lyrics: str = Field(..., description="歌曲完整歌词")


class AccompanimentExtractInput(BaseModel):
    """伴奏提取节点输入"""
    original_song_file: Optional[File] = Field(default=None, description="原歌曲文件")
    song_name: str = Field(default="", description="歌曲名称")
    original_singer: str = Field(default="", description="原唱歌手")


class AccompanimentExtractOutput(BaseModel):
    """伴奏提取节点输出"""
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏音频URL")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
    message: str = Field(default="", description="处理信息")


class VoiceConvertInput(BaseModel):
    """声音转换节点输入"""
    target_singer: str = Field(..., description="目标歌手名称")
    target_singer_gender: Optional[str] = Field(default=None, description="目标歌手性别")
    lyrics: str = Field(..., description="歌曲歌词")
    song_name: str = Field(..., description="歌曲名称")
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏音频URL")


class VoiceConvertOutput(BaseModel):
    """声音转换节点输出"""
    vocal_url: str = Field(..., description="生成的人声音频URL")
    selected_voice: str = Field(..., description="使用的TTS音色ID")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")


class AudioMixInput(BaseModel):
    """音频混音节点输入"""
    song_name: str = Field(default="", description="歌曲名称")
    target_singer: str = Field(default="", description="目标歌手名称")
    vocal_url: str = Field(default="", description="人声音频URL")
    accompaniment_url: Optional[str] = Field(default=None, description="伴奏音频URL")
    selected_voice: str = Field(default="", description="使用的TTS音色")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")


class AudioMixOutput(BaseModel):
    """音频混音节点输出"""
    output_audio: File = Field(..., description="转换后的音频文件")
    conversion_info: str = Field(..., description="转换信息摘要")
    has_accompaniment: bool = Field(default=False, description="是否有伴奏")
