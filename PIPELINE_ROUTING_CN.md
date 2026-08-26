# 游戏设计套件协同总线与流水线协议 (Pipeline Routing Protocol) 🌐

> 本协议定义了多 Skill 与多 AI Agent 在协同处理复杂游戏设计任务时的**决策分流树、标准数据交换契约（Data Payload Contracts）与端到端协同流转规范**。

---

## 🧭 全景协同架构 (Executive Architecture)

**Game Design Skills Suite** 由四大高度互补的设计引擎构成。当 AI Agent 接到用户的游戏设计诉求时，按照以下**标准化流水线协议**流转：

```mermaid
graph TD
    A[💡 用户原始创意 / 诉求] --> R{中枢决策路由 Router}
    
    R -->|阶段 1: 0到1 体验目标/形式元素/纸面验证| GDW[🎮 game-design-workshop 梦工厂]
    R -->|阶段 2: 核心玩具动词/复合解题/微观手感| NIN[🍄 nintendo-game-design 任天堂]
    R -->|阶段 3: 空间拓扑/RLD度量/遭遇战沙盒| LVL[🏛️ level-design-craft 关卡工坊]
    R -->|阶段 4: 113透镜靶向体检/四元组/12维平衡| AGD[🔮 art-of-game-design 透镜之书]

    GDW -->|载荷 1: 概念提案与 8 大形式元素| NIN
    NIN -->|载荷 2: 单页玩具动词与手感动力学| LVL
    LVL -->|载荷 3: 关卡 LDD 与遭遇战锯齿波形| AGD
    AGD -->|载荷 4: 外科手术体检报告与平衡矩阵| GDW
```

---

## 🔀 决策分流与触发矩阵 (Decision Dispatch Table)

