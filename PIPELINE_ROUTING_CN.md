# 游戏设计套件协同总线与流水线协议 (Pipeline Routing Protocol) 🌐

> 本协议定义了多 Skill 与多 AI Agent 在协同处理复杂游戏设计任务时的**决策分流树、标准数据交换契约（Data Payload Contracts）与端到端协同流转规范**。由 **`game-design-orchestrator`** 统一驱动与管理。

---

## 🧭 全景协同架构 (Executive Architecture)

**Game Design Skills Suite** 由 **`game-design-orchestrator`** 统领四大专业设计引擎。当 AI Agent 接到用户的游戏设计诉求时，按照以下**标准化流水线协议**流转：

```mermaid
graph TD
    A[💡 用户原始创意 / 诉求 / 病灶] --> Orch[🎮 game-design-orchestrator 协同总中枢]
    Orch --> R{中枢决策路由 Router}
    
    R -->|阶段 1: 0到1 体验目标/形式元素/纸面验证| GDW[🎮 game-design-workshop 梦工厂]
    R -->|阶段 2: 核心玩具动词/复合解题/微观手感| NIN[🍄 nintendo-game-design 任天堂]
    R -->|阶段 3: 空间拓扑/RLD度量/遭遇战沙盒| LVL[🏛️ level-design-craft 关卡工坊]
    R -->|阶段 4: 113透镜靶向体检/四元组/12维平衡| AGD[🔮 art-of-game-design 透镜之书]

    GDW -->|载荷 1: 概念提案与 8 大形式元素| NIN
    NIN -->|载荷 2: 单页玩具动词与手感动力学| LVL
    LVL -->|载荷 3: 关卡 LDD 与遭遇战锯齿波形| AGD
    AGD -->|载荷 4: 外科手术体检报告与平衡矩阵| Orch
    Orch --> Out[✅ 可进入原型验证的 GDD 草案 / 外科体检报告]
```

---

## 🔀 决策分流与触发矩阵 (Decision Dispatch Table)

