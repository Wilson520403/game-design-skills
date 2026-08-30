# 游戏设计全景导师技能套件 (Game Design Skills Suite) 🎮✨

> 基于世界顶级游戏设计经典著作、3A 工业化关卡设计规范与任天堂传奇设计哲学构建的 **AI Agent 游戏设计导师套件与量化工具库**。专为独立开发者、系统/关卡策划及创意团队量身定制。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills Suite](https://img.shields.io/badge/Skills-5%20Integrated-blueviolet.svg)](#-五大核心技能概览)
[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/Wilson520403/game-design-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/Wilson520403/game-design-skills/actions/workflows/tests.yml)
[![Pipeline Protocol](https://img.shields.io/badge/Pipeline-Routing%20Contract-orange.svg)](PIPELINE_ROUTING_CN.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/Wilson520403/game-design-skills/pulls)

[English](README.md) | 简体中文

---

## 🌟 为什么需要本技能套件？

游戏设计是一门融合了**艺术直觉**与**严密工程**的复杂学科。本套件将游戏设计的四大基石与全景协同中枢转化为结构化、可执行的 AI 协同设计能力与零强制第三方依赖的 Python 定量工具链。

> 本套件定位为**原型设计与决策辅助工具**。数值预设、诊断阈值、GDD 输出和引擎代码片段必须在目标项目中校准，并通过原型与玩家测试验证。参见 [来源与校准规范](SOURCE_PROVENANCE.md)。

```mermaid
graph TD
    A[💡 灵感发散与体验目标] --> O[🎮 全景协同中枢 Master Orchestrator<br/>流水线调度 · 圆桌会诊 · 多Agent协作]
    O --> B[🎮 游戏设计梦工厂<br/>以玩为中心流程 & 纸面/经济模拟]
    B -->|8大形式元素与灰模极简原型| C[🔮 透镜之书<br/>113 透镜诊断 & 智能抽卡 CLI]
    C -->|四元组平衡与 113+ 透镜靶向体检| D[🍄 任天堂设计哲学<br/>微观玩具感 & 手感动力学计算器]
    D -->|起承转合与 Game Feel 调校| E[🏛️ 关卡设计大师<br/>空间拓扑、RLD 度量 & 锯齿心流]
    E -->|建筑学视线引导与非线性潜行竞技场| F[✅ 经过契约检查、仍需原型与玩家测试验证的设计草案]
```

👉 **[查阅完整的端到端协同流水线协议与数据契约 (PIPELINE_ROUTING_CN.md)](PIPELINE_ROUTING_CN.md)**

---

## 🚀 5 分钟极速上手

无需安装任何第三方依赖，一键体验核心计算与设计诊断工具：

```bash
# 1. 启动终端交互式设计病灶问诊向导（10 大痛点秒级匹配透镜组合）
python game_design_suite.py triage

# 2. 先绘制跳跃轨迹，再生成 Unity 起始控制器
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --render-ascii
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --export-code unity > MarioKinematicsController.cs

# 3. 运行跨技能全流程自动化设计推演，导出完整 Markdown 策划方案
python game_design_suite.py pipeline --concept "磁力钩爪废墟探险" --verb "磁力钩爪" --preset souls_arpg --export-md
```

---

## 📦 五大核心技能概览

| 技能目录 | 奠基著作 / 工业界源流 | 核心能力与解决的问题 | 配套 Python 工具脚本 |
| :--- | :--- | :--- | :--- |
| [**/game-design-orchestrator**](./game-design-orchestrator) | 顶级游戏总制作人 / 主策划总监方法论 | **全景协同中枢**：0到1全景流水线调度、四大流派导师圆桌联合会诊（Keep/Cut/Tune 清单）、多 Subagent 并行协作与数据载荷合成。 | `game_design_suite.py` |
| [**/game-design-workshop**](./game-design-workshop) | Tracy Fullerton《游戏设计梦工厂》 | 从 0 到 1 体验目标确立、8 大形式元素与 4 大戏剧元素定义、纸面原型极速验证、5 阶段盲测方案设计、核心 GDD 规范编写。 | `scripts/prob_and_economy_sim.py` |
| [**/art-of-game-design**](./art-of-game-design) | Jesse Schell《游戏设计的艺术：透镜之书》 | 元素四元组（机制/故事/美学/技术）平衡、113+ 全景透镜多维靶向问诊、12 维游戏平衡调校、间接心理控制艺术。 | `scripts/lens_picker.py` |
| [**/nintendo-game-design**](./nintendo-game-design) | 宫本茂、横井军平、岩田聪、樱井政博任天堂哲学 | “枯竭技术的水平思考”、一个动词解决多个问题、林田宏一“起承转合”4步关卡法、藤林秀麿“三角法则”箱庭探索、Game Feel 毫秒级微调。 | `scripts/game_feel_calculator.py` |
| [**/level-design-craft**](./level-design-craft) | Totten、Kremers、Valve、育碧、顽皮狗、Arkane | 建筑学空间类型学、育碧理性关卡设计（RLD）度量衡、顽皮狗宽线性遭遇战沙盒、Valve 潜意识光影引导、Arkane 瑞士奶酪非线性拓扑。 | `scripts/level_metrics_and_pacing.py` |

---

## 🛠️ 统一中枢调度器与配套自动化工具箱

四大专业 Skill 共用 **`game_design_skills_suite/`** Python 运行时；根目录的 **`game_design_suite.py`** 与 **`game_design_contracts.py`** 保留为兼容入口。契约解析不再因是否安装 PyYAML 而改变；JSON/YAML 重复键、非有限数值、字段类型、跨字段动力学关系与消费端 payload 类型都会被严格校验：

### 1. 统一中枢调度与 Unix 管道流转 (Master CLI & Piping)
```bash
# 统一运行跨技能全景流水线推演并生成 Markdown 报告
python game_design_suite.py pipeline --concept "磁力钩爪废墟探险" --verb "磁力钩爪" --preset souls_arpg

# 管道式数据流转：手感动力学计算 -> 直接输入关卡工坊求解安全跳跃平台间距
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --export-yaml | python game_design_suite.py metrics --from-payload -

# 快速启动透镜病灶问诊向导
python game_design_suite.py triage
```

### 2. 各专业子工具调用示例
```bash
# 1. 透镜之书：按标签检索 113 透镜或随机抽卡
python art-of-game-design/scripts/lens_picker.py --tag combat --export-md
python art-of-game-design/scripts/lens_picker.py --random 3

# 2. 任天堂手感：马力欧跳跃动力学反解器与 Unity/Godot/Unreal 代码生成
python nintendo-game-design/scripts/game_feel_calculator.py --height 3.5 --apex-time 0.38 --fall-multiplier 1.8 --export-code unity

# 3. 梦工厂：蒙特卡洛掷骰期望模拟与虚拟经济水龙头/沉没口多回合推演
python game-design-workshop/scripts/prob_and_economy_sim.py --dice "2d6+2 vs 1d12"
python game-design-workshop/scripts/prob_and_economy_sim.py --economy-sim --initial 100 --source 20 --growth 0.05 --sink 18

# 4. 关卡工坊：RLD 白盒度量估算与锯齿心流张力疲劳诊断
python level-design-craft/scripts/level_metrics_and_pacing.py --preset souls_arpg --jump-arc
python level-design-craft/scripts/level_metrics_and_pacing.py --pacing-curve "25,60,85,20,65,95,30"

# 5. 导出可往返的经济模拟配置，而不是丢失参数的默认概念载荷
python game_design_suite.py economy --initial 500 --source 10 --rounds 50 --export-yaml
```

### 🔬 运行确定性单元测试与 CLI 集成测试套件
```bash
python tests/test_skills_scripts.py
```

---

## ⚡ 安装指引

### 方式一：AI 提示词一键安装（推荐）

将以下提示词直接发送给你的 AI Agent（Claude Code、Gemini CLI、Cursor、Windsurf 等）：

```text
请克隆 https://github.com/Wilson520403/game-design-skills.git，将五个技能目录安装到我的全局 skills 目录，并把 `game_design_skills_suite/` 共享运行时目录以及 game_design_suite.py、game_design_contracts.py 兼容入口复制到这些技能目录的同级位置。
```

### 方式二：多平台手动命令行安装

#### 各平台与 Agent 推荐安装路径

| AI Agent / 客户端环境 | 推荐 Skills 存放目录 |
| :--- | :--- |
| **Google Antigravity / Gemini CLI** | `~/.gemini/config/skills/` 或 `%USERPROFILE%\.gemini\config\skills\` |
| **Claude Code** | `~/.claude/skills/` 或 `~/.config/skills/` |
| **Cursor / Windsurf / Codex / Trae** | 直接复制到项目根目录 `<project>/skills/` |

#### Linux / macOS (Bash / Zsh)
```bash
# 1. 克隆到临时目录
git clone https://github.com/Wilson520403/game-design-skills.git temp-skills

# 2. 复制 5 个技能目录与共享运行时到目标目录
mkdir -p ~/.config/skills
cp -r temp-skills/game-design-orchestrator ~/.config/skills/
cp -r temp-skills/game-design-workshop ~/.config/skills/
cp -r temp-skills/art-of-game-design ~/.config/skills/
cp -r temp-skills/nintendo-game-design ~/.config/skills/
cp -r temp-skills/level-design-craft ~/.config/skills/
cp -r temp-skills/game_design_skills_suite ~/.config/skills/
cp temp-skills/game_design_suite.py ~/.config/skills/
cp temp-skills/game_design_contracts.py ~/.config/skills/

# 3. 清理临时目录
rm -rf temp-skills
```

#### Windows (PowerShell)
```powershell
# 1. 克隆到临时目录
git clone https://github.com/Wilson520403/game-design-skills.git temp-skills

# 2. 复制 5 个技能目录与共享运行时到目标路径
$targetDir = "$HOME\.config\skills"
New-Item -ItemType Directory -Force -Path $targetDir
Copy-Item -Recurse -Force temp-skills\game-design-orchestrator $targetDir\
Copy-Item -Recurse -Force temp-skills\game-design-workshop $targetDir\
Copy-Item -Recurse -Force temp-skills\art-of-game-design $targetDir\
Copy-Item -Recurse -Force temp-skills\nintendo-game-design $targetDir\
Copy-Item -Recurse -Force temp-skills\level-design-craft $targetDir\
Copy-Item -Recurse -Force temp-skills\game_design_skills_suite $targetDir\
Copy-Item -Force temp-skills\game_design_suite.py $targetDir\
Copy-Item -Force temp-skills\game_design_contracts.py $targetDir\

# 3. 清理临时目录
Remove-Item -Recurse -Force temp-skills
```

### 方式三：仅安装 Python CLI

如果只需要量化工具而不需要 AI Skill 文档，可在仓库根目录安装标准 Python 包：

```bash
python -m pip install .
game-design-suite --help
```

---

## 🎯 跨技能协同提问范例

你可以通过自然语言提示词，将四大框架的威力组合打出“组合拳”：

### 范例 1：从 0 到 1 核心机制构思与发散
> *"我正在设计一款手语节奏探索游戏。首先使用 **Game Design Workshop** 确立玩家体验目标和 8 大形式元素；然后用 **Nintendo Game Design** 的‘水平思考’和‘一个点子解决多重问题’，设计一个手势动作如何同时兼顾移动、战斗和环境解谜。"*

### 范例 2：战斗缺乏策略 / 支配性最优解排查
> *"玩家测试反馈大家都在无脑连点同一个重击按键。请使用 **The Art of Game Design** 的【#35 意义选择透镜】和【#26 技巧透镜】诊断根因，并借助 **Nintendo Game Design** 的【风险与回报】与【判定盒双标】提出 3 个外科手术式调整方案。"*

### 范例 3：直觉化关卡教学与起承转合
> *"我们正在做水下神庙的机关解谜关卡。请使用 **林田宏一的‘起承转合’4步关卡法** 编排本关的机制引入与反转，并参考 **《超级马力欧兄弟 1-1》隐性教学法** 设计去文字化的直觉引导。"*

### 范例 4：全流程 3D 遭遇战竞技场与微观手感打磨
> *"设计一个废弃地铁站遭遇战。先用 **Level Design Craft** 的 RLD 尺寸度量和顽皮狗宽线性结构规划高地侦察点与潜行重置回路；接着用 **The Art of Game Design** 的【#38 节奏透镜】编排锯齿战斗波次与释放区；最后用 **Nintendo Game Design** 的打击感六要素（卡肉顿挫、定向震动、音频分层）调优命中手感。"*

---

## 📂 仓库完整目录架构

```
game-design-skills/
├── README.md                                 # 英文顶级说明文档
├── README_CN.md                              # 中文顶级说明文档
├── PIPELINE_ROUTING.md                       # 英文端到端协同总线与数据契约
├── PIPELINE_ROUTING_CN.md                    # 中文端到端协同总线与数据契约
├── LICENSE                                   # MIT 开源协议
├── game_design_suite.py                      # 🌐 统一中枢调度器与全流程流水线执行引擎
├── game_design_contracts.py                  # 共享契约兼容入口
├── game_design_skills_suite/                 # 可安装、可复用的共享 Python 运行时
│   ├── cli.py                                # 统一 CLI 与七个子命令处理器
│   ├── contracts.py                          # 确定性 YAML/严格 JSON 与领域校验
│   ├── game_feel_calculator.py
│   ├── level_metrics_and_pacing.py
│   ├── prob_and_economy_sim.py
│   ├── lens_picker.py
│   └── data/lenses-data.json
├── pyproject.toml                            # Python 3.8+ 工程元数据
├── .github/workflows/tests.yml               # 跨版本持续集成
│
├── tests/                                    # 自动化测试套件
│   └── test_skills_scripts.py                # 单元、契约往返与 CLI 集成测试
│
├── game-design-orchestrator/                 # 技能 0: 游戏设计全景协同中枢 (Master)
│   ├── SKILL.md                              # 技能主提示词与全景协同工作流
│   ├── README.md                             # 英文说明
│   ├── README_CN.md                          # 中文说明
│   └── references/                           # 3 篇核心协同参考手册
│       ├── orchestration-protocol.md         # 全景协同总线协议与数据契约
│       ├── subagent-swarm-guide.md           # 多 Agent 角色卡与调度指南
│       └── master-templates.md               # 生产导向 GDD 草案与体检交付模版
│
├── game-design-workshop/                     # 技能 1: 游戏设计梦工厂
│   ├── SKILL.md                              # 技能主提示词与双模式工作流
│   ├── README.md                             # 英文说明
│   ├── README_CN.md                          # 中文说明
│   ├── scripts/                              # 配套 Python 量化工具
│   │   └── prob_and_economy_sim.py           # 掷骰期望与经济推演模拟器
│   └── references/                           # 6 篇深度核心参考手册
│
├── art-of-game-design/                       # 技能 2: 游戏设计的艺术（透镜之书）
│   ├── SKILL.md                              # 技能主提示词与三模式工作流
│   ├── README.md                             # 英文说明
│   ├── README_CN.md                          # 中文说明
│   ├── scripts/                              # 配套 Python 量化工具
│   │   └── lens_picker.py                    # 113 全景透镜智能检索与抽卡工具
│   └── references/                           # 5 篇深度核心参考手册
│
├── nintendo-game-design/                     # 技能 3: 任天堂游戏设计
│   ├── SKILL.md                              # 技能主提示词与三模式工作流
│   ├── README.md                             # 英文说明
│   ├── README_CN.md                          # 中文说明
│   ├── scripts/                              # 配套 Python 量化工具
│   │   └── game_feel_calculator.py           # 马力欧动力学反解与代码生成器
│   └── references/                           # 6 篇深度核心参考手册
│
└── level-design-craft/                       # 技能 4: 关卡设计大师
    ├── SKILL.md                              # 技能主提示词与三模式工作流
    ├── README.md                             # 英文说明
    ├── README_CN.md                          # 中文说明
    ├── scripts/                              # 配套 Python 量化工具
    │   └── level_metrics_and_pacing.py       # RLD 度量推导与锯齿心流诊断器
    └── references/                           # 6 篇深度核心参考手册
```

---

## 📜 参考文献与致谢

- **Tracy Fullerton**, *Game Design Workshop: A Playcentric Approach to Creating Innovative Games* (4th Edition), CRC Press.
- **Jesse Schell**, *The Art of Game Design: A Book of Lenses* (3rd Edition), CRC Press.
- **宫本茂、横井军平、岩田聪、樱井政博、藤林秀麿、林田宏一** — *任天堂游戏设计哲学与 GDC 演讲实录*.
- **Christopher W. Totten**, *An Architectural Approach to Level Design* (2nd Edition), CRC Press.
- **Rudolf Kremers**, *Level Design: Concept, Theory, and Practice*, A K Peters/CRC Press.
- **Valve, Ubisoft, Naughty Dog, Arkane Studios, FromSoftware** — *大厂工业化关卡设计方法论与 GDC 刊物*.

---

## 📄 开源许可证

本项目采用 [MIT License](LICENSE) 开源许可证。欢迎提交 Pull Request、 Issue 与灵感建议！
