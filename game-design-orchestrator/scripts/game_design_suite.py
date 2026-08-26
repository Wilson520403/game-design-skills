#!/usr/bin/env python3
"""
Game Design Skills Suite: Unified Central CLI & Pipeline Orchestrator 🌐
游戏设计套件统一中枢调度器与全流程流水线执行引擎。

支持快速子命令分发、管道流转、Schema 契约校验以及一键端到端全景设计推演。

Usage:
    # 1. 统一代理执行各专业子技能工具
    python game_design_suite.py feel --height 3.5 --apex_time 0.38 --render-ascii
    python game_design_suite.py metrics --preset fps_3a --jump_arc
    python game_design_suite.py economy --dice "4d6k3"
    python game_design_suite.py lens --bundle combat_slump --export-md
    python game_design_suite.py triage

    # 2. 管道式双向数据消费 (Unix Pipe Flow)
    python game_design_suite.py feel --height 3.5 --export-yaml | python game_design_suite.py metrics --from-payload -

    # 3. 契约格式验证
    python game_design_suite.py validate contract_sample.yaml

    # 4. 端到端全景设计流水线自动化推演
    python game_design_suite.py pipeline --concept "磁力钩爪废墟探险" --verb "磁力钩爪" --preset souls_arpg --export-md
"""

import argparse
import json
import math
import os
import sys
from typing import Dict, Any, List, Optional

# 确保在 Windows 控制台下正确输出 UTF-8
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# 导入 4 大技能模块
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
candidate_bases = [
    BASE_DIR,
    os.path.abspath(os.path.join(BASE_DIR, "..")),
    os.path.abspath(os.path.join(BASE_DIR, "..", "..")),
]
for base in candidate_bases:
    for skill_name in ["art-of-game-design", "nintendo-game-design", "game-design-workshop", "level-design-craft"]:
        script_dir = os.path.join(base, skill_name, "scripts")
        if os.path.isdir(script_dir) and script_dir not in sys.path:
            sys.path.insert(0, script_dir)


from lens_picker import (
    find_lenses, format_markdown as format_lens_md, format_yaml_payload as format_lens_yaml,
    LENSES_DB, SYNERGY_BUNDLES, find_bundle, find_related_lenses, evaluate_balance_rubric,
    run_triage_wizard, parse_payload_data as parse_lens_payload
)
from game_feel_calculator import (
    solve_jump_kinematics, solve_horizontal_kinematics, calculate_tolerances,
    render_ascii_jump_trajectory, generate_unity_csharp, generate_godot_gdscript,
    generate_unreal_cpp, generate_yaml_payload as generate_feel_yaml,
    parse_payload_data as parse_feel_payload
)
from prob_and_economy_sim import (
    simulate_single_dice, simulate_versus_dice, simulate_economy,
    simulate_multiplayer_economy, generate_pipeline_yaml_payload as generate_workshop_yaml,
    parse_payload_data as parse_workshop_payload
)
from level_metrics_and_pacing import (
    calculate_rld_metrics, analyze_pacing_curve, solve_jump_arc_metrics,
    render_ascii_jump_arc, solve_reaction_distance, generate_unity_csharp_gizmo,
    generate_pipeline_yaml_payload as generate_level_yaml, PRESETS,
    parse_payload_data as parse_level_payload
)


# ==============================================================================
# 1. 契约验证器 (Pipeline Schema Validator)
# ==============================================================================

VALID_PAYLOAD_TYPES = {
    "ConceptAndFormalElements": {
        "required_fields": ["payload_type", "version", "high_concept", "formal_elements"],
        "description": "契约 1: 梦工厂概念与形式元素载荷"
    },
    "ToyAndKinematics": {
        "required_fields": ["payload_type", "version", "toy_verb", "kinematics_parameters"],
        "description": "契约 2: 任天堂单页玩具与手感动力学载荷"
    },
    "SpatialTopologyAndEncounters": {
        "required_fields": ["payload_type", "version", "topology_type", "metrics_standards"],
        "description": "契约 3: 关卡工坊空间拓扑与遭遇战度量载荷"
    },
    "FullSystemAudit": {
        "required_fields": ["payload_type", "version", "active_lenses", "elemental_tetrad_balance"],
        "description": "契约 4: 透镜之书全系统体检与平衡载荷"
    }
}


