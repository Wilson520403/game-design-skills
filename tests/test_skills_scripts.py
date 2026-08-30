#!/usr/bin/env python3
"""
Game Design Skills Suite: Comprehensive Automated Tooling & Contract Test Suite
测试全部 4 个技能目录下的 Python 工具函数、算法准确性、异常容错及流水线契约合法性。
"""

import json
import math
import os
import subprocess
import sys
import unittest

# 将脚本路径与根目录加入 sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)
sys.path.insert(0, os.path.join(BASE_DIR, "art-of-game-design", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "nintendo-game-design", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "game-design-workshop", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "level-design-craft", "scripts"))

from lens_picker import (
    find_lenses, format_markdown, format_yaml_payload, LENSES_DB,
    SYNERGY_BUNDLES, SYNERGY_GRAPH, find_bundle, find_related_lenses,
    evaluate_balance_rubric, run_triage_wizard, parse_payload_data as parse_lens_payload
)
from game_feel_calculator import (
    solve_jump_kinematics, solve_horizontal_kinematics, calculate_tolerances,
    render_ascii_jump_trajectory, generate_unity_csharp, generate_godot_gdscript,
    generate_unreal_cpp, generate_yaml_payload, parse_payload_data as parse_feel_payload
)
from prob_and_economy_sim import (
    parse_single_roll, simulate_single_dice, simulate_versus_dice, simulate_economy,
    calculate_gini, simulate_multiplayer_economy, generate_pipeline_yaml_payload,
    generate_economy_yaml_payload, parse_payload_data as parse_workshop_payload
)
from level_metrics_and_pacing import (
    calculate_rld_metrics, analyze_pacing_curve, solve_jump_arc_metrics,
    render_ascii_jump_arc, solve_reaction_distance, generate_unity_csharp_gizmo,
    generate_pipeline_yaml_payload as generate_level_yaml_payload, PRESETS,
    parse_payload_data as parse_level_payload
)
from game_design_suite import (
    validate_payload, run_full_pipeline, render_pipeline_markdown_report
)
from game_design_contracts import (
    PayloadError, dump_json, dump_yaml,
    parse_and_validate_payload, parse_payload_data, parse_payload_documents, validate_payload_documents,
)


class TestArtOfGameDesignTooling(unittest.TestCase):
    """测试《透镜之书》113 全景透镜选择器与数据库"""

    def test_database_complete_113_lenses(self):
        """严格验证 113 全景透镜完整性 (1 ~ 113 连续无缺失)"""
        self.assertEqual(len(LENSES_DB), 113, "透镜数据库必须精确包含 113 个透镜")
        
        extracted_ids = [lens["id"] for lens in LENSES_DB]
        expected_ids = list(range(1, 114))
        self.assertEqual(extracted_ids, expected_ids, "透镜编号必须从 1 到 113 严格连续")

        expected_categories = {
            "基础体验与终极问题", "玩家心理与动机", "机制与规则",
            "挑战与心流", "谜题与交互", "社交与竞争",
            "世界构建与叙事", "美学与感知", "经济与平衡",
            "动机与留存", "商业与团队", "终极检验"
        }

        for lens in LENSES_DB:
            self.assertIn("id", lens)
            self.assertIn("name_cn", lens)
            self.assertIn("name_en", lens)
            self.assertIn("category", lens)
            self.assertIn("tags", lens)
            self.assertIn("questions", lens)
            self.assertTrue(lens["name_cn"].endswith("透镜"), f"透镜名称必须规范: {lens['name_cn']}")
            self.assertTrue(len(lens["name_en"]) > 0)
            self.assertGreaterEqual(len(lens["questions"]), 1, f"透镜 #{lens['id']} 必须至少有 1 个提问")
            self.assertTrue(any(category in lens["category"] for category in expected_categories), f"分类不合法: {lens['category']}")

    def test_find_by_tag_and_aliases(self):
        """测试按病灶标签与别名检索"""
        combat_lenses = find_lenses(tag="combat")
        self.assertGreater(len(combat_lenses), 0)
        
        social_lenses = find_lenses(tag="social")
        self.assertGreater(len(social_lenses), 5)

        story_lenses = find_lenses(tag="story")
        self.assertGreater(len(story_lenses), 8)

        business_lenses = find_lenses(tag="business")
        self.assertGreater(len(business_lenses), 3)

    def test_find_by_category(self):
        """测试按大类检索"""
        cat_results = find_lenses(category="世界构建与叙事")
        self.assertGreaterEqual(len(cat_results), 10)
        for lens in cat_results:
            self.assertIn("叙事", lens["category"])

    def test_find_by_query(self):
        """测试关键词模糊检索"""
        curiosity_lenses = find_lenses(query="好奇")
        self.assertGreater(len(curiosity_lenses), 0)
        
        balance_lenses = find_lenses(query="平衡")
        self.assertGreater(len(balance_lenses), 0)

    def test_markdown_and_yaml_exports(self):
        """测试 Markdown 诊断卡与 YAML Payload 格式化"""
        sample = find_lenses(ids=[1, 8, 113])
        md = format_markdown(sample)
        self.assertIn("透镜靶向问诊诊断卡", md)
        self.assertIn("#1", md)
        self.assertIn("#8", md)
        self.assertIn("#113", md)

        yaml_str = format_yaml_payload(sample)
        self.assertIn("payload_type: FullSystemAudit", yaml_str)
        self.assertIn("#113", yaml_str)

    def test_synergy_bundles_validity(self):
        """测试 10 组透镜特战小队的完整性与检索"""
        self.assertEqual(len(SYNERGY_BUNDLES), 10, "必须定义 10 组经典场景透镜特战小队")
        for k, b in SYNERGY_BUNDLES.items():
            self.assertIn("name_cn", b)
            self.assertIn("description", b)
            self.assertIn("lens_ids", b)
            self.assertGreaterEqual(len(b["lens_ids"]), 3, f"特战小队 {k} 必须包含至少 3 个透镜")
            for lid in b["lens_ids"]:
                self.assertTrue(1 <= lid <= 113, f"透镜 ID #{lid} 超出 1~113 范围")

        # 测试别名查找
        combat_bundle = find_bundle("combat")
        self.assertIsNotNone(combat_bundle)
        self.assertEqual(combat_bundle["name_cn"], "战斗枯燥与手感迟滞特战队")

        # 测试 find_lenses 通过 bundle 参数查询
        lenses = find_lenses(bundle="onboarding_drop")
        self.assertGreaterEqual(len(lenses), 4)

    def test_synergy_graph_and_related_lenses(self):
        """测试透镜关联图谱与协同推荐"""
        for lid, related in SYNERGY_GRAPH.items():
            self.assertTrue(1 <= lid <= 113)
            for r_id in related:
                self.assertTrue(1 <= r_id <= 113)

        related_to_31 = find_related_lenses(31)
        self.assertGreater(len(related_to_31), 0)
        self.assertTrue(any(lens["id"] == 26 for lens in related_to_31))

    def test_evaluate_balance_rubric(self):
        """测试 12 维平衡打分评估与雷达报警"""
        scores = [4.0, 2.0, 5.0, 3.0, 2.0, 4.0, 3.0, 5.0, 2.0, 4.0, 3.0, 4.0]
        res = evaluate_balance_rubric(scores)
        self.assertEqual(res["high_risk_count"], 3)
        self.assertAlmostEqual(res["average_score"], 3.42, delta=0.01)
        self.assertIn("12 维游戏平衡雷达评估报告", res["formatted_text"])
        self.assertIn("严重失衡", res["formatted_text"])

        # 非法长度测试
        with self.assertRaises(ValueError):
            evaluate_balance_rubric([4.0, 3.0])

        # 非法分值测试
        with self.assertRaises(ValueError):
            evaluate_balance_rubric([6.0] * 12)

    def test_triage_wizard_non_interactive(self):
        """测试非交互式问诊向导安全执行"""
        res = run_triage_wizard(interactive=False)
        self.assertIsNone(res)



