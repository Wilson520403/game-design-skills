# Game Design Skills Suite 🎮✨

> A unified suite of AI Agent mentor skills based on world-class game design literature, AAA industrial level craft, and Nintendo's legendary design methodologies. Built for indie developers, game systems/level designers, and creative teams.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Skills Suite](https://img.shields.io/badge/Skills-5%20Integrated-blueviolet.svg)](#-the-5-integrated-skills)
[![Python Version](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Tests](https://github.com/Wilson520403/game-design-skills/actions/workflows/tests.yml/badge.svg)](https://github.com/Wilson520403/game-design-skills/actions/workflows/tests.yml)
[![Pipeline Protocol](https://img.shields.io/badge/Pipeline-Routing%20Contract-orange.svg)](PIPELINE_ROUTING.md)
[![PRs Welcome](https://img.shields.io/badge/PRs-Welcome-brightgreen.svg)](https://github.com/Wilson520403/game-design-skills/pulls)

English | [简体中文](README_CN.md)

---

## 🌟 Why This Suite?

Game design merges **artistic intuition** with **rigorous engineering**. This suite transforms four foundational game design pillars into an actionable, structured AI orchestration system with no mandatory third-party Python dependencies.

> This suite is a **prototyping and decision-support toolkit**. Numerical presets, diagnostic thresholds, generated GDD drafts, and engine snippets must be calibrated in the target project and validated through prototypes and playtests. See [Source Provenance and Calibration Policy](SOURCE_PROVENANCE.md).

```mermaid
graph TD
    A[💡 Concept & Ideation] --> O[🎮 Master Orchestrator<br/>Pipeline Routing · Multi-Expert Panel · Subagent Swarm]
    O --> B[🎮 Game Design Workshop<br/>Playcentric Workflow & Prob/Economy Sim]
    B -->|Formal/Dramatic Elements & Greybox Prototype| C[🔮 Art of Game Design<br/>113 Lenses Diagnostics & Picker CLI]
    C -->|Elemental Tetrad & 113+ Lenses Audit| D[🍄 Nintendo Game Design<br/>Micro-Mechanics, Juice & Kinematics Calculator]
    D -->|Kishōtenketsu & Game Feel & Juice| E[🏛️ Level Design Craft<br/>Spatial Topology, RLD Metrics & Sawtooth Pacing]
    E -->|Architectural Pacing & Swiss Cheese & Stealth Arenas| F[✅ Contract-checked draft requiring prototype and playtest validation]
```

👉 **[Read the Full Pipeline Routing Protocol & Data Contracts (PIPELINE_ROUTING.md)](PIPELINE_ROUTING.md)**

---

## 🚀 5-Minute Quick Start

Get instant design insights and calculations without installing external dependencies:

```bash
# 1. Launch interactive diagnostic triage wizard (Instant symptom-to-lens matching)
python game_design_suite.py triage

# 2. Render a jump arc, then generate a Unity starter controller
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --render-ascii
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --export-code unity > MarioKinematicsController.cs

# 3. Run full-pipeline multi-skill game design orchestration & export Markdown report
python game_design_suite.py pipeline --concept "Magnetic Hook Ruins" --verb "Magnetic Hook" --preset souls_arpg --export-md
```

---

## 📦 The 5 Integrated Skills

| Skill Directory | Foundational Literature | Core Capabilities & Problems Solved | Executable Script Tooling |
| :--- | :--- | :--- | :--- |
| [**/game-design-orchestrator**](./game-design-orchestrator) | Game Director & Master Orchestrator | **Master Conductor**: 0-to-1 pipeline routing, 4-expert roundtable panel diagnostics (Keep/Cut/Tune lists), subagent swarm dispatcher & contract payload aggregation. | `game_design_suite.py` |
| [**/game-design-workshop**](./game-design-workshop) | Tracy Fullerton, *Game Design Workshop* | 0-to-1 Player Experience Goals, 8 Formal / 4 Dramatic Elements, Prototyping, 5-stage blind playtest protocols, and GDD authoring. | `scripts/prob_and_economy_sim.py` |
| [**/art-of-game-design**](./art-of-game-design) | Jesse Schell, *The Art of Game Design: A Book of Lenses* | Elemental Tetrad balance (Mechanics/Story/Aesthetics/Tech), 113+ Lenses targeted audit, 12 dimensions of game balance, and indirect control psychology. | `scripts/lens_picker.py` |
| [**/nintendo-game-design**](./nintendo-game-design) | Miyamoto, Yokoi, Sakurai, Fujibayashi Nintendo Philosophy | *Lateral Thinking with Withered Technology*, Multi-Solution Rule, Kishōtenketsu 4-step levels, Triangle Rule Hakoniwa exploration, Game Feel, and Invisible Tutorials. | `scripts/game_feel_calculator.py` |
| [**/level-design-craft**](./level-design-craft) | Totten, Kremers, Valve, Ubisoft, Naughty Dog, Arkane | Spatial architecture, Prospect & Refuge, Rational Level Design (RLD), metrics, wide-linear encounter arenas, Valve lighting guidance, and Swiss-cheese non-linear topology. | `scripts/level_metrics_and_pacing.py` |

---

## 🛠️ Unified Central Orchestrator & CLI Tooling Suite

The four domain skills share the installable **`game_design_skills_suite/`** Python runtime; root-level **`game_design_suite.py`** and **`game_design_contracts.py`** remain as compatibility entry points with no mandatory third-party dependencies. Parsing no longer changes when PyYAML happens to be installed; duplicate keys, non-finite values, field types, cross-field kinematic relationships, and payload types at consumer boundaries are validated consistently:

### 1. Unified Master CLI & Unix Piping
```bash
# Run end-to-end multi-skill design pipeline & export Markdown report
python game_design_suite.py pipeline --concept "Magnetic Hook Ruins" --verb "Magnetic Hook" --preset souls_arpg

# Pipe Nintendo Kinematics directly into Level Metrics to calculate jump platform clearance
python game_design_suite.py feel --height 3.5 --apex-time 0.38 --export-yaml | python game_design_suite.py metrics --from-payload -

# Launch interactive diagnostic triage wizard
python game_design_suite.py triage
```

### 2. Specialized Tool Modules
```bash
# 1. Art of Game Design: Query 113 Lenses by tag or draw random inspiration cards
python art-of-game-design/scripts/lens_picker.py --tag combat --export-md
python art-of-game-design/scripts/lens_picker.py --random 3

# 2. Nintendo Game Design: Mario Kinematics solver & Unity/Godot/Unreal code generator
python nintendo-game-design/scripts/game_feel_calculator.py --height 3.5 --apex-time 0.38 --fall-multiplier 1.8 --export-code unity

# 3. Game Design Workshop: Monte Carlo dice combat & virtual economy sources/sinks simulator
python game-design-workshop/scripts/prob_and_economy_sim.py --dice "2d6+2 vs 1d12"
python game-design-workshop/scripts/prob_and_economy_sim.py --economy-sim --initial 100 --source 20 --growth 0.05 --sink 18

# 4. Level Design Craft: Rational Level Design metrics calculator & Sawtooth pacing waveform auditor
python level-design-craft/scripts/level_metrics_and_pacing.py --preset souls_arpg --jump-arc
python level-design-craft/scripts/level_metrics_and_pacing.py --pacing-curve "25,60,85,20,65,95,30"
```

### 🔬 Run the Deterministic Unit and CLI Integration Suite
```bash
python tests/test_skills_scripts.py
```

---

## ⚡ Installation

### Option 1: AI Prompt Installation (Recommended)

Paste this prompt into your AI Agent (Claude Code, Gemini CLI, Cursor, Windsurf, etc.):

```text
Please clone https://github.com/Wilson520403/game-design-skills.git; install all five skill directories into my global skills directory; and copy the `game_design_skills_suite/` shared runtime plus the game_design_suite.py and game_design_contracts.py compatibility entry points beside those directories.
```

### Option 2: Multi-Platform Manual Installation

#### Recommended Global Skills Path by Platform & Agent

| AI Agent / Environment | Target Skills Directory |
| :--- | :--- |
| **Google Antigravity / Gemini CLI** | `~/.gemini/config/skills/` or `%USERPROFILE%\.gemini\config\skills\` |
| **Claude Code** | `~/.claude/skills/` or `~/.config/skills/` |
| **Cursor / Windsurf / Codex / Trae** | Copy directly into project workspace root `<project>/skills/` |

#### Linux / macOS (Bash / Zsh)
```bash
# 1. Clone into a temporary folder
git clone https://github.com/Wilson520403/game-design-skills.git temp-skills

# 2. Copy the 5 skills and shared runtime into your target skills directory
mkdir -p ~/.config/skills
cp -r temp-skills/game-design-orchestrator ~/.config/skills/
cp -r temp-skills/game-design-workshop ~/.config/skills/
cp -r temp-skills/art-of-game-design ~/.config/skills/
cp -r temp-skills/nintendo-game-design ~/.config/skills/
cp -r temp-skills/level-design-craft ~/.config/skills/
cp -r temp-skills/game_design_skills_suite ~/.config/skills/
cp temp-skills/game_design_suite.py ~/.config/skills/
cp temp-skills/game_design_contracts.py ~/.config/skills/

# 3. Clean up
rm -rf temp-skills
```

#### Windows (PowerShell)
```powershell
# 1. Clone into a temporary folder
git clone https://github.com/Wilson520403/game-design-skills.git temp-skills

# 2. Copy the 5 skills and shared runtime into the target directory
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

# 3. Clean up
Remove-Item -Recurse -Force temp-skills
```

### Method 3: Install only the Python CLI

If you need the quantitative tools without the AI skill manuals, install the standard Python package from the repository root:

```bash
python -m pip install .
game-design-suite --help
```

---

## 🎯 Synergy & Practical Examples

Prompt your AI naturally to combine the strengths of all four frameworks:

### Example 1: 0-to-1 Core Mechanic Ideation
> *"I'm designing a sign-language rhythm exploration game. First, use **Game Design Workshop** to define the core experience goals and formal elements. Then use **Nintendo Game Design**'s Lateral Thinking and Multi-Solution Rule to make a single gesture handle movement, combat, and puzzle interaction."*

### Example 2: Dominant Strategy / Boring Combat Audit
> *"Playtesters are spamming a single combo. Use **The Art of Game Design**'s Lens of Dominant Strategy and Lens of Skill vs. Chance to diagnose the root cause, then use **Nintendo Game Design**'s Risk & Reward framework to propose 3 mechanic fixes."*

### Example 3: Intuitive Level & Onboarding Design
> *"We are building a water temple puzzle level. Use **Koichi Hayashida's Kishōtenketsu 4-step structure** to pace the introduction and twist, and design zero-text onboarding inspired by **Super Mario 1-1 Invisible Tutorials**."*

### Example 4: Full-Chain 3D Combat Arena & Spatial Pacing
> *"Design an abandoned subway terminal encounter arena. Use **Level Design Craft**'s Rational Level Design metrics and Naughty Dog wide-linear layout for high-ground perches and stealth reset loops, apply **The Art of Game Design**'s Lens of Challenge & Lens of Tension to tune combat waves, and use **Nintendo Game Design**'s hitstop and juice principles to polish combat impact."*

---

## 📂 Repository Architecture

```
game-design-skills/
├── README.md                                 # Top-level English documentation
├── README_CN.md                              # Top-level Chinese documentation
├── PIPELINE_ROUTING.md                       # English Pipeline & Data Contracts
├── PIPELINE_ROUTING_CN.md                    # Chinese Pipeline & Data Contracts
├── LICENSE                                   # MIT License
├── SOURCE_PROVENANCE.md                      # Provenance, applicability, and calibration policy
├── CHANGELOG.md                              # Version history
├── game_design_suite.py                      # 🌐 Central CLI Orchestrator & Pipeline Engine
├── game_design_contracts.py                  # Shared contract compatibility entry point
├── game_design_skills_suite/                 # Installable shared Python runtime
│   ├── cli.py                                # Unified CLI and seven command handlers
│   ├── contracts.py                          # Deterministic YAML, strict JSON, domain validation
│   ├── game_feel_calculator.py
│   ├── level_metrics_and_pacing.py
│   ├── prob_and_economy_sim.py
│   ├── lens_picker.py
│   └── data/lenses-data.json
├── pyproject.toml                            # Python 3.8+ project metadata
├── .github/workflows/tests.yml               # Cross-version CI
│
├── tests/                                    # Automated Test Suite
│   └── test_skills_scripts.py                # Unit, contract round-trip & CLI integration tests
│
├── game-design-orchestrator/                 # Skill 0: Game Design Master Orchestrator
│   ├── SKILL.md                              # Skill Prompt & Tri-Mode Orchestrator Workflows
│   ├── README.md                             # English README
│   ├── README_CN.md                          # Chinese README
│   └── references/                           # 3 Master reference manuals
│       ├── orchestration-protocol.md         # Pipeline state machine and payload contracts
│       ├── subagent-swarm-guide.md           # Subagent archetype prompts and merge rules
│       └── master-templates.md               # Master GDD and surgical triage report templates
│
├── game-design-workshop/                     # Skill 1: Game Design Workshop
│   ├── SKILL.md                              # Skill Prompt & Dual Workflows
│   ├── README.md                             # English README
│   ├── README_CN.md                          # Chinese README
│   ├── scripts/                              # Executable Python Tooling
│   │   └── prob_and_economy_sim.py           # Dice & Economy Simulator
│   └── references/                           # 6 Knowledge references
│
├── art-of-game-design/                       # Skill 2: The Art of Game Design
│   ├── SKILL.md                              # Skill Prompt & Tri-Mode Workflows
│   ├── README.md                             # English README
│   ├── README_CN.md                          # Chinese README
│   ├── scripts/                              # Executable Python Tooling
│   │   └── lens_picker.py                    # 113 Lenses Picker & Diagnostics
│   └── references/                           # 5 Knowledge references
│
├── nintendo-game-design/                     # Skill 3: Nintendo Game Design
│   ├── SKILL.md                              # Skill Prompt & Tri-Mode Workflows
│   ├── README.md                             # English README
│   ├── README_CN.md                          # Chinese README
│   ├── scripts/                              # Executable Python Tooling
│   │   └── game_feel_calculator.py           # Mario Kinematics & Code Generator
│   └── references/                           # 6 Knowledge references
│
└── level-design-craft/                       # Skill 4: Level Design Craft
    ├── SKILL.md                              # Skill Prompt & Tri-Mode Workflows
    ├── README.md                             # English README
    ├── README_CN.md                          # Chinese README
    ├── scripts/                              # Executable Python Tooling
    │   └── level_metrics_and_pacing.py       # RLD Metrics & Sawtooth Analyzer
    └── references/                           # 6 Knowledge references
```

---

## 📜 References & Acknowledgments

- **Tracy Fullerton**, *Game Design Workshop: A Playcentric Approach to Creating Innovative Games* (4th Edition), CRC Press.
- **Jesse Schell**, *The Art of Game Design: A Book of Lenses* (3rd Edition), CRC Press.
- **Shigeru Miyamoto, Gunpei Yokoi, Satoru Iwata, Masahiro Sakurai, Hidemaro Fujibayashi, Koichi Hayashida** — *Nintendo Game Design Philosophy & GDC Lectures*.
- **Christopher W. Totten**, *An Architectural Approach to Level Design* (2nd Edition), CRC Press.
- **Rudolf Kremers**, *Level Design: Concept, Theory, and Practice*, A K Peters/CRC Press.
- **Valve, Ubisoft, Naughty Dog, Arkane Studios, FromSoftware** — *Industry Level Design Methodologies & GDC Publications*.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE). PRs, feedback, and additions are warmly welcomed!