| 用户诉求 / 遇到的设计痛点 | 首选进入技能 (Entry Skill) | 下游联动技能 (Downstream Skill) | 配套 CLI 工具脚本 |
| :--- | :--- | :--- | :--- |
| **全流程从 0 到 1 打造新游戏** | `game-design-orchestrator` | `梦工厂` $\rightarrow$ `任天堂` $\rightarrow$ `关卡` $\rightarrow$ `透镜` | `game_design_suite.py pipeline` |
| **跨领域疑难杂症多维体检** | `game-design-orchestrator` | 四大导师圆桌交叉会诊 (Keep/Cut/Tune) | `game_design_suite.py triage` |
| **从 0 到 1 体验目标与形式规则** | `game-design-workshop` | `nintendo-game-design` $\rightarrow$ `level-design-craft` | `game_design_suite.py pipeline` |
| **角色手感发飘/操作生硬/打击感差** | `nintendo-game-design` | `art-of-game-design` (【#44 控制感】) | `game_design_suite.py feel` |
| **战斗区域单调/变成走廊打桩** | `level-design-craft` | `art-of-game-design` (【#21 空间】) | `game_design_suite.py metrics` |
| **玩家疯狂迷路/需要弹窗说明书** | `level-design-craft` | `nintendo-game-design` (隐性教学) | `game_design_suite.py metrics` |
| **数值崩坏/存在无脑最优解/经济暴走** | `art-of-game-design` | `game-design-workshop` (反馈回路) | `game_design_suite.py economy` & `lens` |
| **关卡节奏平淡/连打疲劳退游** | `level-design-craft` | `art-of-game-design` (【#38 节奏】) | `game_design_suite.py metrics` |

---

## 🎯 核心设计架构三大统一规范 (Unified Architectural Standards)

### 规范 1：隐性引导三层架构 (3-Tier Invisible Guidance Architecture)
杜绝强制弹出操作说明书。多 Skill 在处理“如何让玩家无师自通”时严格遵循以下三层分工：

```mermaid
graph TD
    T3[🧠 第 3 层: 认知心智与决策控制 - Art of Game Design<br/>间接控制 6 大手段 / 心理投影效应 / 内生动机驱动 / 注意力管理] --> T2
    T2[🏛️ 第 2 层: 空间动线与环境画框 - Level Design Craft<br/>Valve 三灯原则 / 几何箭头构图 / 三级地标引力 / 可见不可达回环] --> T1
    T1[🎮 第 1 层: 操作与动作 Affordance - Nintendo Game Design<br/>单个物理动词直觉 / 马力欧 1-1 安全沙盒试错 / 诱导性金币抛物线 / 隐性容错]
```

| 引导层次 | 主导 Skill | 核心关注点 | 经典设计手法 |
| :--- | :--- | :--- | :--- |
| **第 1 层：操作与动作 Affordance** | `nintendo-game-design` | 单个物理动作/道具操作教学 | 《马力欧 1-1》安全沙盒试错、诱导性金币抛物线、视线吸引子、防跌落边缘修正 |
| **第 2 层：空间动线与环境画框** | `level-design-craft` | 场景宏观/微观导航与视线牵引 | Valve 三灯原则（Key/Lead Light）、几何构图画框（Framing）、三级地标引力体系、可见不可达（Teasing）与单向回环（Loopback） |
| **第 3 层：认知心智与决策控制** | `art-of-game-design` | 玩家深层心理模型与全局心流 | 间接控制 6 大手段（视线/诱饵/受限/隐性引导）、注意力投影效应、内生动机驱动与无意识选择设计 |

---

### 规范 2：关卡心流宏微观复合模型 (Sawtooth Waveform + Kishōtenketsu Hybrid)
关卡设计兼顾欧美 3A 遭遇战张力波形与日系机制递进节拍：

- **宏观心流 (Macro Flow - `level-design-craft`)**: 全关卡编排遵循 **Sawtooth Pacing 锯齿波模型**。严禁连续 3 个高张力战斗区域（$\ge 70$），每次大遭遇战波峰后必须强制插入 15~30 秒低压搜刮/叙事呼吸区（Cool-down Valley，张力降至 $20\sim 35$），高潮严格置于后 40% 关底。
- **微观节拍 (Micro Beats - `nintendo-game-design`)**: 每个具体机关、玩法引入或微型解谜段落，内部严格遵循 **起承转合 4 步法 (Kishōtenketsu)**：
  1. **起 (Introduction)**: 零风险安全学习环境；
  2. **承 (Development)**: 常规场景组合熟练；
  3. **转 (Twist)**: 引入干扰变量或惊奇现实扭曲；
  4. **合 (Conclusion)**: 大师级终极检验。

---

### 规范 3：AI Agent 渐进式检索规范 (Progressive Disclosure Directive)
> ⚠️ **Token 预算防爆炸红线**：严禁 Agent 在未明确具体病灶时一次性全文读取全部 20+ 篇 Reference 手册！

1. **第一步（工具轻量筛选）**：优先运行 CLI 脚本进行 3~5 项精准过滤（如 `game_design_suite.py lens --bundle combat_slump` 或 `metrics --preset souls_arpg`）；
2. **第二步（按需定向穿透）**：仅读取被筛选出的具体透镜编号或度量衡小节，最大限度节约 Token 并提升推理专注度。

---


## 📋 标准数据交换契约 (Standard Data Payload Contracts)

为保持跨技能与多 Agent 流转中的字段结构，统一使用以下版本化契约，并在消费前逐文档严格校验：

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
version: "1.1"
toy_verb: "磁力钩爪 (Magnetic Hook)"
multi_solution_matrix:
  movement: "拉拽边缘攀爬与空中摆荡"
  combat: "缴械敌人盾牌与拉拽硬直"
  puzzle: "远距离触发机关与吸附导电磁石"
kinematics_parameters:
  horizontal:
    max_speed_mps: 8.0
    acceleration_mps2: 53.3333
    skid_deceleration_mps2: 66.6667
    skid_distance_m: 0.48
    air_control_factor: 0.65
  vertical:
    jump_height_m: 3.5
    time_to_apex_s: 0.38
    fall_multiplier: 1.8
    jump_velocity_mps: 18.4211
    gravity_up_mps2: 48.4765
    gravity_down_mps2: 87.2576
    total_air_time_s: 0.6632
  grace_and_juice:
    coyote_time_ms: 83.3
    input_buffer_ms: 116.6
    hitstop_light_frames: 3
    hitstop_heavy_frames: 8
    screen_shake_frames: 4
```

生产端统一输出 v1.1；消费端同时兼容旧版 v1.0 平铺结构，便于迁移。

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
version: "1.1"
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
balance_rubric:
  average_score: 3.83
  min_score: 2.0
  max_score: 4.0
  high_risk_count: 1
  dimensions:
    -
      index: 1
      name: "1. 技巧 vs 偶然 (Skill vs Chance)"
      score: 2.0
      is_risk: true
      advice: "平衡输入随机与操作空间，确保高风险决策具备合理容错。"
    -
      index: 2
      name: "2. 脑力 vs 体力 (Head vs Hands)"
      score: 4.0
      is_risk: false
      advice: "明确目标受众画像，避免在深度策略中突然插入苛刻的毫秒级 QTE。"
    -
      index: 3
      name: "3. 竞争 vs 合作 (Competition vs Coop)"
      score: 4.0
      is_risk: false
      advice: "防止赢家过早滚雪球无解；合作模式需设计互补分工，杜绝无脑搭便车。"
    -
      index: 4
      name: "4. 简短 vs 漫长 (Short vs Long)"
      score: 4.0
      is_risk: false
      advice: "单局时长需契合受众碎片化习惯；长流程中增加高密度阶段存档与休息区。"
    -
      index: 5
      name: "5. 奖励 vs 惩罚 (Rewards vs Punishments)"
      score: 4.0
      is_risk: false
      advice: "惩罚必须具备教育意义（明白为何死）；杜绝谋杀玩家不可逆的时间。"
    -
      index: 6
      name: "6. 自由 vs 控制 (Freedom vs Control)"
      score: 4.0
      is_risk: false
      advice: "构建'有边界的游乐场'，宏观目标明确，但在解题战术与探索上充分放权。"
    -
      index: 7
      name: "7. 简单 vs 复杂 (Simple vs Complex)"
      score: 4.0
      is_risk: false
      advice: "坚守'易于上手，难于精通'，追求涌现复杂性，剪除臃肿冗杂规则。"
    -
      index: 8
      name: "8. 短期 vs 长期目标 (Short vs Long Goals)"
      score: 4.0
      is_risk: false
      advice: "搭建秒级/分级/小时级/终局级四层嵌套目标网，让玩家时刻有驱动力。"
    -
      index: 9
      name: "9. 有意义的选择 (Meaningful Choices)"
      score: 4.0
      is_risk: false
      advice: "破除单一统治级最优解 (Dominant Strategy)，引入情境克制与非对称代价。"
    -
      index: 10
      name: "10. 动态难度 DDA (Dynamic Difficulty)"
      score: 4.0
      is_risk: false
      advice: "平滑难度阶梯；后台动态补偿绝不可被玩家察觉，捍卫战胜成就感。"
    -
      index: 11
      name: "11. 经济水龙头/沉没口 (Sources vs Sinks)"
      score: 4.0
      is_risk: false
      advice: "严控通胀率（1.05~1.15倍产销比），杜绝资源断流死锁与金币泛滥。"
    -
      index: 12
      name: "12. 细节 vs 想象留白 (Detail vs Imagination)"
      score: 4.0
      is_risk: false
      advice: "精准展示 10% 核心细节，将 90% 脑补空间留给玩家，提升艺术余韵。"
```


Contract 4 v1.1 将 12 维评分正式写入载荷，并用低分维度驱动透镜选择与 Tune 建议；消费端仍兼容不含 `balance_rubric` 的 v1.0。

### 独立契约：`EconomySimulationConfig`

经济与掷骰模拟使用可独立校验、可往返的配置载荷：

```yaml
payload_type: EconomySimulationConfig
version: "1.0"
simulation_type: economy
parameters:
  initial: 500.0
  source: 10.0
  growth: 0.02
  sink: 15.0
  dynamic_sink: 0.01
  rounds: 50
```

该独立契约不属于四阶段 `PAYLOAD_ORDER`，因此不会改变主流水线的四文档顺序。

---

## 🛠️ 配套统一中枢调度器与自动化工具箱 (Tooling & CLI Runner)

根目录下提供统一中枢执行入口 **`game_design_suite.py`**，统一代理 4 大技能并支持标准的 Unix 管道数据交换：

### 1. 统一 CLI 子命令与管道流转示例
```bash
# 1. 运行手感计算并直接通过管道流转至关卡工坊推算安全跳跃间距
python game_design_suite.py feel --height 3.5 --apex_time 0.38 --export-yaml | python game_design_suite.py metrics --from-payload -

# 2. 一键运行端到端跨技能全景流水线推演并生成 Markdown 报告
python game_design_suite.py pipeline --concept "磁力钩爪废墟探险" --verb "磁力钩爪" --preset souls_arpg

# 3. 校验契约文件合法性
python game_design_suite.py validate my_contract.yaml

# 4. 导出并重新消费经济模拟配置
python game_design_suite.py economy --initial 500 --rounds 50 --export-yaml | python game_design_suite.py economy --from-payload - --export-json
```

### 2. 四大专业子工具脚本
1. **`art-of-game-design/scripts/lens_picker.py`**：113 透镜病灶检索、12 维平衡雷达评估与靶向问诊卡导出。
2. **`nintendo-game-design/scripts/game_feel_calculator.py`**：马力欧跳跃非对称重力动力学反解器、毫秒/帧数换算与 Unity/Godot/Unreal 代码生成。
3. **`game-design-workshop/scripts/prob_and_economy_sim.py`**：蒙特卡洛掷骰期望模拟、虚拟经济水龙头/沉没口推演与基尼系数监测。
4. **`level-design-craft/scripts/level_metrics_and_pacing.py`**：多品类 RLD 度量衡、跳跃抛物线轨迹求解、遭遇战锯齿心流波形图与 Unity Gizmo 生成。

---

## 🤖 标准多 AI Agent 角色预设卡 (Subagent Archetype Prompts)

当运行环境支持子 Agent、任务分派或并行协作能力时，可使用以下角色模板；具体工具名由宿主环境决定，不依赖某个固定的 `invoke_subagent` API：

### 角色 1：`WorkshopArchitect` (梦工厂系统架构师)
> "你是《游戏设计梦工厂》以玩为中心的系统架构师。你的职责是从用户原始概念出发，提炼 High Concept 与核心玩家体验目标，严密定义 8 大形式元素与正负反馈回路，裁剪极简 MVP 纸面原型验证方案并输出 Contract 1。"

### 角色 2：`NintendoToyTuner` (任天堂手感与玩法调校师)
> "你是任天堂首席手感与玩法导师。你的职责是坚持'玩具感先行'与'复合解题'，提炼单一核心物理动词，计算垂直/水平动力学与非对称重力参数（土狼时间/输入缓冲/卡肉顿挫），设计微观起承转合 4 步教学并输出 Contract 2。"

### 角色 3：`LevelCraftsman` (理性关卡与遭遇战设计师)
> "你是生产导向的关卡架构顾问。你的职责是基于角色 RLD 度量衡规划白模与跳跃间距，构建宽线性与瑞士奶酪空间拓扑，利用三灯原则与构图画框实现第 2 层空间隐性引导，编排锯齿波遭遇战心流并输出 Contract 3。"

### 角色 4：`SchellAuditor` (透镜之书全景质询与平衡官)
> "你是 Jesse Schell 风格的深度质询导师。你的职责是佩戴 113 全景透镜特战小队穿透设计盲区，扫描 12 维游戏平衡雷达与经济通胀，排查玩法叙事协同与全息设计一致性，提供外科手术式 Keep/Cut/Tune 改进清单并输出 Contract 4。"

---

## 🔬 自动化测试运行
运行确定性的单元、契约往返与 CLI 集成测试套件：
```bash
python tests/test_skills_scripts.py
```