class TestNintendoGameFeelTooling(unittest.TestCase):
    """测试任天堂手感动力学计算器（垂直动力学、水平惯性急刹、多引擎代码与Payload生成）"""

    def test_jump_kinematics_math(self):
        height = 4.0
        apex_time = 0.4
        multiplier = 2.0

        res = solve_jump_kinematics(height, apex_time, multiplier)
        
        # 验证初速度 v0 = 2 * H / t = 2 * 4 / 0.4 = 20 m/s
        self.assertAlmostEqual(res["jump_velocity"], 20.0, places=2)
        # 验证上升重力 g_up = 2 * H / t^2 = 8 / 0.16 = 50 m/s^2
        self.assertAlmostEqual(res["gravity_up"], 50.0, places=2)
        # 验证下落重力 g_down = 50 * 2 = 100 m/s^2
        self.assertAlmostEqual(res["gravity_down"], 100.0, places=2)
        # 验证下落时间 t_fall = sqrt(2 * 4 / 100) = sqrt(0.08) approx 0.2828s
        self.assertAlmostEqual(res["fall_time"], math.sqrt(8.0 / 100.0), places=3)
        self.assertLess(res["fall_time"], res["apex_time"])

    def test_jump_kinematics_invalid_input(self):
        """验证非法垂直输入抛出异常"""
        with self.assertRaises(ValueError):
            solve_jump_kinematics(-1.0, 0.4)
        with self.assertRaises(ValueError):
            solve_jump_kinematics(3.0, 0.0)
        with self.assertRaises(ValueError):
            solve_jump_kinematics(3.0, 0.4, 0.0)

    def test_horizontal_kinematics_math(self):
        """测试水平奔跑、起步加速度与急刹滑行距离计算"""
        speed = 8.0
        acc_time = 0.2
        skid_time = 0.1
        air_ctrl = 0.7

        h = solve_horizontal_kinematics(speed, acc_time, skid_time, air_ctrl)
        self.assertAlmostEqual(h["acceleration"], 40.0, places=2) # 8 / 0.2 = 40
        self.assertAlmostEqual(h["skid_deceleration"], 80.0, places=2) # 8 / 0.1 = 80
        self.assertAlmostEqual(h["skid_distance"], 0.4, places=2) # 0.5 * 8 * 0.1 = 0.4
        self.assertAlmostEqual(h["air_control"], 0.7, places=2)

    def test_horizontal_kinematics_invalid_input(self):
        """验证非法水平输入抛出异常"""
        with self.assertRaises(ValueError):
            solve_horizontal_kinematics(0.0, 0.1, 0.1)
        with self.assertRaises(ValueError):
            solve_horizontal_kinematics(8.0, -0.1, 0.1)
        with self.assertRaises(ValueError):
            solve_horizontal_kinematics(8.0, 0.1, 0.1, 1.1)
        with self.assertRaises(ValueError):
            calculate_tolerances(0)

    def test_tolerances_multi_fps(self):
        """测试不同帧率下的容错换算"""
        for fps in [30, 60, 120]:
            tol = calculate_tolerances(fps=fps)
            self.assertEqual(tol["fps"], fps)
            self.assertGreater(tol["coyote_time_frames"], 0)
            self.assertGreater(tol["input_buffer_frames"], 0)
            self.assertGreater(tol["corner_slip_pixels"], 0)

    def test_ascii_trajectory_render(self):
        """测试 ASCII 跳跃轨迹渲染"""
        k_vert = solve_jump_kinematics(3.5, 0.38, 1.8)
        k_horiz = solve_horizontal_kinematics(8.0, 0.15, 0.12)
        ascii_art = render_ascii_jump_trajectory(k_vert, k_horiz)
        self.assertIn("高度 Y", ascii_art)
        self.assertIn("t_apex", ascii_art)
        self.assertIn("★", ascii_art)

    def test_multi_engine_code_generation(self):
        """测试 Unity / Godot / Unreal Engine 5 代码生成"""
        k_vert = solve_jump_kinematics(3.5, 0.38, 1.8)
        k_horiz = solve_horizontal_kinematics(8.0, 0.15, 0.12)
        tol = calculate_tolerances(60)

        csharp = generate_unity_csharp(k_vert, k_horiz, tol)
        self.assertIn("MarioKinematicsController", csharp)
        self.assertIn("skidDeceleration", csharp)
        self.assertIn("coyoteTime", csharp)

        gdscript = generate_godot_gdscript(k_vert, k_horiz, tol)
        self.assertIn("CharacterBody2D", gdscript)
        self.assertIn("skid_deceleration", gdscript)
        self.assertIn("coyote_time", gdscript)

        unreal_cpp = generate_unreal_cpp(k_vert, k_horiz, tol)
        self.assertIn("UCharacterMovementComponent", unreal_cpp)
        self.assertIn("BrakingDecelerationWalking", unreal_cpp)
        self.assertIn("JumpZVelocity", unreal_cpp)
        self.assertIn("AirControl", unreal_cpp)

    def test_yaml_payload_generation(self):
        """测试标准流水线契约 Payload 生成"""
        k_vert = solve_jump_kinematics(3.5, 0.38, 1.8)
        k_horiz = solve_horizontal_kinematics(8.0, 0.15, 0.12)
        tol = calculate_tolerances(60)
        payload = generate_yaml_payload(k_vert, k_horiz, tol, "Test Verb")
        self.assertIn("payload_type: ToyAndKinematics", payload)
        self.assertIn("toy_verb: \"Test Verb\"", payload)
        self.assertIn("skid_deceleration_mps2", payload)


