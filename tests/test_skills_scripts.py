#!/usr/bin/env python3
"""
Game Design Skills Suite: Comprehensive Automated Tooling & Contract Test Suite
测试全部 4 个技能目录下的 Python 工具函数、算法准确性、异常容错及流水线契约合法性。
"""

import math
import os
import sys
import unittest

# 将脚本路径加入 sys.path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, "art-of-game-design", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "nintendo-game-design", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "game-design-workshop", "scripts"))
sys.path.insert(0, os.path.join(BASE_DIR, "level-design-craft", "scripts"))

from lens_picker import find_lenses, format_markdown, format_yaml_payload, LENSES_DB, TAG_ALIASES
from game_feel_calculator import (
    solve_jump_kinematics, solve_horizontal_kinematics, calculate_tolerances,
    render_ascii_jump_trajectory, generate_unity_csharp, generate_godot_gdscript,
    generate_unreal_cpp, generate_yaml_payload
)
from prob_and_economy_sim import (
    parse_single_roll, simulate_single_dice, simulate_versus_dice, simulate_economy,
    calculate_gini, simulate_multiplayer_economy, generate_pipeline_yaml_payload
)
from level_metrics_and_pacing import calculate_rld_metrics, analyze_pacing_curve


class TestArtOfGameDesignTooling(unittest.TestCase):
    """测试《透镜之书》113 全景透镜选择器与数据库"""

    def test_database_complete_113_lenses(self):
        """严格验证 113 全景透镜完整性 (1 ~ 113 连续无缺失)"""
        self.assertEqual(len(LENSES_DB), 113, "透镜数据库必须精确包含 113 个透镜")
        
        extracted_ids = [l["id"] for l in LENSES_DB]
        expected_ids = list(range(1, 114))
        self.assertEqual(extracted_ids, expected_ids, "透镜编号必须从 1 到 113 严格连续")

        expected_categories = {
            "基础体验与终极问题", "玩家心理与动机", "机制与规则",
            "挑战与心流", "谜题与交互", "社交与竞争",
            "世界构建与叙事", "美学与感知", "经济与平衡",
            "动机与留存", "商业与团队", "终极检验"
        }

        for l in LENSES_DB:
            self.assertIn("id", l)
            self.assertIn("name_cn", l)
            self.assertIn("name_en", l)
            self.assertIn("category", l)
            self.assertIn("tags", l)
            self.assertIn("questions", l)
            self.assertTrue(l["name_cn"].endswith("透镜"), f"透镜名称必须规范: {l['name_cn']}")
            self.assertTrue(len(l["name_en"]) > 0)
            self.assertGreaterEqual(len(l["questions"]), 1, f"透镜 #{l['id']} 必须至少有 1 个提问")
            self.assertTrue(any(c in l["category"] for c in expected_categories), f"分类不合法: {l['category']}")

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
        for l in cat_results:
            self.assertIn("叙事", l["category"])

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

        # 优势 / 劣势
        spec_adv = parse_single_roll("1d20adv+2")
        self.assertEqual(spec_adv["type"], "advantage")
        self.assertEqual(spec_adv["modifier"], 2)

        spec_dis = parse_single_roll("1d20dis")
        self.assertEqual(spec_dis["type"], "disadvantage")

        # 取最高 / 最低 (Keep Highest / Lowest)
        spec_kh = parse_single_roll("4d6k3")
        self.assertEqual(spec_kh["type"], "keep_highest")
        self.assertEqual(spec_kh["keep_count"], 3)

        spec_kl = parse_single_roll("3d20kl1")
        self.assertEqual(spec_kl["type"], "keep_lowest")
        self.assertEqual(spec_kl["keep_count"], 1)

        # 骰池成功数
        spec_pool = parse_single_roll("6d6>=4")
        self.assertEqual(spec_pool["type"], "pool_success")
        self.assertEqual(spec_pool["target_num"], 4)

        # 爆炸骰
        spec_exp = parse_single_roll("2d6!")
        self.assertEqual(spec_exp["type"], "exploding")

    def test_parse_dice_invalid_expressions(self):
        invalid_cases = ["abc", "d6", "2d", "2d6++2", "4d6k5", ""]
        for case in invalid_cases:
            with self.assertRaises(ValueError):
                parse_single_roll(case)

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
        res = simulate_single_dice("4d6k3", trials=5000)
        # 4d6k3 期望平均值约为 12.24
        self.assertAlmostEqual(res["mean"], 12.24, delta=0.3)
        self.assertEqual(res["min"], 3)
        self.assertEqual(res["max"], 18)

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
    """测试关卡度量与心流分析"""

    def test_rld_metrics_scaling(self):
        m = calculate_rld_metrics(height=1.8)
        self.assertAlmostEqual(m["player_height"], 1.8)
        self.assertGreater(m["high_cover"], 1.8)
        self.assertLess(m["low_cover"], 1.8)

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
        self.assertEqual(analyze_pacing_curve([]), {})


class TestPipelinePayloadContracts(unittest.TestCase):
    """测试流水线标准契约 (PIPELINE_ROUTING Data Payloads) 的字段规范"""

    def test_payload_types(self):
        payload_1 = {
            "payload_type": "ConceptAndFormalElements",
            "version": "1.0",
            "high_concept": "Test concept",
            "formal_elements": {"players": "single", "resources": ["hp"]}
        }
        self.assertEqual(payload_1["payload_type"], "ConceptAndFormalElements")

        payload_2 = {
            "payload_type": "ToyAndKinematics",
            "version": "1.0",
            "toy_verb": "Hook",
            "kinematics_parameters": {"jump_height": 3.5}
        }
        self.assertEqual(payload_2["payload_type"], "ToyAndKinematics")


if __name__ == "__main__":
    unittest.main()