def validate_payload(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    零第三方依赖校验数据载荷是否符合 PIPELINE_ROUTING 契约规范
    """
    if not isinstance(data, dict):
        return {"valid": False, "error": "载荷根对象必须为字典映射结构 (Map/Dict)"}

    p_type = data.get("payload_type")
    if not p_type:
        return {"valid": False, "error": "缺少关键字段 'payload_type'"}

    if p_type not in VALID_PAYLOAD_TYPES:
        return {
            "valid": False,
            "error": f"未知契约类型 '{p_type}'。支持的类型: {list(VALID_PAYLOAD_TYPES.keys())}"
        }

    spec = VALID_PAYLOAD_TYPES[p_type]
    missing = [f for f in spec["required_fields"] if f not in data]
    if missing:
        return {
            "valid": False,
            "error": f"契约 [{p_type}] 缺少必填字段: {missing}"
        }

    return {
        "valid": True,
        "payload_type": p_type,
        "version": data.get("version", "1.0"),
        "description": spec["description"]
    }


# ==============================================================================
# 2. 全景端到端自动化流水线引擎 (End-to-End Pipeline Engine)
# ==============================================================================

def run_full_pipeline(
    concept: str = "磁力钩爪废墟探险 (Magnetic Hook Ruins)",
    verb: str = "磁力钩爪 (Magnetic Hook)",
    preset_name: str = "souls_arpg",
    jump_height: float = 3.5,
    apex_time: float = 0.38,
    speed: float = 8.0,
    pacing_curve: Optional[List[int]] = None,
    rubric_scores: Optional[List[float]] = None
) -> Dict[str, Any]:
    """
    按顺序执行 4 大阶段并生成跨技能全套数据产物
    """
    if pacing_curve is None:
        pacing_curve = [25, 60, 85, 20, 65, 95, 30]
    if rubric_scores is None:
        rubric_scores = [4.0, 3.5, 4.5, 4.0, 3.0, 4.0, 4.5, 4.0, 3.0, 4.0, 3.5, 4.0]

    # 阶段 1: 梦工厂形式元素推演
    workshop_payload_str = generate_workshop_yaml(
        high_concept=concept,
        players="单人探索与异步血迹",
        primary_obj="收集古代能量核心并点亮废墟灯塔",
        rules=["钩爪只能吸附导电磁铁表面", "耐力耗尽将失去吸附力"],
        resources=["生命值", "磁力电池", "遗迹水晶"],
        hypotheses=["在纯白盒场景中，磁力钩爪吸附与弹射是否具有直觉的物理快感？"]
    )

    # 阶段 2: 任天堂手感动力学
    k_vert = solve_jump_kinematics(jump_height, apex_time, 1.8)
    k_horiz = solve_horizontal_kinematics(speed, 0.15, 0.12, 0.65)
    tolerances = calculate_tolerances(60)
    feel_payload_str = generate_feel_yaml(k_vert, k_horiz, tolerances, verb)

    # 阶段 3: 关卡工坊空间度量与遭遇战
    metrics = calculate_rld_metrics(height=1.8, preset_name=preset_name)
    jump_arc = solve_jump_arc_metrics(
        jump_velocity=k_vert["jump_velocity"],
        gravity_up=k_vert["gravity_up"],
        gravity_down=k_vert["gravity_down"],
        speed=speed
    )
    pacing_analysis = analyze_pacing_curve(pacing_curve)
    level_payload_str = generate_level_yaml(metrics, pacing_analysis, jump_arc, f"Wide-Linear Hub for {concept}")

    # 阶段 4: 透镜之书全系统体检
    selected_lenses = find_lenses(ids=[1, 8, 21, 31, 35, 37, 43, 44])
    rubric_eval = evaluate_balance_rubric(rubric_scores)
    lens_payload_str = format_lens_yaml(selected_lenses)

    return {
        "concept": concept,
        "toy_verb": verb,
        "preset": preset_name,
        "stage1_workshop": {
            "payload_yaml": workshop_payload_str
        },
        "stage2_nintendo": {
            "vertical": k_vert,
            "horizontal": k_horiz,
            "tolerances": tolerances,
            "payload_yaml": feel_payload_str
        },
        "stage3_level": {
            "metrics": metrics,
            "jump_arc": jump_arc,
            "pacing": pacing_analysis,
            "payload_yaml": level_payload_str
        },
        "stage4_schell": {
            "lenses": selected_lenses,
            "balance_rubric": rubric_eval,
            "payload_yaml": lens_payload_str
        }
    }


def render_pipeline_markdown_report(data: Dict[str, Any]) -> str:
    """
    生成端到端全景游戏设计策划与体检报告 (Markdown)
    """
    s2 = data["stage2_nintendo"]
    s3 = data["stage3_level"]
    s4 = data["stage4_schell"]

    md = f"""# 🎮 全景游戏设计工程报告: 《{data['concept']}》

> 本报告由 **Game Design Skills Suite** 全自动端到端协同总线流转生成，集成 Tracy Fullerton 形式元素、任天堂手感动力学、理性关卡度量衡与 Jesse Schell 113 透镜审查。

---

## 🧭 阶段 1：核心概念与形式元素 (Game Design Workshop)
- **High Concept**: {data['concept']}
- **核心玩具动词**: 【{data['toy_verb']}】
- **品类基准风格**: `{data['preset']}`

---

## 🍄 阶段 2：单页玩具与手感动力学 (Nintendo Game Feel)
- **垂直动力学**:
  - 最大跳跃高度: `{s2['vertical']['height']:.2f} m` | 上升时间: `{s2['vertical']['apex_time']:.2f} s` | 下落倍率: `{s2['vertical']['fall_multiplier']:.1f}x`
  - 起跳初速度 $V_0$: `{s2['vertical']['jump_velocity']:.2f} m/s` | 上升重力: `{s2['vertical']['gravity_up']:.2f} m/s²` | 下落重力: `{s2['vertical']['gravity_down']:.2f} m/s²`
- **水平惯性与急刹**:
  - 最大跑速: `{s2['horizontal']['max_speed']:.2f} m/s` | 急刹停稳距离: `{s2['horizontal']['skid_distance']:.2f} m`
- **隐性输入容错 (@ 60 FPS)**:
  - 土狼时间: `{s2['tolerances']['coyote_time_ms']:.1f} ms` ({s2['tolerances']['coyote_time_frames']} 帧)
  - 输入缓冲: `{s2['tolerances']['input_buffer_ms']:.1f} ms` ({s2['tolerances']['input_buffer_frames']} 帧)
  - 命中顿挫 (Hitstop): 轻击 `{s2['tolerances']['light_hitstop_frames']} 帧` / 重击 `{s2['tolerances']['heavy_hitstop_frames']} 帧`

---

## 🏛️ 阶段 3：空间拓扑与理性度量 (Level Design Craft)
- **空间白模度量衡 (RLD Metrics)**:
  - 角色身高: `{s3['metrics']['player_height']:.2f} m` | 胶囊体半径: `{s3['metrics']['capsule_radius']:.2f} m`
  - 全身掩体: `{s3['metrics']['high_cover']:.2f} m` | 半身掩体: `{s3['metrics']['low_cover']:.2f} m`
  - 单人门洞: `{s3['metrics']['door_width_single']:.2f} m` | 交火走廊: `{s3['metrics']['combat_corridor_width']:.2f} m`
- **跳跃抛物线与平台间距**:
  - 安全平台跨度 (80% 容错带): `{s3['jump_arc']['span_safe']:.2f} m`
  - 极限跳跃跨度 (100% 极限): `{s3['jump_arc']['span_normal']:.2f} m` (冲刺跨度: `{s3['jump_arc']['span_sprint']:.2f} m`)
- **遭遇战心流与张力锯齿波 (Sawtooth Pacing)**:
  - 序列: `{s3['pacing']['tensions']}`
  - 评估结论: {'✅ 心流波形健康（波峰-呼吸-递进）' if s3['pacing']['is_healthy'] else '⚠️ 存在局部心流警告'}

---

## 🔮 阶段 4：113 透镜与 12 维平衡体检 (Art of Game Design)
- **激活穿透透镜**: {", ".join([f"#{l['id']} {l['name_cn']}" for l in s4['lenses']])}
- **12 维平衡雷达评分**:
  - 平均得分: `{s4['balance_rubric']['average_score']:.2f} / 5.0` | 高危失衡项: `{s4['balance_rubric']['high_risk_count']} 项`

---

## 📦 流水线四阶段数据载荷 (Payload Contracts)
1. **Contract 1 (Concept & Formal Elements)**:
```yaml
{data['stage1_workshop']['payload_yaml']}
```

2. **Contract 2 (Toy & Kinematics)**:
```yaml
{data['stage2_nintendo']['payload_yaml']}
```

3. **Contract 3 (Spatial Topology & Encounters)**:
```yaml
{data['stage3_level']['payload_yaml']}
```

4. **Contract 4 (Full System Audit)**:
```yaml
{data['stage4_schell']['payload_yaml']}
```
"""
    return md


# ==============================================================================
# 3. 主 CLI 调度入口 (Master CLI Entrypoint)
# ==============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Game Design Skills Suite: Central Orchestrator & Multi-Tool Dispatcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
子命令示例 (Subcommand Examples):
  python game_design_suite.py feel --height 3.5 --speed 8.0 --render-ascii
  python game_design_suite.py metrics --preset fps_3a --jump_arc
  python game_design_suite.py economy --dice "4d6k3"
  python game_design_suite.py lens --bundle combat_slump --export-md
  python game_design_suite.py triage
  python game_design_suite.py pipeline --concept "磁力钩爪废墟" --verb "磁力钩爪"
  python game_design_suite.py validate contract.yaml
"""
    )

    subparsers = parser.add_subparsers(dest="subcommand", help="选择操作子命令")

    # 1. pipeline
    p_pipe = subparsers.add_parser("pipeline", help="运行端到端跨技能全景流水线推演")
    p_pipe.add_argument("--concept", type=str, default="磁力钩爪废墟探险", help="游戏核心概念名称")
    p_pipe.add_argument("--verb", type=str, default="磁力钩爪 (Magnetic Hook)", help="核心物理玩具动词")
    p_pipe.add_argument("--preset", choices=list(PRESETS.keys()), default="souls_arpg", help="预设品类")
    p_pipe.add_argument("--height", type=float, default=3.5, help="跳跃高度 (米)")
    p_pipe.add_argument("--apex_time", type=float, default=0.38, help="上升时间 (秒)")
    p_pipe.add_argument("--speed", type=float, default=8.0, help="奔跑速度 (m/s)")
    p_pipe.add_argument("--pacing", type=str, default="25,60,85,20,65,95,30", help="锯齿张力序列")
    p_pipe.add_argument("--rubric", type=str, default="4,3.5,4.5,4,3,4,4.5,4,3,4,3.5,4", help="12 维平衡打分")
    p_pipe.add_argument("--export-md", action="store_true", help="输出 Markdown 全景设计报告")
    p_pipe.add_argument("--export-json", action="store_true", help="输出 JSON 数据包")
    p_pipe.add_argument("--export-yaml", action="store_true", help="输出 YAML 契约包")

    # 2. validate
    p_val = subparsers.add_parser("validate", help="校验 YAML/JSON 契约数据是否合法")
    p_val.add_argument("file", type=str, help="待校验文件路径或 '-' (stdin)")

    # 3. feel (代理 nintendo-game-design)
    p_feel = subparsers.add_parser("feel", help="任天堂手感动力学计算器")
    p_feel.add_argument("--height", "-H", type=float, default=3.5, help="跳跃高度")
    p_feel.add_argument("--apex_time", "-T", type=float, default=0.38, help="到达最高点时间")
    p_feel.add_argument("--fall_multiplier", "-F", type=float, default=1.8, help="下落重力倍率")
    p_feel.add_argument("--speed", "-S", type=float, default=8.0, help="奔跑速度")
    p_feel.add_argument("--render-ascii", action="store_true", help="绘制 ASCII 曲线")
    p_feel.add_argument("--from-payload", "-i", type=str, help="载入上游契约")
    p_feel.add_argument("--export-code", choices=["unity", "godot", "unreal", "none"], default="none", help="生成引擎代码")
    p_feel.add_argument("--export-yaml", action="store_true", help="导出 YAML")
    p_feel.add_argument("--export-json", action="store_true", help="导出 JSON")

    # 4. metrics (代理 level-design-craft)
    p_met = subparsers.add_parser("metrics", help="理性关卡度量与心流分析器")
    p_met.add_argument("--preset", choices=list(PRESETS.keys()), help="预设品类")
    p_met.add_argument("--player_height", "-H", type=float, default=1.80, help="主角身高")
    p_met.add_argument("--pacing_curve", "-P", type=str, help="张力序列")
    p_met.add_argument("--jump_arc", action="store_true", help="计算跳跃抛物线")
    p_met.add_argument("--from-payload", "-i", type=str, help="载入上游契约")
    p_met.add_argument("--export-code", choices=["unity", "none"], default="none", help="导出 Unity Gizmos")
    p_met.add_argument("--export-yaml", action="store_true", help="导出 YAML")
    p_met.add_argument("--export-json", action="store_true", help="导出 JSON")

    # 5. economy (代理 game-design-workshop)
    p_eco = subparsers.add_parser("economy", help="掷骰概率与虚拟经济推演")
    p_eco.add_argument("--dice", "-d", type=str, help="掷骰表达式 (如 '4d6k3', '1d20adv vs 1d20')")
    p_eco.add_argument("--trials", "-t", type=int, default=10000, help="模拟试验次数")
    p_eco.add_argument("--economy-sim", action="store_true", help="单人经济推演")
    p_eco.add_argument("--economy-multiplayer", action="store_true", help="多人经济对抗与基尼系数监测")
    p_eco.add_argument("--from-payload", "-i", type=str, help="载入上游契约")
    p_eco.add_argument("--export-yaml", action="store_true", help="导出 YAML")
    p_eco.add_argument("--export-json", action="store_true", help="导出 JSON")

    # 6. lens (代理 art-of-game-design)
    p_len = subparsers.add_parser("lens", help="113 透镜检索与 12 维平衡打分")
    p_len.add_argument("--bundle", "-b", type=str, help="调用特战小队")
    p_len.add_argument("--tag", "-t", type=str, help="按病灶标签筛选")
    p_len.add_argument("--query", "-q", type=str, help="按关键词搜索")
    p_len.add_argument("--id", nargs="+", type=int, help="按透镜编号查询")
    p_len.add_argument("--rubric-eval", type=str, help="12 维平衡打分")
    p_len.add_argument("--from-payload", "-i", type=str, help="载入上游契约")
    p_len.add_argument("--export-md", action="store_true", help="导出 Markdown")
    p_len.add_argument("--export-yaml", action="store_true", help="导出 YAML")
    p_len.add_argument("--export-json", action="store_true", help="导出 JSON")

    # 7. triage
    subparsers.add_parser("triage", help="启动交互式设计病灶问诊向导")

    args = parser.parse_args()

    if not args.subcommand:
        parser.print_help()
        return

    # 执行 pipeline
    if args.subcommand == "pipeline":
        try:
            pacing_vals = [int(x.strip()) for x in args.pacing.split(",") if x.strip()]
        except ValueError:
            print("❌ 参数错误: --pacing 必须是逗号分隔的整数序列，例如 '25,60,85,20,65,95,30'")
            sys.exit(1)

        try:
            rubric_vals = [float(x.strip()) for x in args.rubric.split(",") if x.strip()]
            if len(rubric_vals) != 12:
                print(f"❌ 参数错误: --rubric 必须包含 12 个维度的打分 (当前收到 {len(rubric_vals)} 个)")
                sys.exit(1)
        except ValueError:
            print("❌ 参数错误: --rubric 必须是逗号分隔的数值序列 (1.0 ~ 5.0)，例如 '4,3.5,4.5,4,3,4,4.5,4,3,4,3.5,4'")
            sys.exit(1)

        data = run_full_pipeline(
            concept=args.concept,
            verb=args.verb,
            preset_name=args.preset,
            jump_height=args.height,
            apex_time=args.apex_time,
            speed=args.speed,
            pacing_curve=pacing_vals,
            rubric_scores=rubric_vals
        )

        if args.export_json:
            print(json.dumps(data, indent=2, ensure_ascii=False, default=str))
        elif args.export_yaml:
            print(f"# {data['concept']} Pipeline Bundle")
            print(data["stage1_workshop"]["payload_yaml"])
            print("---")
            print(data["stage2_nintendo"]["payload_yaml"])
            print("---")
            print(data["stage3_level"]["payload_yaml"])
            print("---")
            print(data["stage4_schell"]["payload_yaml"])
        else:
            print(render_pipeline_markdown_report(data))
        return

    # 执行 validate
    if args.subcommand == "validate":
        try:
            raw_data = parse_level_payload(args.file)
        except Exception as e:
            print(f"❌ 读取文件失败: {e}")
            sys.exit(1)
        res = validate_payload(raw_data)
        if res["valid"]:
            print(f"✅ 契约校验通过！[{res['payload_type']} (v{res['version']}) - {res['description']}]")
        else:
            print(f"❌ 契约校验失败: {res['error']}")
            sys.exit(1)
        return

    # 执行 triage
    if args.subcommand == "triage":
        run_triage_wizard(interactive=True)
        return

    # 代理 feel
    if args.subcommand == "feel":
        try:
            k_v = solve_jump_kinematics(args.height, args.apex_time, args.fall_multiplier)
            k_h = solve_horizontal_kinematics(args.speed)
            tol = calculate_tolerances(60)
        except ValueError as e:
            print(f"❌ 参数计算错误: {e}")
            sys.exit(1)

        if args.from_payload:
            p = parse_feel_payload(args.from_payload)
            if p:
                kp = p.get("kinematics_parameters", {})
                if "jump_height" in kp:
                    k_v = solve_jump_kinematics(float(kp["jump_height"]), float(kp.get("time_to_apex", 0.38)))
        if args.export_yaml:
            print(generate_feel_yaml(k_v, k_h, tol))
        elif args.export_json:
            print(json.dumps({"vertical": k_v, "horizontal": k_h, "tolerances": tol}, indent=2, ensure_ascii=False))
        elif args.export_code == "unity":
            print(generate_unity_csharp(k_v, k_h, tol))
        elif args.export_code == "godot":
            print(generate_godot_gdscript(k_v, k_h, tol))
        elif args.export_code == "unreal":
            print(generate_unreal_cpp(k_v, k_h, tol))
        else:
            print(f"🍄 目标跳跃初速度: {k_v['jump_velocity']:.2f} m/s | 上升重力: {k_v['gravity_up']:.2f} m/s² | 下落重力: {k_v['gravity_down']:.2f} m/s²")
            if args.render_ascii:
                print(render_ascii_jump_trajectory(k_v, k_h))
        return

    # 代理 metrics
    if args.subcommand == "metrics":
        try:
            m = calculate_rld_metrics(args.player_height, args.preset)
        except Exception as e:
            print(f"❌ 度量计算错误: {e}")
            sys.exit(1)

        arc = None
        if args.jump_arc:
            arc = solve_jump_arc_metrics(speed=8.0)
        pacing = None
        if args.pacing_curve:
            try:
                pacing = analyze_pacing_curve([int(x.strip()) for x in args.pacing_curve.split(",") if x.strip()])
            except ValueError:
                print("❌ 参数错误: --pacing_curve 必须是逗号分隔的整数序列 (0 ~ 100)")
                sys.exit(1)

        if args.from_payload:
            p = parse_level_payload(args.from_payload)
            if p:
                kp = p.get("kinematics_parameters") or p.get("jump_kinematics") or {}
                vert = kp.get("vertical", {}) if isinstance(kp.get("vertical"), dict) else kp
                horiz = kp.get("horizontal", {}) if isinstance(kp.get("horizontal"), dict) else kp
                jump_h = vert.get("jump_height_m") or vert.get("jump_height") or kp.get("jump_height")
                apex_t = vert.get("time_to_apex_s") or vert.get("time_to_apex") or kp.get("time_to_apex") or 0.38
                spd = horiz.get("max_speed_mps") or horiz.get("max_speed") or horiz.get("speed") or kp.get("speed") or 8.0
                if jump_h is not None:
                    arc = solve_jump_arc_metrics(jump_height=float(jump_h), time_to_apex=float(apex_t), speed=float(spd))
        if args.export_yaml:
            print(generate_level_yaml(m, pacing, arc))
        elif args.export_json:
            print(json.dumps({"metrics": m, "jump_arc": arc, "pacing": pacing}, indent=2, ensure_ascii=False))
        elif args.export_code == "unity":
            print(generate_unity_csharp_gizmo(m, arc))
        else:
            print(f"📐 掩体标准: 全身={m['high_cover']:.2f}m / 半身={m['low_cover']:.2f}m | 走廊净宽={m['combat_corridor_width']:.2f}m")
            if arc:
                print(f"🦘 安全跳跃间距: {arc['span_safe']:.2f}m (极限 {arc['span_normal']:.2f}m)")
        return

    # 代理 economy
    if args.subcommand == "economy":
        if args.dice:
            try:
                if "vs" in args.dice.lower():
                    p1, _, p2 = args.dice.partition("vs")
                    res = simulate_versus_dice(p1.strip(), p2.strip(), args.trials)
                    print(f"⚔️ 对抗掷骰: [{res['expr_a']}] 胜率 {res['win_rate_a']:.2f}% | [{res['expr_b']}] 胜率 {res['win_rate_b']:.2f}%")
                else:
                    res = simulate_single_dice(args.dice, args.trials)
                    print(f"🎲 掷骰期望均值: {res['mean']:.2f} (极值: {res['min']}~{res['max']}, 中位数: {res['p50_median']:.1f})")
            except ValueError as e:
                print(f"❌ 掷骰模拟错误: {e}")
                sys.exit(1)
        elif args.economy_sim:
            hist = simulate_economy(100.0, 20.0, 0.0, 15.0, 25)
            print(f"💰 单人经济推演 25 轮结余: {hist[-1]['end']:.2f}")
        elif args.economy_multiplayer:
            players = [
                {"name": "A", "initial": 120.0, "source": 25.0, "growth": 0.06, "sink": 15.0},
                {"name": "B", "initial": 100.0, "source": 20.0, "growth": 0.02, "sink": 15.0},
            ]
            res = simulate_multiplayer_economy(players, 20)
            print(f"👥 多人经济终局基尼系数: {res['final_gini']:.3f}")
        return

    # 代理 lens
    if args.subcommand == "lens":
        if args.rubric_eval:
            try:
                scores = [float(x.strip()) for x in args.rubric_eval.split(",") if x.strip()]
                eval_res = evaluate_balance_rubric(scores)
                print(eval_res["formatted_text"])
            except ValueError as e:
                print(f"❌ 平衡打分评估错误: {e}")
                sys.exit(1)
            return
        selected = []
        if args.bundle:
            b_data = find_bundle(args.bundle)
            if b_data:
                selected = [l for l in LENSES_DB if l["id"] in b_data["lens_ids"]]
        elif args.id:
            selected = find_lenses(ids=args.id)
        elif args.tag or args.query:
            selected = find_lenses(tag=args.tag, query=args.query)
        else:
            selected = find_lenses(ids=[1, 8, 31])

        if args.export_yaml:
            print(format_lens_yaml(selected))
        elif args.export_md:
            print(format_lens_md(selected))
        elif args.export_json:
            print(json.dumps({"lenses": selected}, indent=2, ensure_ascii=False))
        else:
            for l in selected:
                print(f"【#{l['id']} {l['name_cn']}】: {l['questions'][0]}")
        return


if __name__ == "__main__":
    main()