class TestGameDesignWorkshopTooling(unittest.TestCase):
    """测试高级概率与虚拟经济模拟器"""

    def test_parse_dice_expressions(self):
        # 基础
        spec = parse_single_roll("3d6+2")
        self.assertEqual(spec["num_dice"], 3)
        self.assertEqual(spec["die_faces"], 6)
        self.assertEqual(spec["modifier"], 2)
        self.assertEqual(spec["type"], "standard")

        spec = parse_single_roll("1d20-4")
        self.assertEqual(spec["num_dice"], 1)
        self.assertEqual(spec["die_faces"], 20)
        self.assertEqual(spec["modifier"], -4)

        # 隐式单骰简写 (d20, d6+2, d100, D20, 带空格)
        spec_shorthand = parse_single_roll("d20")
        self.assertEqual(spec_shorthand["num_dice"], 1)
        self.assertEqual(spec_shorthand["die_faces"], 20)
        self.assertEqual(spec_shorthand["modifier"], 0)

        spec_space = parse_single_roll("d6 + 3")
        self.assertEqual(spec_space["num_dice"], 1)
        self.assertEqual(spec_space["die_faces"], 6)
        self.assertEqual(spec_space["modifier"], 3)

        spec_upper = parse_single_roll("D100")
        self.assertEqual(spec_upper["die_faces"], 100)

        # 优势 / 劣势 (支持 1d20adv 与 d20adv)
        spec_adv = parse_single_roll("1d20adv+2")
        self.assertEqual(spec_adv["type"], "advantage")
        self.assertEqual(spec_adv["modifier"], 2)

        spec_adv_short = parse_single_roll("d20adv")
        self.assertEqual(spec_adv_short["type"], "advantage")
        self.assertEqual(spec_adv_short["num_dice"], 1)

        spec_dis = parse_single_roll("1d20dis")
        self.assertEqual(spec_dis["type"], "disadvantage")

        # 取最高 / 最低 (Keep Highest / Lowest)
        spec_kh = parse_single_roll("4d6k3")
        self.assertEqual(spec_kh["type"], "keep_highest")
        self.assertEqual(spec_kh["keep_count"], 3)

        spec_kl = parse_single_roll("3d20kl1")
        self.assertEqual(spec_kl["type"], "keep_lowest")
        self.assertEqual(spec_kl["keep_count"], 1)

        # 骰池成功数 (支持 6d6>=4 与 d6>=4)
        spec_pool = parse_single_roll("6d6>=4")
        self.assertEqual(spec_pool["type"], "pool_success")
        self.assertEqual(spec_pool["target_num"], 4)

        spec_pool_short = parse_single_roll("d6>=4")
        self.assertEqual(spec_pool_short["num_dice"], 1)
        self.assertEqual(spec_pool_short["target_num"], 4)

        # 爆炸骰 (支持 2d6! 与 d6!)
        spec_exp = parse_single_roll("2d6!")
        self.assertEqual(spec_exp["type"], "exploding")

        spec_exp_short = parse_single_roll("d6!")
        self.assertEqual(spec_exp_short["num_dice"], 1)
        self.assertEqual(spec_exp_short["die_faces"], 6)

    def test_parse_dice_invalid_expressions(self):
        invalid_cases = ["abc", "2d", "2d6++2", "4d6k5", "4d6k0", "0d6", "d1", "6d6>=7", "d", ""]
        for case in invalid_cases:
            with self.assertRaises(ValueError):
                parse_single_roll(case)
        with self.assertRaises(ValueError):
            simulate_single_dice("1000d6", trials=100000, seed=1)

    def test_single_dice_simulation_and_percentiles(self):
        res = simulate_single_dice("2d6", trials=5000)
        self.assertAlmostEqual(res["mean"], 7.0, delta=0.25)
        self.assertEqual(res["min"], 2)
        self.assertEqual(res["max"], 12)
        self.assertIn("p10", res)
        self.assertIn("p50_median", res)
        self.assertIn("cdf_ge", res)
        self.assertAlmostEqual(res["p50_median"], 7.0, delta=1.0)

    def test_keep_highest_simulation(self):
        res = simulate_single_dice("4d6k3", trials=5000, seed=42)
        self.assertAlmostEqual(res["mean"], 12.24, delta=0.3)
        self.assertEqual(res["theoretical_min"], 3)
        self.assertEqual(res["theoretical_max"], 18)
        self.assertGreaterEqual(res["min"], res["theoretical_min"])
        self.assertLessEqual(res["max"], res["theoretical_max"])

    def test_pool_success_simulation(self):
        res = simulate_single_dice("6d6>=4", trials=5000)
        # 投掷 6 颗 D6，每颗 >=4 概率为 0.5，期望成功数为 3.0
        self.assertAlmostEqual(res["mean"], 3.0, delta=0.2)
        self.assertEqual(res["min"], 0)
        self.assertGreaterEqual(res["max"], 5)

    def test_versus_dice_simulation(self):
        res = simulate_versus_dice("1d20+5", "1d20", trials=5000)
        self.assertGreater(res["win_rate_a"], 55.0)

    def test_economy_simulation_flow(self):
        hist = simulate_economy(100.0, 20.0, 0.0, 10.0, 10)
        self.assertEqual(len(hist), 10)
        self.assertEqual(hist[-1]["end"], 200.0)
        with self.assertRaises(ValueError):
            simulate_economy(100.0, 20.0, 0.0, 10.0, 0)

    def test_gini_calculation(self):
        # 绝对平均: 基尼系数为 0
        self.assertAlmostEqual(calculate_gini([100, 100, 100, 100]), 0.0, places=2)
        # 极端不均: 基尼系数接近 1
        self.assertGreater(calculate_gini([1000, 1, 1, 1]), 0.6)

    def test_multiplayer_economy_simulation(self):
        players = [
            {"name": "A", "initial": 120.0, "source": 25.0, "growth": 0.05, "sink": 15.0},
            {"name": "B", "initial": 80.0, "source": 15.0, "growth": 0.0, "sink": 15.0},
        ]
        res = simulate_multiplayer_economy(players, rounds=15)
        self.assertEqual(res["rounds"], 15)
        self.assertGreater(res["final_wealths"]["A"], res["final_wealths"]["B"])
        self.assertGreater(res["final_gini"], 0.0)

    def test_pipeline_yaml_payload_generation(self):
        payload = generate_pipeline_yaml_payload()
        self.assertIn("payload_type: ConceptAndFormalElements", payload)
        self.assertIn("formal_elements:", payload)
        self.assertIn("hypotheses_to_test:", payload)


