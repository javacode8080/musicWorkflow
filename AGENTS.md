# 项目概述

- **名称**: 音乐声音转换工作流
- **功能**: 基于歌手信息匹配与音色转换的音乐声音转化，支持伴奏保留与人声转换

## 功能说明

本工作流实现基于音色对比的声音转换功能：
1. 接收原歌曲音频和目标歌手声音样本
2. 提取原歌曲的伴奏
3. 分析目标歌手的音色特征
4. 使用TTS技术生成具有目标音色的歌曲
5. 将转换后的人声与伴奏混合，输出完整歌曲

### 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| init_state | `graph.py` | task | 初始化工作流状态 | - |
| accompaniment_extract | `nodes/accompaniment_extract_node.py` | task | 提取原歌曲伴奏 | config/lyrics_fetch_llm_cfg.json |
| voice_feature_extract | `nodes/voice_feature_node.py` | agent | 分析目标歌手音色特征 | config/voice_feature_llm_cfg.json |
| voice_convert | `nodes/voice_convert_node.py` | task | TTS生成目标音色人声 | - |
| audio_mix | `nodes/audio_mix_node.py` | task | 混音并上传最终音频 | - |

**类型说明**: task(任务节点) / agent(大模型节点)

## 输入参数

```json
{
  "song_name": "歌曲名称",
  "original_singer": "原唱歌手",
  "target_singer": "目标歌手",
  "target_singer_gender": "目标歌手性别(可选)",
  "original_audio": "原歌曲音频文件(File类型，可选)",
  "target_voice_sample": "目标歌手声音样本(File类型，可选)"
}
```

## 输出结果

```json
{
  "output_audio": {
    "url": "音频URL",
    "file_type": "audio"
  },
  "song_name": "歌曲名称",
  "target_singer": "目标歌手",
  "conversion_info": "转换信息",
  "has_accompaniment": true/false
}
```

## 工作流结构

```
输入参数
    ↓
┌─────────────────────────────────┐
│         init_state               │  初始化状态
└─────────────────────────────────┘
    ↓                   ↓
┌───────────────────┐  ┌─────────────────────────┐
│ accompaniment_extract │  │ voice_feature_extract │
│    提取伴奏和歌词    │  │   分析目标歌手音色特征   │
└───────────────────┘  └─────────────────────────┘
         ↓                     ↓
         └──────────┬──────────┘
                    ↓
         ┌───────────────────┐
         │   voice_convert    │  TTS生成目标音色人声
         └───────────────────┘
                    ↓
         ┌───────────────────┐
         │    audio_mix      │  混音并输出
         └───────────────────┘
                    ↓
               最终音频输出
```

## 音色列表

TTS支持以下音色：

| 音色ID | 描述 | 适用性别 |
|-------|------|---------|
| zh_female_xiaoyang | 女声-小雅 | 女 |
| zh_female_xiangxiang | 女声-萧萧 | 女 |
| zh_female_xiaohe_uranus_bigtts | 女声-小禾天王星 | 女 |
| zh_female_yuer | 女声-悦儿 | 女 |
| zh_male_shaun | 男声-沈诺 | 男 |
| zh_male_tianjun | 男声-天军 | 男 |
| zh_male_baoman | 男声-暴漫 | 男 |

## 配置文件

- `config/lyrics_fetch_llm_cfg.json`: 歌词获取配置
- `config/voice_feature_llm_cfg.json`: 音色特征分析配置

## 工具使用

- 节点`accompaniment_extract`使用技能：大语言模型
- 节点`voice_feature_extract`使用技能：大语言模型, 语音识别
- 节点`audio_mix`使用技能：对象存储
