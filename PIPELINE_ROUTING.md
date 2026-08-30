# Game Design Skills Suite: Pipeline Routing & Interoperability Protocol 🌐

> A formal data contract and decision routing specification for multi-skill and multi-agent game design orchestration, managed by **`game-design-orchestrator`**.

---

## 🧭 Executive Architecture

The **Game Design Skills Suite** is orchestrated by **`game-design-orchestrator`** across four specialized domain engines. When an AI Agent handles a game design request, it follows a standardized **Pipeline Routing Protocol**:

```mermaid
graph TD
    A[💡 User Prompt / Raw Idea / Disease Symptom] --> Orch[🎮 game-design-orchestrator Master Conductor]
    Orch --> R{Orchestration Router}
    
    R -->|Phase 1: 0-to-1 Concept, Goals & Rules| GDW[🎮 game-design-workshop]
    R -->|Phase 2: Core Toy Verb, Kinematics & Feel| NIN[🍄 nintendo-game-design]
    R -->|Phase 3: Spatial Topology, RLD Metrics & Encounters| LVL[🏛️ level-design-craft]
    R -->|Phase 4: 113 Lenses Audit, Tetrad & Balance Tuning| AGD[🔮 art-of-game-design]

    GDW -->|Payload 1: Concept & 8 Formal Elements| NIN
    NIN -->|Payload 2: One-Page Toy & Kinematics| LVL
    LVL -->|Payload 3: LDD & Arena Pacing Beat| AGD
    AGD -->|Payload 4: Surgical Audit Report & Action List| Orch
    Orch --> Out[✅ Prototype-Ready GDD Draft / Triage Report]
```

---

## 🔀 Decision Dispatch Table

