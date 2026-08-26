#!/usr/bin/env python3
"""
Game Design Skills Suite: Automated Tooling Test Suite
测试全部 4 个技能目录下的 Python 工具函数与算法准确性。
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

from lens_picker import find_lenses, format_markdown, LENSES_DB
from game_feel_calculator import solve_jump_kinematics, calculate_tolerances, generate_unity_csharp, generate_godot_gdscript
from prob_and_economy_sim import parse_single_roll, simulate_single_dice, simulate_versus_dice, simulate_economy
from level_metrics_and_pacing import calculate_rld_metrics, analyze_pacing_curve


class TestArtOfGameDesignTooling(unittest.TestCase):
    """测试透镜选择器"""

    def test_database_integrity(self):
        self.assertGreater(len(LENSES_DB), 30)
        for l in LENSES_DB:
            self.assertIn("id", l)
            self.assertIn("name_cn", l)
            self.assertIn("name_en", l)
            self.assertIn("questions", l)
            self.assertGreater(len(l["questions"]), 0)

    def test_find_by_tag(self):
        combat_lenses = find_lenses(tag="combat")
        self.assertGreater(len(combat_lenses), 0)
        pacing_lenses = find_lenses(tag="pacing")
        self.assertGreater(len(pacing_lenses), 0)

    def test_find_by_query(self):
        curiosity_lenses = find_lenses(query="好奇")
        self.assertGreater(len(curiosity_lenses), 0)

    def test_markdown_export(self):
        sample = find_lenses(ids=[1, 8])
        md = format_markdown(sample)
        self.assertIn("透镜靶向问诊诊断卡", md)
        self.assertIn("#1", md)
        self.assertIn("#8", md)


class TestNintendoGameFeelTooling(unittest.TestCase):
    """测试任天堂手感动力学计算器"""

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

    def test_tolerances_at_60fps(self):
        tol = calculate_tolerances(fps=60)
        self.assertEqual(tol["fps"], 60)
        self.assertEqual(tol["coyote_time_frames"], 5)
        self.assertEqual(tol["input_buffer_frames"], 7)

    def test_code_generation(self):
        res = solve_jump_kinematics(3.5, 0.38, 1.8)
        tol = calculate_tolerances(60)
        csharp = generate_unity_csharp(res, tol)
        self.assertIn("MarioKinematicsController", csharp)
        self.assertIn("coyoteTime", csharp)

        gdscript = generate_godot_gdscript(res, tol)
        self.assertIn("CharacterBody2D", gdscript)
        self.assertIn("coyote_time", gdscript)


class TestGameDesignWorkshopTooling(unittest.TestCase):
    """测试概率与虚拟经济模拟器"""

    def test_parse_dice_expressions(self):
        num, faces, mod = parse_single_roll("3d6+2")
        self.assertEqual(num, 3)
        self.assertEqual(faces, 6)
        self.assertEqual(mod, 2)

        num, faces, mod = parse_single_roll("1d20-4")
        self.assertEqual(num, 1)
        self.assertEqual(faces, 20)
        self.assertEqual(mod, -4)

    def test_single_dice_simulation(self):
        res = simulate_single_dice("2d6", trials=5000)
        self.assertAlmostEqual(res["mean"], 7.0, delta=0.2)
        self.assertEqual(res["min"], 2)
        self.assertEqual(res["max"], 12)

    def test_versus_dice_simulation(self):
        res = simulate_versus_dice("1d20+5", "1d20", trials=5000)
        self.assertGreater(res["win_rate_a"], 55.0)

    def test_economy_simulation_flow(self):
        # 初始 100，产出 20，消耗 10，10 轮
        hist = simulate_economy(100.0, 20.0, 0.0, 10.0, 10)
        self.assertEqual(len(hist), 10)
        self.assertEqual(hist[-1]["end"], 200.0)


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


if __name__ == "__main__":
    unittest.main()
