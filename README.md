# 抖音视频剪辑.skill
将一段长访谈、播客、演讲或圆桌对话，批量处理成适合抖音发布的优质短视频。

本项目为追求**先量产、后精修**的内容创作者，封装了一套实用的基础工作流：
- 对长视频进行自动字幕转录
- 挖掘适合做成短视频的高光片段
- 批量导出候选剪辑片段
- 封装为标准 `1080×1920` 竖版视频
- 标题字幕避开抖音顶部UI和人物主体区域

---

## 项目背景
市面上大多数长视频转短视频工具都言过其实。本项目采用更务实的思路：
- 保持流水线简洁可用
- 让成片便于批量审阅
- 面向可重复的规模化生产做优化
- 保留后续精修、加字幕、做钩子、设计封面的空间

尤其适合：想把一条长视频快速拆成多条可发布短视频，又不想从零搭建完整剪辑系统的场景。

---

## 功能亮点
- 基于 `faster-whisper` 转录，输出结构化JSON字幕
- 通过启发式规则对信息密度高的片段进行打分排序
- 基于 `ffmpeg` 实现批量剪辑
- 适配抖音风格的竖版成片封装
- 中文标题字幕采用更安全的屏幕位置
- 提供兼容 Codex 的 `SKILL.md`，可直接作为可复用技能使用

---

## 成片风格
竖版渲染已按发布标准调好参数：
- 输出尺寸：`1080×1920` 竖屏
- 全屏模糊背景
- 主视频居中保留原始画面
- 中文标题区块避开抖音顶部UI区域
- 标题贴近视频主体，引导性更强
- 默认不硬嵌字幕

---

## 项目结构
```text
douyin-video-pipeline/
├── SKILL.md            # 技能说明（Codex 用）
├── README.md           # 项目说明
├── LICENSE             # 开源协议
├── pyproject.toml      # 项目元信息
├── requirements.txt    # 依赖清单
├── .gitignore          # Git 忽略文件
├── agents/
│   └── openai.yaml     # Agent 配置
├── examples/
│   └── curated_clips.example.json  # 剪辑片段示例
└── scripts/
    ├── run_pipeline.py            # 主流水线入口
    ├── transcribe_video.py         # 视频转录
    ├── suggest_clips.py           # 片段推荐
    ├── export_clips.py            # 片段导出
    └── render_optimized_shorts.py # 竖版成片渲染
```

---

## 快速开始

### 1. 安装依赖
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. 运行基础流水线
```powershell
python .\scripts\run_pipeline.py "D:\videos\long-video.mp4" --project-dir ".\demo-output"
```

会生成：
- `demo-output\transcript.json`：字幕文件
- `demo-output\clip_suggestions.json`：片段推荐
- `demo-output\clips\`：原始片段文件夹

### 3. 人工筛选优质片段
参考 `examples/curated_clips.example.json` 的格式，将推荐片段整理成 `curated_clips.json`。

每条剪辑需包含：
- `label`：标签
- `start`：开始时间
- `end`：结束时间
- `duration`：时长
- `headline`：主标题
- `subheadline`：副标题

### 4. 渲染最终竖版成片
```powershell
python .\scripts\render_optimized_shorts.py "D:\videos\long-video.mp4" ".\demo-output\transcript.json" ".\demo-output\curated_clips.json" --output-dir ".\demo-output\optimized_shorts"
```

如需硬嵌字幕：
```powershell
python .\scripts\render_optimized_shorts.py "D:\videos\long-video.mp4" ".\demo-output\transcript.json" ".\demo-output\curated_clips.json" --output-dir ".\demo-output\optimized_shorts" --with-subtitles
```

---

## 脚本说明
### `scripts/run_pipeline.py`
单命令完成：转录 → 片段推荐 → 原始片段导出全流程。

### `scripts/transcribe_video.py`
使用 `faster-whisper` 生成带时间轴的JSON字幕，包含段落与单词级时间戳。

### `scripts/suggest_clips.py`
根据关键词密度、语速、时长适配度等规则对片段进行打分。

### `scripts/export_clips.py`
将高分推荐片段批量剪切成独立视频。

### `scripts/render_optimized_shorts.py`
渲染竖版成片，支持标题叠加与可选硬字幕。

---

## 典型使用场景
- 把90分钟访谈剪成 10～20 条短视频
- 将创始人播客拆成主题化社交短内容
- 把直播录播处理成可直接发布的初版素材
- 围绕嘉宾对话搭建轻量化内容生产流水线

---

## 作为 Codex 技能使用
本项目可直接作为 Codex 技能使用：
1. 将整个文件夹复制到你的 Codex 技能目录
2. 保留文件夹名：`douyin-video-pipeline`
3. 需要将本地长视频拆成多条短视频时直接调用

技能入口与使用说明见 `SKILL.md`。

---

## 局限性
- 片段打分基于启发式规则，不具备语义理解能力
- 标题文案仍需人工判断优化
- 不包含人脸追踪与智能重新构图
- 默认字体面向Windows系统
- 多语言与中文语音识别效果取决于模型与音源质量

---

## 后续规划思路
- 结合话题切换与爆款钩子检测优化片段打分
- 自动生成中文标题建议
- 智能封面生成
- 基于人脸的智能画面裁剪
- 自动生成标题、标签、首评发布包

---

## 开源协议
MIT 协议