class TestLevelDesignCraftTooling(unittest.TestCase):
    """测试关卡度量、品类预设、跳跃抛物线动力学与心流分析"""

    def test_rld_metrics_scaling(self):
        m = calculate_rld_metrics(height=1.8)
        self.assertAlmostEqual(m["player_height"], 1.8)
        self.assertGreater(m["high_cover"], 1.8)
        self.assertLess(m["low_cover"], 1.8)

    def test_presets_completeness(self):
        """测试多品类预设的完整性与键值有效性"""
        expected_presets = ["fps_3a", "souls_arpg", "metroidvania_2d", "tactical_cqb"]
        for p in expected_presets:
            self.assertIn(p, PRESETS)
            m = calculate_rld_metrics(height=1.8, preset_name=p)
            self.assertEqual(m["player_height"], 1.8)
            self.assertGreater(m["high_cover"], m["low_cover"])
            self.assertGreater(m["combat_corridor_width"], m["door_width_single"])

        # 验证 souls_arpg 特有字段
        souls = calculate_rld_metrics(1.8, "souls_arpg")
        self.assertIn("dodge_roll_distance", souls)
        self.assertIn("narrow_plank_width", souls)

        # 验证 metroidvania_2d 特有字段
        metroid = calculate_rld_metrics(1.8, "metroidvania_2d")
        self.assertIn("wall_jump_gap_min", metroid)
        self.assertIn("one_way_platform_thickness", metroid)

    def test_jump_arc_metrics_calculation(self):
        """测试跳跃抛物线轨迹计算与平台间距"""
        arc = solve_jump_arc_metrics(
            jump_velocity=12.0,
            gravity_up=35.0,
            gravity_down=60.0,
            speed=8.0
        )
        self.assertAlmostEqual(arc["max_jump_height"], (12.0**2)/(2*35.0), places=2)
        self.assertAlmostEqual(arc["time_to_apex"], 12.0/35.0, places=3)
        self.assertGreater(arc["span_normal"], arc["span_safe"])
        self.assertGreater(arc["span_sprint"], arc["span_normal"])
        self.assertGreater(arc["span_drop_2m"], arc["span_normal"])

        # 渲染测试
        art = render_ascii_jump_arc(arc)
        self.assertIn("H_max", art)
        self.assertIn("安全宽容带", art)

    def test_jump_arc_from_nintendo_kinematics(self):
        """测试从任天堂风格的高度+滞空时间反推跳跃抛物线"""
        arc = solve_jump_arc_metrics(
            jump_height=3.5,
            time_to_apex=0.38,
            speed=8.0
        )
        self.assertAlmostEqual(arc["max_jump_height"], 3.5, places=2)
        self.assertAlmostEqual(arc["time_to_apex"], 0.38, places=2)

    def test_jump_arc_invalid_args(self):
        with self.assertRaises(ValueError):
            solve_jump_arc_metrics(jump_velocity=-5.0)

    def test_reaction_distance_calculation(self):
        """测试转角盲区反应视距"""
        res = solve_reaction_distance(speed=6.0, reaction_time=0.35)
        self.assertAlmostEqual(res["reaction_distance_m"], 2.1, places=2)
        self.assertGreater(res["safe_corner_buffer_m"], res["reaction_distance_m"])

    def test_unity_csharp_and_yaml_export(self):
        """测试 Unity C# Gizmo 与 Contract 3 YAML 生成"""
        m = calculate_rld_metrics(1.8, "fps_3a")
        arc = solve_jump_arc_metrics(12.0, 35.0, 60.0, 8.0)
        pacing = analyze_pacing_curve([25, 60, 85, 20, 65, 95, 30])

        csharp = generate_unity_csharp_gizmo(m, arc)
        self.assertIn("LevelMetricsGizmo", csharp)
        self.assertIn("OnDrawGizmos", csharp)
        self.assertIn("playerHeight", csharp)

        yaml_str = generate_level_yaml_payload(m, pacing, arc)
        self.assertIn("payload_type: SpatialTopologyAndEncounters", yaml_str)
        self.assertIn("jump_kinematics:", yaml_str)
        self.assertIn("Section_Encounter_Alpha", yaml_str)

    def test_pacing_curve_healthy(self):
        curve = [20, 60, 85, 25, 70, 95, 30]
        res = analyze_pacing_curve(curve)
        self.assertTrue(res["is_healthy"])
        self.assertEqual(len(res["warnings"]), 0)

    def test_pacing_curve_fatigue_warning(self):
        curve = [80, 85, 90, 85, 95]
        res = analyze_pacing_curve(curve)
        self.assertFalse(res["is_healthy"])
        self.assertTrue(any("疲劳轰炸" in w for w in res["warnings"]))

    def test_pacing_curve_anticlimax_warning(self):
        curve = [95, 40, 30, 20, 30]
        res = analyze_pacing_curve(curve)
        self.assertTrue(any("关卡高潮过早" in w for w in res["warnings"]))

    def test_pacing_curve_empty_or_edge(self):
        with self.assertRaises(ValueError):
            analyze_pacing_curve([])
        with self.assertRaises(ValueError):
            analyze_pacing_curve([-1, 200])

    def test_pacing_curve_flat_warning(self):
        """测试全局平淡无高潮心流预警"""
        flat_curve = [20, 30, 25, 35, 20]
        res = analyze_pacing_curve(flat_curve)
        self.assertFalse(res["is_healthy"])
        self.assertTrue(any("全局平淡预警" in w for w in res["warnings"]))

    def test_pacing_curve_erratic_spike(self):
        """测试断崖式张力跳变建议"""
        spike_curve = [15, 85, 30, 95]
        res = analyze_pacing_curve(spike_curve)
        self.assertTrue(any("断崖式张力跳变" in r for r in res["recommendations"]))