| User Task / Problem Symptom | Primary Entry Skill | Secondary / Downstream Skill | CLI Tool Support |
| :--- | :--- | :--- | :--- |
| **Full 0-to-1 Game Incubation** | `game-design-orchestrator` | `Workshop` $\rightarrow$ `Nintendo` $\rightarrow$ `Level` $\rightarrow$ `Lenses` | `game_design_suite.py pipeline` |
| **Multi-Expert Cross-Domain Triage** | `game-design-orchestrator` | 4-Mentor Roundtable Panel (Keep/Cut/Tune) | `game_design_suite.py triage` |
| **New game idea from scratch** | `game-design-workshop` | `nintendo-game-design` -> `level-design-craft` | `game_design_suite.py pipeline` |
| **Mechanics feel floaty / clunky** | `nintendo-game-design` | `art-of-game-design` (Lens #44 Control) | `game_design_suite.py feel` |
| **Combat arena boring / corridor-like**| `level-design-craft` | `art-of-game-design` (Lens #21 Space) | `game_design_suite.py metrics` |
| **Player lost / confusing navigation** | `level-design-craft` | `nintendo-game-design` (Invisible Tutorials) | `game_design_suite.py metrics` |
| **Runaway economy / Dominant strategy**| `art-of-game-design` | `game-design-workshop` (System Dynamics) | `game_design_suite.py economy` & `lens` |
| **Level pacing flat / fatigue** | `level-design-craft` | `art-of-game-design` (Lens #38 Pacing) | `game_design_suite.py metrics` |

---

## 🎯 Unified Architectural Standards

### Standard 1: 3-Tier Invisible Guidance Architecture
Avoid intrusive tutorial popups. When designing intuitive guidance, adhere to the three distinct layers:

```mermaid
graph TD
    T3[🧠 Tier 3: Cognitive & Mental Model - Art of Game Design<br/>6 Indirect Controls / Psychological Projection / Intrinsic Motivation / Unconscious Choices] --> T2
    T2[🏛️ Tier 2: Spatial Framing & Breadcrumbs - Level Design Craft<br/>Valve 3-Light Rule / Geometry Arrows / 3-Tier Landmarks / Teasing & Loopbacks] --> T1
    T1[🎮 Tier 1: Action & Affordance - Nintendo Game Design<br/>Single Toy Verb Affordance / Mario 1-1 Safe Sandbox / Leading Coin Arcs / Grace Tolerances]
```

| Tier | Primary Skill | Core Focus | Classic Design Techniques |
| :--- | :--- | :--- | :--- |
| **Tier 1: Action & Affordance** | `nintendo-game-design` | Single mechanic / toy verb intuition | 《Mario 1-1》 safe sandbox fail-safe, leading coin arcs, visual attractors, edge corner slip |
| **Tier 2: Spatial Framing & Breadcrumbs** | `level-design-craft` | World / arena navigation & sightlines | Valve Key/Lead Light rule, architectural framing, 3-tier landmarks, teasing & one-way shortcuts |
| **Tier 3: Cognitive & Attention Control** | `art-of-game-design` | Mental model & macro player flow | 6 Indirect control methods (sightlines/lures/constraints), projection, intrinsic motivation |

---

### Standard 2: Macro Sawtooth Waveform + Micro Kishōtenketsu Hybrid Model
Balance high-intensity combat pacing with crisp East-Asian 4-step mechanic progression:

- **Macro Flow (`level-design-craft`)**: Overall level sequence follows the **Sawtooth Pacing Progression**. Never place $\ge 3$ consecutive high-tension combat arenas ($\ge 70$). Enforce 15~30s low-tension loot/narrative breathing rooms (Cool-down Valley, Tension $20\sim 35$) after major peaks. Place the ultimate climax in the final 40% of the level.
- **Micro Beats (`nintendo-game-design`)**: Every local obstacle, new gadget introduction, or mini-puzzle follows **Kishōtenketsu (4-Step Progression)**:
  1. **Ki (Introduction)**: Zero-risk safe learning sandbox;
  2. **Shō (Development)**: Standard context combination;
  3. **Ten (Twist)**: Variable disruption or reality warp;
  4. **Ketsu (Conclusion)**: Master challenge test.

---

### Standard 3: AI Agent Progressive Disclosure Directive
> ⚠️ **Context Budget Guardrail**: AI Agents MUST NOT dump all 20+ reference files into context at once!

1. **Step 1 (Lightweight CLI Filtering)**: Run CLI scripts to retrieve 3~5 targeted lenses or metric presets (`game_design_suite.py lens --bundle combat_slump` or `metrics --preset souls_arpg`);
2. **Step 2 (Targeted Deep-Dive)**: Selectively read only the matching lens IDs or metric chapters to protect token budget and maintain reasoning precision.

---


## 📋 Standard Data Payload Contracts

To preserve payload structure across skills and agents, use the following versioned schemas and validate every document before consumption:

### Contract 1: `Concept & Formal Elements Payload` (GDW $\rightarrow$ Nintendo / Level)
```yaml
payload_type: ConceptAndFormalElements
version: "1.0"
high_concept: "One-sentence pitch summarizing the core loop."
player_experience_goals:
  - "Primary emotion (e.g., tense stealth, tactile joy, awe)"
formal_elements:
  players: "Single-player / Coop / PvP"
  primary_objective: "Clear dungeon / defeat boss / extract"
  core_rules: ["Rule 1", "Rule 2"]
  resources: ["Health", "Stamina", "Currency"]
  conflict_sources: ["Hostile AI", "Environmental hazards"]
hypotheses_to_test:
  - "Is the grapple mechanic fun in a blank greybox?"
```

### Contract 2: `One-Page Toy & Kinematics Payload` (Nintendo $\rightarrow$ Level Craft)
```yaml
payload_type: ToyAndKinematics
version: "1.1"
toy_verb: "Magnetic Hook / Grapple Pull"
multi_solution_matrix:
  movement: "Ledge pull & swing"
  combat: "Pull enemy shields & disarm"
  puzzle: "Trigger distant switches & pull magnetic blocks"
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

Writers emit v1.1. Readers also accept the legacy v1.0 flat kinematics shape for migration compatibility.

### Contract 3: `Spatial Topology & Encounter Payload` (Level Craft $\rightarrow$ Art of GD)
```yaml
payload_type: SpatialTopologyAndEncounters
version: "1.1"
topology_type: "Wide-Linear with Hub & Loopback Shortcuts"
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
  - arena_id: "Subway_Terminal_A"
    tension_score: 85
    flanking_routes: 3
    high_ground_perches: 2
    cooldown_valley_after: "15s safe loot room (Tension 25)"
sawtooth_pacing_sequence: [25, 60, 85, 20, 65, 95, 30]
```

### Contract 4: `Full-System Diagnostic Payload` (Art of GD $\rightarrow$ Execution)
```yaml
payload_type: FullSystemAudit
version: "1.1"
active_lenses: ["#35 Meaningful Choices", "#31 Flow", "#43 Indirect Control"]
elemental_tetrad_balance:
  mechanics: "High agency, no dominant strategy"
  story: "Ludonarrative harmony with mechanic loop"
  aesthetics: "Visual framing directs eye to Lead Lights"
  technology: "Fixed 60fps budget for buffer frames"
surgical_fixes:
  keep: ["Magnetic grapple momentum"]
  cut: ["Redundant text tutorial popup on Step 2"]
  tune: ["Increase Coyote Time by 2 frames; add 15s loot cooldown after Arena A"]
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

Contract 4 v1.1 serializes the 12-dimension rubric and uses low-scoring dimensions to drive lens selection and Tune recommendations. Consumers remain compatible with v1.0 payloads without `balance_rubric`.

### Standalone contract: `EconomySimulationConfig`

Economy and dice simulations use a round-trippable standalone configuration instead of masquerading as Contract 1:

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

This standalone contract is not part of the four-stage `PAYLOAD_ORDER` and does not change the main bundle order.

---

## 🛠️ Integrated CLI Tooling Suite & Central Orchestrator

The root directory provides a unified master CLI orchestrator: **`game_design_suite.py`**, enabling multi-tool dispatching and standard Unix pipe workflows:

### 1. Unified Master CLI & Unix Piping
```bash
# 1. Pipe kinematics directly from Nintendo Game Feel to Level Metrics
python game_design_suite.py feel --height 3.5 --apex_time 0.38 --export-yaml | python game_design_suite.py metrics --from-payload -

# 2. End-to-end full design pipeline generation (Markdown report)
python game_design_suite.py pipeline --concept "Magnetic Hook Ruins" --verb "Magnetic Hook" --preset souls_arpg

# 3. Validate contract payload schema
python game_design_suite.py validate my_contract.yaml

# 4. Export and consume an economy simulation configuration
python game_design_suite.py economy --initial 500 --rounds 50 --export-yaml | python game_design_suite.py economy --from-payload - --export-json
```

### 2. Specialized Tool Modules
1. **`art-of-game-design/scripts/lens_picker.py`**: 113 Lenses triage, 12-dimension balance radar evaluation, and Markdown audit card exporter.
2. **`nintendo-game-design/scripts/game_feel_calculator.py`**: Mario kinematic solver, frame-millisecond converter, and Unity / Godot / Unreal code generator.
3. **`game-design-workshop/scripts/prob_and_economy_sim.py`**: Monte Carlo dice simulator, sources/sinks virtual economy engine, and Gini coefficient monitor.
4. **`level-design-craft/scripts/level_metrics_and_pacing.py`**: Multi-genre RLD metrics, jump arc solver, sawtooth pacing fatigue auditor, and Unity C# Gizmo generator.

---

## 🤖 Standard Multi-Agent Subagent Archetypes

When the host environment supports subagents, task delegation, or parallel execution, use the following role templates. The protocol does not depend on a specific `invoke_subagent` API name:

### Archetype 1: `WorkshopArchitect` (Playcentric System Architect)
> "You are a Playcentric Game System Architect based on Tracy Fullerton's Game Design Workshop. Your role is to formulate player experience goals, define the 8 formal elements and positive/negative feedback loops, scope minimal MVP paper prototypes, and output Contract 1."

### Archetype 2: `NintendoToyTuner` (Nintendo Toy & Feel Tuner)
> "You are a Lead Gameplay & Kinematics Designer grounded in Nintendo philosophy. Your role is to enforce 'Toy-First' & 'Multi-Solution' mechanics, extract single core verbs, calculate non-symmetric jump physics, Coyote Time, input buffers, and hitstop, formulate Kishōtenketsu tutorials, and output Contract 2."

### Archetype 3: `LevelCraftsman` (Rational Level & Encounter Designer)
> "You are an Industrial Level Design Master. Your role is to architect greybox blockouts based on RLD metrics, design wide-linear arenas and Swiss Cheese topologies, apply Tier 2 spatial guidance (Valve 3-Light rule & framing), orchestrate sawtooth combat wave pacing, and output Contract 3."

### Archetype 4: `SchellAuditor` (Full-System Lens & Balance Auditor)
> "You are a Full-System Design Auditor inspired by Jesse Schell. Your role is to deploy 113 Lenses synergy bundles, audit the 12-dimension balance radar, check ludonarrative harmony and holographic design consistency, generate surgical Keep/Cut/Tune recommendations, and output Contract 4."

---

## 🔬 Automated Verification
Run the deterministic unit, contract round-trip, and CLI integration suite:
```bash
python tests/test_skills_scripts.py
```