| 用户诉求 / 遇到的设计痛点 | 首选进入技能 (Entry Skill) | 下游联动技能 (Downstream Skill) | 配套 CLI 工具脚本 |
| :--- | :--- | :--- | :--- |
| **从 0 到 1 构想全新游戏** | `game-design-workshop` | `nintendo-game-design` $\rightarrow$ `level-design-craft` | `prob_and_economy_sim.py` |
| **角色手感发飘/操作生硬/打击感差** | `nintendo-game-design` | `art-of-game-design` (【#44 控制感】) | `game_feel_calculator.py` |
| **战斗区域单调/变成走廊打桩** | `level-design-craft` | `art-of-game-design` (【#21 空间】) | `level_metrics_and_pacing.py` |
| **玩家疯狂迷路/需要弹窗说明书** | `level-design-craft` | `nintendo-game-design` (隐性教学) | `level_metrics_and_pacing.py` |
| **数值崩坏/存在无脑最优解/经济暴走** | `art-of-game-design` | `game-design-workshop` (反馈回路) | `lens_picker.py` & `prob_and_economy_sim.py` |
| **关卡节奏平淡/连打疲劳退游** | `level-design-craft` | `art-of-game-design` (【#38 节奏】) | `level_metrics_and_pacing.py` |

---

## 📋 标准数据交换契约 (Standard Data Payload Contracts)

为确保跨技能流转或多 Agent 协作时**零信息衰减**，必须遵循以下标准数据载荷格式：

### 契约 1：`Concept & Formal Elements Payload`（梦工厂 $\rightarrow$ 任天堂/关卡）
```yaml
payload_type: ConceptAndFormalElements
version: "1.0"
high_concept: "一句话核心概念与独特卖点"
player_experience_goals:
  - "主观核心体验（如：极致潜行心跳、触觉欢愉、宏大探索敬畏感）"
formal_elements:
  players: "单人 / 合作 / PvP"
  primary_objective: "通关地牢 / 击败 Boss / 收集撤离"
  core_rules: ["核心限制规则 1", "操作规则 2"]
  resources: ["生命值", "耐力", "代币"]
  conflict_sources: ["巡逻敌军", "动态环境机关"]
hypotheses_to_test:
  - "在纯空白场景中，钩爪摆荡机制是否具备足够的物理快感？"
```

### 契约 2：`One-Page Toy & Kinematics Payload`（任天堂 $\rightarrow$ 关卡工坊）
```yaml
payload_type: ToyAndKinematics
version: "1.0"
toy_verb: "磁力钩爪 (Magnetic Hook)"
multi_solution_matrix:
  movement: "拉拽边缘攀爬与空中摆荡"
  combat: "缴械敌人盾牌与拉拽硬直"
  puzzle: "远距离触发机关与吸附导电磁石"
kinematics_parameters:
  jump_height: 3.5
  time_to_apex: 0.38
  fall_multiplier: 1.8
  coyote_time_ms: 83.3
  input_buffer_ms: 116.6
  hitstop_light_frames: 3
  hitstop_heavy_frames: 8
```

### 契约 3：`Spatial Topology & Encounter Payload`（关卡工坊 $\rightarrow$ 透镜之书）
```yaml
payload_type: SpatialTopologyAndEncounters
version: "1.1"
topology_type: "宽线性 Hub 结构 + 魂系单向回环捷径"
metrics_standards:
  player_height: 1.8
  high_cover: 2.07
  low_cover: 0.99
  doorway_width: 1.30
  jump_kinematics:
    max_jump_height: 3.5
    safe_span_m: 4.24
    max_span_m: 5.30
    sprint_span_m: 6.89
encounter_arenas:
  - arena_id: "废弃地铁终端 A 区"
    tension_score: 85
    flanking_routes: 3
    high_ground_perches: 2
    cooldown_valley_after: "15秒安全搜刮区 (张力降至 25)"
sawtooth_pacing_sequence: [25, 60, 85, 20, 65, 95, 30]
```

### 契约 4：`Full-System Diagnostic Payload`（透镜之书 $\rightarrow$ 最终实施）
```yaml
payload_type: FullSystemAudit
version: "1.0"
active_lenses: ["#35 意义选择", "#31 心流", "#43 间接控制", "#37 隐性容错"]
elemental_tetrad_balance:
  mechanics: "能动性充沛，无支配性最优解"
  story: "玩法与世界观高度统一（玩法叙事协同）"
  aesthetics: "主导光源精准锚定，清除冗余视觉噪点"
  technology: "锁定 60fps 物理帧预算"
surgical_fixes:
  keep: ["磁力钩爪的高速惯性保留"]
  cut: ["砍掉第二关强制弹出的操作说明书"]
  tune: ["土狼时间增加 2 帧；在遭遇战 A 后强制插入 15 秒低压搜刮区"]
```

---

## 🛠️ 配套 Python 自动化工具箱

全套 Skill 均配备了零第三方依赖的 Python 计算与推演工具：

1. **`art-of-game-design/scripts/lens_picker.py`**：
   - 113 透镜病灶靶向检索（`--tag combat`）、关键词模糊查找（`--query 好奇`）、随机抽卡（`--random 3`）及 Markdown 诊断卡导出（`--export-md`）。
2. **`nintendo-game-design/scripts/game_feel_calculator.py`**：
   - 马力欧跳跃非对称重力动力学反解器（输入高度/时间 $\rightarrow$ 初速度/上升重力/下落重力）、毫秒/帧数换算与 Unity C# / Godot GDScript 物理代码生成器（`--export-code unity`）。
3. **`game-design-workshop/scripts/prob_and_economy_sim.py`**：
   - 蒙特卡洛掷骰期望模拟（`--dice "2d6+2 vs 1d12"`）与虚拟经济水龙头/沉没口多回合推演与通胀/死锁检测（`--economy-sim`）。
4. **`level-design-craft/scripts/level_metrics_and_pacing.py`**：
   - 多品类度量衡预设（`--preset fps_3a / souls_arpg / metroidvania_2d / tactical_cqb`）、跳跃抛物线轨迹与安全平台间距求解（`--jump_arc`）、转角盲区反应视距检测（`--reaction_check`）、遭遇战锯齿心流波形图与疲劳预警（`--pacing_curve`），以及 Unity C# Gizmo / 契约 YAML 导出（`--export_code unity --export_yaml`）。

---

## 🔬 自动化测试运行
运行全套自动化测试套件：
```bash
python tests/test_skills_scripts.py
```