class TestPipelinePayloadContracts(unittest.TestCase):
    """测试流水线标准契约 (PIPELINE_ROUTING Data Payloads) 的字段规范与 Schema 校验"""

    def test_payload_types(self):
        workshop = parse_workshop_payload(generate_pipeline_yaml_payload(high_concept="Test concept"))
        feel = parse_feel_payload(generate_yaml_payload(
            solve_jump_kinematics(3.5, 0.38),
            solve_horizontal_kinematics(8.0, 0.15, 0.12),
            calculate_tolerances(60),
            "Hook",
        ))
        level = parse_level_payload(generate_level_yaml_payload(
            calculate_rld_metrics(1.8),
            analyze_pacing_curve([20, 60, 85, 25, 70, 95, 30]),
            solve_jump_arc_metrics(jump_height=3.5, time_to_apex=0.38, speed=8.0),
        ))
        audit = parse_lens_payload(format_yaml_payload(find_lenses(ids=[1, 8, 31])))
        for payload in [workshop, feel, level, audit]:
            result = validate_payload(payload)
            self.assertTrue(result["valid"], result.get("error"))

        self.assertEqual(workshop["payload_type"], "ConceptAndFormalElements")
        self.assertEqual(feel["version"], "1.1")
        self.assertIsInstance(level["encounter_arenas"], list)
        self.assertEqual(audit["payload_type"], "FullSystemAudit")

    def test_invalid_payload_validation(self):
        # 缺失 payload_type
        self.assertFalse(validate_payload({})["valid"])
        # 非法 payload_type
        self.assertFalse(validate_payload({"payload_type": "InvalidType"})["valid"])
        # 缺失必填字段
        self.assertFalse(validate_payload({"payload_type": "ToyAndKinematics"})["valid"])


