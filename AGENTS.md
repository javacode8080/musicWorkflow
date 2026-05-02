# 音乐声音转换工作流

## 项目概述

- **名称**: 音乐声音转换工作流
- **功能**: 将指定歌曲的声音风格转换为目标歌手的声音特征，支持保留原曲伴奏并输出MP3音频文件

## 工作流程

```
输入(歌名/演唱者/目标歌手/原歌曲文件) 
    ↓
歌曲识别 → 获取歌曲信息和歌词
    ↓
歌词获取 → 获取完整歌词
    ↓
伴奏提取(可选) → 如果提供了原歌曲文件，提取伴奏
    ↓
声音转换 → 使用TTS和目标歌手音色生成人声音频
    ↓
音频混音 → 将转换后的人声与伴奏混合
    ↓
输出 → 上传到对象存储并输出结果
```

**注意**: 
- 如果提供了 `original_song_file`（原歌曲文件），工作流会提取伴奏并与转换后的人声混合
- 如果未提供原歌曲文件，则生成纯人声版本

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| init_state | `graphs/graph.py` | task | 初始化全局状态 | - |
| song_identify | `graphs/nodes/song_identify_node.py` | agent | 识别歌曲并返回歌曲信息 | `config/song_identify_llm_cfg.json` |
| lyrics_fetch | `graphs/nodes/lyrics_fetch_node.py` | agent | 获取歌曲完整歌词 | `config/lyrics_fetch_llm_cfg.json` |
| voice_convert | `graphs/nodes/voice_convert_node.py` | agent | 使用TTS转换声音风格 | `config/voice_select_llm_cfg.json` |
| accompaniment_extract | `graphs/nodes/accompaniment_extract_node.py` | task | 从原歌曲中提取伴奏 | - |
| audio_mix | `graphs/nodes/audio_mix_node.py` | task | 混音处理（人声+伴奏） | - |

**类型说明**: task(任务节点) / agent(大模型)

## 输入参数

| 参数名 | 类型 | 必填 | 描述 |
|-------|------|------|------|
| song_name | string | 是 | 歌曲名称 |
| original_singer | string | 是 | 原唱歌手名称 |
| target_singer | string | 是 | 目标转换歌手名称 |
| target_singer_gender | string | 否 | 目标歌手性别（男/女） |
| original_song_file | File | 否 | 原歌曲文件（支持mp3/wav/m4a格式），用于提取伴奏 |

## 输出结果

| 参数名 | 类型 | 描述 |
|-------|------|------|
| output_audio | File | 转换后的音频文件（MP3格式） |
| song_name | string | 歌曲名称 |
| target_singer | string | 目标歌手名称 |
| conversion_info | string | 转换信息摘要 |
| has_accompaniment | boolean | 是否有伴奏 |

## 技能使用

- 节点`song_identify`使用大语言模型识别歌曲信息
- 节点`lyrics_fetch`使用大语言模型获取歌词
- 节点`voice_convert`使用大语言模型选择音色 + 语音合成(TTS)
- 节点`audio_mix`使用音频处理库(pydub)进行混音
- 音频文件使用对象存储上传

## 目录结构

```
/workspace/projects
├── config/                    # LLM配置文件
│   ├── song_identify_llm_cfg.json
│   ├── lyrics_fetch_llm_cfg.json
│   └── voice_select_llm_cfg.json
├── src/
│   ├── graphs/               # 工作流代码
│   │   ├── state.py         # 状态定义
│   │   ├── graph.py         # 主图编排
│   │   └── nodes/           # 节点定义
│   │       ├── song_identify_node.py
│   │       ├── lyrics_fetch_node.py
│   │       ├── voice_convert_node.py
│   │       ├── accompaniment_extract_node.py
│   │       └── audio_mix_node.py
│   └── utils/               # 工具函数
│       ├── file/
│       │   └── file.py     # 文件处理工具
│       └── llm/
│           └── llm_client.py
├── assets/                  # 资源目录
└── pyproject.toml           # 项目配置
```

## 使用示例

### 1. 纯人声版本（不保留伴奏）
```json
{
    "song_name": "夜曲",
    "original_singer": "周杰伦",
    "target_singer": "邓紫棋",
    "target_singer_gender": "女"
}
```

### 2. 带伴奏版本（保留原曲伴奏）
```json
{
    "song_name": "夜曲",
    "original_singer": "周杰伦",
    "target_singer": "邓紫棋",
    "target_singer_gender": "女",
    "original_song_file": {
        "url": "https://example.com/original_song.mp3",
        "file_type": "audio"
    }
}
```
