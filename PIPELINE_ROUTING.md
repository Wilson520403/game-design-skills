# Game Design Skills Suite: Pipeline Routing & Interoperability Protocol 🌐

> A formal data contract and decision routing specification for multi-skill and multi-agent game design orchestration.

---

## 🧭 Executive Architecture

The **Game Design Skills Suite** consists of four specialized, highly integrated design engines. When an AI Agent handles a game design request, it follows a standardized **Pipeline Routing Protocol**:

```mermaid
graph TD
    A[💡 User Prompt / Raw Game Idea] --> R{Orchestration Router}
    
    R -->|Phase 1: 0-to-1 Concept, Goals & Rules| GDW[🎮 game-design-workshop]
    R -->|Phase 2: Core Toy Verb, Kinematics & Feel| NIN[🍄 nintendo-game-design]
    R -->|Phase 3: Spatial Topology, RLD Metrics & Encounters| LVL[🏛️ level-design-craft]
    R -->|Phase 4: 113 Lenses Audit, Tetrad & Balance Tuning| AGD[🔮 art-of-game-design]

    GDW -->|Payload 1: Concept & 8 Formal Elements| NIN
    NIN -->|Payload 2: One-Page Toy & Kinematics| LVL
    LVL -->|Payload 3: LDD & Arena Pacing Beat| AGD
    AGD -->|Payload 4: Surgical Tuning & Balance Matrix| GDW
```

---

## 🔀 Decision Dispatch Table

| User Task / Problem Symptom | Primary Entry Skill | Secondary / Downstream Skill | CLI Tool Support |
| :--- | :--- | :--- | :--- |
| **New game idea from scratch** | `game-design-workshop` | `nintendo-game-design` -> `level-design-craft` | `prob_and_economy_sim.py` |
| **Mechanics feel floaty / clunky** | `nintendo-game-design` | `art-of-game-design` (Lens #44 Control) | `game_feel_calculator.py` |
| **Combat arena boring / corridor-like**| `level-design-craft` | `art-of-game-design` (Lens #21 Space) | `level_metrics_and_pacing.py` |
| **Player lost / confusing navigation** | `level-design-craft` | `nintendo-game-design` (Invisible Tutorials) | `level_metrics_and_pacing.py` |
| **Runaway economy / Dominant strategy**| `art-of-game-design` | `game-design-workshop` (System Dynamics) | `lens_picker.py` & `prob_and_economy_sim.py` |
| **Level pacing flat / fatigue** | `level-design-craft` | `art-of-game-design` (Lens #38 Pacing) | `level_metrics_and_pacing.py` |

---

## 📋 Standard Data Payload Contracts

To ensure zero information loss when transitioning between skills or agents, adhere to the following payload schemas:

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
version: "1.0"
toy_verb: "Magnetic Hook / Grapple Pull"
multi_solution_matrix:
  movement: "Ledge pull & swing"
  combat: "Pull enemy shields & disarm"
  puzzle: "Trigger distant switches & pull magnetic blocks"
kinematics_parameters:
  jump_height: 3.5
  time_to_apex: 0.38
  fall_multiplier: 1.8
  coyote_time_ms: 83.3
  input_buffer_ms: 116.6
  hitstop_light_frames: 3
  hitstop_heavy_frames: 8
```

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
version: "1.0"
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
```

---

## 🛠️ Integrated CLI Tooling Suite

All skills are backed by zero-dependency Python tools located in their respective `scripts/` directories:

1. **`art-of-game-design/scripts/lens_picker.py`**:
   - Query 113 lenses by tag (`--tag combat`), keyword (`--query curiosity`), random card draw (`--random 3`), or export Markdown rubric (`--export-md`).
2. **`nintendo-game-design/scripts/game_feel_calculator.py`**:
   - Mario kinematic solver (height/apex $\rightarrow$ $v_0, g_{up}, g_{down}$), frame-millisecond converter, and Unity C# / Godot GDScript exporter (`--export-code unity`).
3. **`game-design-workshop/scripts/prob_and_economy_sim.py`**:
   - Monte Carlo dice resolution (`--dice "2d6+2 vs 1d12"`) and multi-round virtual economy sources/sinks simulator (`--economy-sim`).
4. **`level-design-craft/scripts/level_metrics_and_pacing.py`**:
   - Multi-genre metrics presets (`--preset fps_3a / souls_arpg / metroidvania_2d / tactical_cqb`), jump arc & clearance envelope solver (`--jump_arc`), reaction sightline distance auditor (`--reaction_check`), sawtooth pacing wave fatigue auditor (`--pacing_curve`), and Unity C# Gizmo / Contract 3 YAML exporter (`--export_code unity --export_yaml`).

---

## 🔬 Automated Verification
Run the unified test suite to verify all tooling:
```bash
python tests/test_skills_scripts.py
```