class TestGameDesignSuiteAndBidirectionalFlow(unittest.TestCase):
    """测试根目录套件统一调度器 game_design_suite 与双向数据管道反序列化"""

    def test_bidirectional_payload_parsing(self):
        """测试从上游生成的 YAML 文本中反序列化并提取动力学参数"""
        yaml_str = """
payload_type: ToyAndKinematics
version: "1.1"
toy_verb: "磁力抓钩"
kinematics_parameters:
  horizontal:
    max_speed_mps: 9.5
  vertical:
    jump_height_m: 4.2
    time_to_apex_s: 0.35
    fall_multiplier: 2.0
"""
        parsed = parse_level_payload(yaml_str)
        self.assertEqual(parsed.get("payload_type"), "ToyAndKinematics")
        self.assertEqual(parsed.get("toy_verb"), "磁力抓钩")
        kp = parsed.get("kinematics_parameters", {})
        vert = kp.get("vertical", {})
        self.assertAlmostEqual(float(vert.get("jump_height_m")), 4.2)
        self.assertAlmostEqual(float(vert.get("time_to_apex_s")), 0.35)

    def test_run_full_pipeline_orchestration(self):
        """测试端到端跨技能流水线推演引擎"""
        res = run_full_pipeline(
            concept="星际轨道跑酷",
            verb="重力反转冲刺",
            preset_name="fps_3a",
            jump_height=4.0,
            apex_time=0.40,
            speed=9.0
        )
        self.assertEqual(res["concept"], "星际轨道跑酷")
        self.assertEqual(res["toy_verb"], "重力反转冲刺")
        self.assertIn("stage1_workshop", res)
        self.assertIn("stage2_nintendo", res)
        self.assertIn("stage3_level", res)
        self.assertIn("stage4_schell", res)
        stage1_goal = res["stage1_workshop"]["payload"]["formal_elements"]["primary_objective"]
        self.assertIn(stage1_goal, res["stage2_nintendo"]["payload"]["multi_solution_matrix"]["movement"])
        self.assertEqual(res["stage2_nintendo"]["input_contract"], res["stage1_workshop"]["payload"])
        self.assertEqual(res["stage3_level"]["input_contract"], res["stage2_nintendo"]["payload"])
        self.assertEqual(res["stage4_schell"]["input_contract"], res["stage3_level"]["payload"])

        # 检查 Markdown 报告格式化
        report = render_pipeline_markdown_report(res)
        self.assertIn("全景游戏设计工程报告: 《星际轨道跑酷》", report)
        self.assertIn("重力反转冲刺", report)
        self.assertIn("Contract 1", report)
        self.assertIn("Contract 2", report)
        self.assertIn("Contract 3", report)
        self.assertIn("Contract 4", report)


