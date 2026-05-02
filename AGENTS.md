# 音乐声音转换工作流

## 项目概述

- **名称**: 音乐声音转换工作流
- **功能**: 将指定歌曲的声音风格转换为目标歌手的声音特征，并输出MP3音频文件

## 工作流程

```
输入(歌名/演唱者/目标歌手) 
    ↓
歌曲识别 → 获取歌曲信息和歌词
    ↓
歌词获取 → 获取完整歌词
    ↓
声音转换 → 使用TTS和目标歌手音色生成歌曲
    ↓
音频输出 → 上传到对象存储并输出结果
```

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| init_state | `graphs/graph.py` | task | 初始化全局状态 | - |
| song_identify | `graphs/nodes/song_identify_node.py` | agent | 识别歌曲并返回歌曲信息 | `config/song_identify_llm_cfg.json` |
| lyrics_fetch | `graphs/nodes/lyrics_fetch_node.py` | agent | 获取歌曲完整歌词 | `config/lyrics_fetch_llm_cfg.json` |
| voice_convert | `graphs/nodes/voice_convert_node.py` | agent | 使用TTS转换声音风格 | `config/voice_select_llm_cfg.json` |
| audio_output | `graphs/nodes/audio_output_node.py` | task | 上传音频并输出结果 | - |

**类型说明**: task(任务节点) / agent(大模型)

## 输入参数

| 参数名 | 类型 | 必填 | 描述 |
|-------|------|------|------|
| song_name | string | 是 | 歌曲名称 |
| original_singer | string | 是 | 原唱歌手名称 |
| target_singer | string | 是 | 目标转换歌手名称 |
| target_singer_gender | string | 否 | 目标歌手性别（男/女） |

## 输出结果

| 参数名 | 类型 | 描述 |
|-------|------|------|
| output_audio | File | 转换后的音频文件（MP3格式） |
| song_name | string | 歌曲名称 |
| target_singer | string | 目标歌手名称 |
| conversion_info | string | 转换信息摘要 |

## 技能使用

- 节点`song_identify`使用大语言模型识别歌曲信息
- 节点`lyrics_fetch`使用大语言模型获取歌词
- 节点`voice_convert`使用大语言模型选择音色 + 语音合成(TTS)
- 节点`audio_output`使用对象存储上传音频文件

## 目录结构

```
/app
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
│   │       └── audio_output_node.py
│   └── utils/               # 工具函数
│       └── llm/
│           └── llm_client.py
├── assets/                  # 资源目录
└── pyproject.toml           # 项目配置
```