class TestGameDesignOrchestratorSkillStructure(unittest.TestCase):
    """测试 game-design-orchestrator 技能目录结构、SKILL.md 元数据与参考文档完整性"""

    def setUp(self):
        self.orchestrator_dir = os.path.join(BASE_DIR, "game-design-orchestrator")
        self.skill_md = os.path.join(self.orchestrator_dir, "SKILL.md")
        self.readme_en = os.path.join(self.orchestrator_dir, "README.md")
        self.readme_cn = os.path.join(self.orchestrator_dir, "README_CN.md")
        self.ref_dir = os.path.join(self.orchestrator_dir, "references")

    def test_orchestrator_files_exist(self):
        """验证协同中枢核心技能文件与文档存在"""
        self.assertTrue(os.path.isdir(self.orchestrator_dir), "game-design-orchestrator 目录必须存在")
        self.assertTrue(os.path.isfile(self.skill_md), "SKILL.md 必须存在")
        self.assertTrue(os.path.isfile(self.readme_en), "README.md 必须存在")
        self.assertTrue(os.path.isfile(self.readme_cn), "README_CN.md 必须存在")
        self.assertTrue(os.path.isdir(self.ref_dir), "references 目录必须存在")

    def test_skill_md_frontmatter_and_content(self):
        """验证 SKILL.md 遵循标准 YAML frontmatter 并且包含三模式工作流"""
        with open(self.skill_md, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertTrue(content.startswith("---"), "SKILL.md 必须以 YAML frontmatter 开头")
        self.assertIn("name: game-design-orchestrator", content)
        self.assertIn("description:", content)
        self.assertIn("模式 A：端到端全景流水线", content)
        self.assertIn("模式 B：多专家圆桌联合会诊", content)
        self.assertIn("模式 C：多 AI Agent 集群调度派发", content)
        self.assertIn("game_design_suite.py", content)

    def test_references_manuals_complete(self):
        """验证 3 篇核心协同参考手册齐全"""
        expected_refs = [
            "orchestration-protocol.md",
            "subagent-swarm-guide.md",
            "master-templates.md"
        ]
        for ref_name in expected_refs:
            ref_path = os.path.join(self.ref_dir, ref_name)
            self.assertTrue(os.path.isfile(ref_path), f"参考手册 {ref_name} 必须存在")
            with open(ref_path, "r", encoding="utf-8") as f:
                ref_content = f.read()
            self.assertGreater(len(ref_content), 200, f"手册 {ref_name} 内容必须充实")


class TestSharedContractsAndCliIntegration(unittest.TestCase):
    """验证共享契约层、真实 CLI 参数和跨进程管道。"""

    @staticmethod
    def run_cli(*args, input_text=None):
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        return subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "game_design_suite.py"), *args],
            cwd=BASE_DIR,
            input=input_text,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )

    def test_safe_yaml_roundtrip_preserves_lists_maps_and_quotes(self):
        payload = {
            "payload_type": "SpatialTopologyAndEncounters",
            "version": "1.1",
            "topology_type": 'Hub "A": #1',
            "metrics_standards": {
                "player_height": 1.8,
                "high_cover": 2.0,
                "low_cover": 1.0,
                "doorway_width": 1.2,
            },
            "encounter_arenas": [{
                "arena_id": 'Arena "Quoted"',
                "tension_score": 85,
                "flanking_routes": 3,
                "high_ground_perches": 2,
                "cooldown_valley_after": "20s # safe",
            }],
            "sawtooth_pacing_sequence": [25, 60, 85, 20],
        }
        serialized = dump_yaml(payload)
        self.assertEqual(parse_payload_data(serialized), payload)
        self.assertTrue(validate_payload(payload)["valid"])

    def test_duplicate_yaml_keys_are_rejected(self):
        with self.assertRaises(PayloadError):
            parse_payload_data("payload_type: ConceptAndFormalElements\npayload_type: ToyAndKinematics\n")

    def test_generated_yaml_lists_are_not_lost(self):
        workshop = parse_payload_data(generate_pipeline_yaml_payload())
        self.assertIsInstance(workshop["player_experience_goals"], list)
        self.assertIsInstance(workshop["formal_elements"]["core_rules"], list)
        level = parse_payload_data(generate_level_yaml_payload(
            calculate_rld_metrics(),
            analyze_pacing_curve([25, 60, 85, 20, 65, 95, 30]),
            solve_jump_arc_metrics(jump_height=3.5, time_to_apex=0.38, speed=8.0),
        ))
        self.assertIsInstance(level["encounter_arenas"], list)
        self.assertEqual(level["encounter_arenas"][0]["arena_id"], "Section_Encounter_Alpha")

    def test_multi_document_bundle_is_validated_in_order(self):
        result = self.run_cli("pipeline", "--concept", "Clockwork Garden", "--verb", "Rotate Time", "--export-yaml")
        self.assertEqual(result.returncode, 0, result.stderr)
        documents = parse_payload_documents(result.stdout)
        self.assertEqual([doc["payload_type"] for doc in documents], [
            "ConceptAndFormalElements", "ToyAndKinematics",
            "SpatialTopologyAndEncounters", "FullSystemAudit",
        ])
        validation = validate_payload_documents(documents, require_pipeline_order=True)
        self.assertTrue(validation["valid"], validation["error"])
        with self.assertRaises(PayloadError):
            parse_payload_data(result.stdout)

    def test_feel_contract_roundtrip_preserves_v11_values(self):
        producer = self.run_cli(
            "feel", "--height", "5", "--apex-time", "0.5", "--speed", "11",
            "--toy-verb", 'Hook "Deluxe"', "--export-yaml",
        )
        self.assertEqual(producer.returncode, 0, producer.stderr)
        consumer = self.run_cli("feel", "--from-payload", "-", "--export-json", input_text=producer.stdout)
        self.assertEqual(consumer.returncode, 0, consumer.stderr)
        parsed = json.loads(consumer.stdout)
        self.assertEqual(parsed["toy_verb"], 'Hook "Deluxe"')
        self.assertAlmostEqual(parsed["vertical"]["height"], 5.0)
        self.assertAlmostEqual(parsed["horizontal"]["max_speed"], 11.0)

    def test_unified_economy_supports_documented_parameters_and_json(self):
        result = self.run_cli(
            "economy", "--initial", "100", "--source", "25", "--sink", "18",
            "--rounds", "50", "--export-json",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        parsed = json.loads(result.stdout)
        self.assertEqual(parsed["parameters"]["rounds"], 50)
        self.assertEqual(len(parsed["history"]), 50)

    def test_uppercase_versus_and_seed_are_supported(self):
        first = self.run_cli("economy", "--dice", "1d20 VS 1d20", "--trials", "100", "--seed", "42", "--export-json")
        second = self.run_cli("economy", "--dice", "1d20 VS 1d20", "--trials", "100", "--seed", "42", "--export-json")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(json.loads(first.stdout), json.loads(second.stdout))

    def test_invalid_cli_inputs_are_clean_errors(self):
        cases = [
            ("economy", "--dice", "1d6", "--trials", "0"),
            ("feel", "--fps", "0"),
            ("metrics", "--pacing-curve=-1,200"),
        ]
        for args in cases:
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertIn("❌", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_pipeline_is_concept_driven_without_sample_hardcoding(self):
        result = self.run_cli(
            "pipeline", "--concept", "Cozy Bakery", "--verb", "Bake Bread",
            "--preset", "metroidvania_2d", "--export-yaml",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Cozy Bakery", result.stdout)
        self.assertIn("Bake Bread", result.stdout)
        self.assertNotIn("磁力电池", result.stdout)
        self.assertNotIn("钩爪只能吸附", result.stdout)
        documents = parse_payload_documents(result.stdout)
        self.assertEqual(documents[0]["high_concept"], "Cozy Bakery")
        self.assertIn("Bake Bread", documents[0]["formal_elements"]["primary_objective"])

    def test_strict_validator_rejects_wrong_types_and_versions(self):
        bad = {
            "payload_type": "ToyAndKinematics",
            "version": None,
            "toy_verb": 123,
            "kinematics_parameters": "not-a-map",
        }
        result = validate_payload(bad)
        self.assertFalse(result["valid"])
        self.assertGreaterEqual(len(result["errors"]), 1)

    def test_nested_orchestrator_launcher_uses_root_implementation(self):
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        result = subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "game-design-orchestrator", "scripts", "game_design_suite.py"), "economy", "--rounds", "2", "--export-json"],
            cwd=BASE_DIR,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(len(json.loads(result.stdout)["history"]), 2)


    def test_yaml_reserved_words_roundtrip_deterministically(self):
        for value in ("yes", "Yes", "NO", "on", "Off", "y", "N"):
            encoded = dump_yaml({"value": value})
            self.assertEqual(parse_payload_data(encoded)["value"], value)
            self.assertIn('"', encoded)

    def test_yaml_reserved_mapping_keys_are_quoted(self):
        encoded = dump_yaml({"yes": "no"})
        self.assertIn('"yes": "no"', encoded)
        self.assertEqual(parse_payload_data(encoded), {"yes": "no"})

    def test_duplicate_json_keys_are_rejected(self):
        with self.assertRaises(PayloadError):
            parse_payload_data('{"payload_type":"ConceptAndFormalElements","payload_type":"FullSystemAudit"}')

    def test_payload_consumers_reject_unknown_or_incomplete_contracts(self):
        for payload in ('{}', '{"payload_type":"Unknown","version":"9"}'):
            result = self.run_cli("feel", "--from-payload", "-", "--export-json", input_text=payload)
            self.assertEqual(result.returncode, 2)
            self.assertIn("❌", result.stderr)

    def test_cross_field_contract_invariants_are_enforced(self):
        bad_spatial = {
            "payload_type": "SpatialTopologyAndEncounters",
            "version": "1.1",
            "topology_type": "Impossible",
            "metrics_standards": {
                "player_height": 1.8,
                "high_cover": 0.5,
                "low_cover": 2.0,
                "doorway_width": 1.0,
                "jump_kinematics": {
                    "max_jump_height": 1.0,
                    "safe_span_m": 100.0,
                    "max_span_m": 2.0,
                    "sprint_span_m": 1.0,
                },
            },
            "encounter_arenas": [{
                "arena_id": "A",
                "tension_score": 50,
                "flanking_routes": 2.7,
                "high_ground_perches": 0,
                "cooldown_valley_after": "rest",
            }],
            "sawtooth_pacing_sequence": [20, 50, 80, 30],
        }
        result = validate_payload(bad_spatial)
        self.assertFalse(result["valid"])
        self.assertIn("high_cover", result["error"])
        self.assertIn("safe_span_m", result["error"])
        self.assertIn("integer", result["error"])

    def test_custom_fall_multiplier_survives_cli_pipeline(self):
        producer = self.run_cli("feel", "--fall-multiplier", "3", "--export-yaml")
        self.assertEqual(producer.returncode, 0, producer.stderr)
        consumer = self.run_cli("metrics", "--from-payload", "-", "--export-json", input_text=producer.stdout)
        self.assertEqual(consumer.returncode, 0, consumer.stderr)
        arc = json.loads(consumer.stdout)["jump_arc"]
        self.assertAlmostEqual(arc["fall_multiplier"], 3.0)
        self.assertAlmostEqual(arc["gravity_down"], arc["gravity_up"] * 3.0, delta=0.05)

    def test_economy_config_yaml_roundtrip_preserves_parameters(self):
        payload = generate_economy_yaml_payload(
            simulation_type="economy", initial=500, source=10, growth=0.02,
            sink=15, dynamic_sink=0.01, rounds=3,
        )
        parsed = parse_and_validate_payload(payload, {"EconomySimulationConfig"})
        self.assertEqual(parsed["parameters"]["initial"], 500)
        result = self.run_cli("economy", "--from-payload", "-", "--export-json", input_text=payload)
        self.assertEqual(result.returncode, 0, result.stderr)
        config = json.loads(result.stdout)["parameters"]
        self.assertEqual(config["rounds"], 3)
        self.assertEqual(config["initial"], 500.0)

    def test_pipeline_rubric_is_serialized_and_changes_lens_selection(self):
        healthy = run_full_pipeline("A", "Jump", rubric_scores=[5.0] * 12)
        risky_scores = [5.0] * 12
        risky_scores[2] = 1.0
        risky = run_full_pipeline("A", "Jump", rubric_scores=risky_scores)
        healthy_ids = {item["id"] for item in healthy["stage4_schell"]["lenses"]}
        risky_ids = {item["id"] for item in risky["stage4_schell"]["lenses"]}
        self.assertNotIn(37, healthy_ids)
        self.assertIn(37, risky_ids)
        audit = risky["stage4_schell"]["payload"]
        self.assertEqual(audit["version"], "1.1")
        self.assertEqual(len(audit["balance_rubric"]["dimensions"]), 12)

    def test_pacing_uses_last_peak_and_rejects_underspecified_curves(self):
        result = analyze_pacing_curve([20, 100, 80, 100])
        self.assertEqual(result["peak_node"], 4)
        self.assertFalse(any("高潮过早" in warning for warning in result["warnings"]))
        with self.assertRaises(ValueError):
            analyze_pacing_curve([50])

    def test_extreme_numeric_cli_inputs_fail_cleanly_and_json_is_strict(self):
        result = self.run_cli("feel", "--height", "1e308", "--apex-time", "1e-308")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Traceback", result.stderr)
        result = self.run_cli("metrics", "--player-height", "1e308", "--export-json")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("Infinity", result.stdout)
        with self.assertRaises(PayloadError):
            dump_json({"bad": float("inf")})

    def test_generated_unity_controller_recomputes_terminal_velocity(self):
        result = self.run_cli("feel", "--export-code", "unity")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("terminalVelocity = Mathf.Sqrt", result.stdout)

    def test_cli_version_and_underscore_aliases(self):
        version = self.run_cli("--version")
        self.assertEqual(version.returncode, 0, version.stderr)
        self.assertIn("1.2.0", version.stdout)
        aliased = self.run_cli("feel", "--render_ascii", "--export_json")
        self.assertEqual(aliased.returncode, 0, aliased.stderr)
        self.assertIn("vertical", json.loads(aliased.stdout))

    def test_root_and_specialized_feel_json_shapes_match(self):
        root_result = self.run_cli("feel", "--export-json")
        env = dict(os.environ)
        env["PYTHONIOENCODING"] = "utf-8"
        specialized = subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "nintendo-game-design", "scripts", "game_feel_calculator.py"), "--export-json"],
            cwd=BASE_DIR,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            env=env,
        )
        self.assertEqual(root_result.returncode, 0, root_result.stderr)
        self.assertEqual(specialized.returncode, 0, specialized.stderr)
        self.assertEqual(set(json.loads(root_result.stdout)), set(json.loads(specialized.stdout)))


if __name__ == "__main__":
    unittest.main()


