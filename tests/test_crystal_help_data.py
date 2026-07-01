import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

import main


class CrystalHelpDataTests(unittest.TestCase):
    def test_crystal_types_define_all_expected_variants(self):
        expected_ids = {"pink", "yellow", "blue", "mint", "peach", "lavender"}

        self.assertEqual(set(main.CRYSTAL_TYPES.keys()), expected_ids)
        for crystal_id, crystal_data in main.CRYSTAL_TYPES.items():
            self.assertIn("name", crystal_data)
            self.assertIn("color", crystal_data)
            self.assertIn("pickup", crystal_data)
            self.assertIn("shot", crystal_data)
            self.assertIn("help_lines", crystal_data)

    def test_help_sections_include_crystal_guide(self):
        sections = main.build_help_sections()
        titles = [title for title, _ in sections]

        self.assertIn("CRYSTAL GUIDE", titles)

    def test_help_copy_keeps_double_damage_distinct_from_time_slow(self):
        sections = dict(main.build_help_sections())
        powerup_lines = " ".join(sections["POWER-UPS"])

        self.assertIn("Double Damage", powerup_lines)
        self.assertIn("Time Slow", powerup_lines)
        self.assertIn("x2 damage", powerup_lines)
        self.assertIn("slow", powerup_lines.lower())


class CrystalRewardTests(unittest.TestCase):
    def test_crystal_can_be_created_with_explicit_type(self):
        crystal = main.Crystal("mint")

        self.assertEqual(crystal.crystal_type_id, "mint")
        self.assertEqual(crystal.color, main.CRYSTAL_TYPES["mint"]["color"])

    def test_direct_pickup_reward_clamps_heal(self):
        game = main.Game()
        game.player.health = game.player.max_health - 3
        crystal = main.Crystal("mint")

        game.apply_direct_crystal_reward(crystal)

        self.assertEqual(game.player.health, game.player.max_health)

    def test_shot_reward_adds_type_specific_bonus(self):
        game = main.Game()
        game.combo = 2
        game.max_combo = 2
        crystal = main.Crystal("peach")
        start_score = game.score
        start_coins = game.coins_earned

        game.apply_shot_crystal_reward(crystal)

        self.assertGreater(game.score, start_score)
        self.assertGreaterEqual(game.coins_earned, start_coins + 1)
        self.assertEqual(game.crystals_collected, 1)

    def test_yellow_is_the_best_coin_crystal(self):
        yellow_pickup_coins = main.CRYSTAL_TYPES["yellow"]["pickup"]["coins"]
        yellow_shot_coins = main.CRYSTAL_TYPES["yellow"]["shot"]["coins"]

        for crystal_id, crystal_data in main.CRYSTAL_TYPES.items():
            if crystal_id == "yellow":
                continue
            self.assertGreater(yellow_pickup_coins, crystal_data["pickup"]["coins"])
            self.assertGreaterEqual(yellow_shot_coins, crystal_data["shot"]["coins"])

    def test_blue_and_peach_keep_clear_specialties(self):
        blue_shot_score = main.CRYSTAL_TYPES["blue"]["shot"]["score"]
        peach_combo_bonus = main.CRYSTAL_TYPES["peach"]["shot"]["combo_bonus"]

        for crystal_id, crystal_data in main.CRYSTAL_TYPES.items():
            if crystal_id != "blue":
                self.assertGreaterEqual(blue_shot_score, crystal_data["shot"]["score"])
            if crystal_id != "peach":
                self.assertGreaterEqual(peach_combo_bonus, crystal_data["shot"]["combo_bonus"])

    def test_healing_crystals_stay_weaker_than_health_pickups(self):
        self.assertLess(main.CRYSTAL_TYPES["mint"]["pickup"]["heal"], 25)
        self.assertLess(main.CRYSTAL_TYPES["lavender"]["pickup"]["heal"], 25)


class PowerStarClarityTests(unittest.TestCase):
    def test_double_damage_and_time_slow_have_distinct_badges(self):
        damage_star = main.PowerStar()
        damage_star.power_type = "double_damage"
        damage_star.power_data = damage_star.POWER_TYPES[damage_star.power_type]

        slow_star = main.PowerStar()
        slow_star.power_type = "time_slow"
        slow_star.power_data = slow_star.POWER_TYPES[slow_star.power_type]

        self.assertEqual(damage_star.get_badge_text(), "2X")
        self.assertEqual(slow_star.get_badge_text(), "TS")
        self.assertNotEqual(damage_star.get_badge_text(), slow_star.get_badge_text())


class HelpOverlayContentTests(unittest.TestCase):
    def test_help_sections_cover_crystals_collecting_threats_and_ships(self):
        sections = dict(main.build_help_sections())

        self.assertIn("COLLECT", sections)
        self.assertIn("THREATS", sections)
        self.assertIn("SHIPS", sections)
        self.assertIn("CRYSTAL GUIDE", sections)

    def test_crystal_guide_mentions_all_visual_variants(self):
        sections = dict(main.build_help_sections())
        crystal_text = " ".join(sections["CRYSTAL GUIDE"])

        for crystal_name in [
            "Pink Crystal",
            "Yellow Crystal",
            "Blue Crystal",
            "Mint Crystal",
            "Peach Crystal",
            "Lavender Crystal",
        ]:
            self.assertIn(crystal_name, crystal_text)


class ShipTextureTests(unittest.TestCase):
    def test_render_ship_surface_returns_requested_size(self):
        surface = main.render_ship_surface(48, main.SKINS["default"])

        self.assertEqual(surface.get_size(), (48, 48))

    def test_render_ship_surface_draws_visible_ship_core(self):
        surface = main.render_ship_surface(48, main.SKINS["default"])

        self.assertGreater(surface.get_at((24, 24)).a, 0)


class DifficultyTuningTests(unittest.TestCase):
    def test_non_web_base_spawn_rates_are_tighter(self):
        game = main.Game()

        self.assertEqual(game.asteroid_spawn_rate, 75)
        self.assertEqual(game.meteor_spawn_rate, 140)
        self.assertEqual(game.difficulty_multiplier, 1.0)

    def test_wave_scaling_increases_midgame_pressure(self):
        game = main.Game()
        game.countdown = 0
        game.wave_timer = 1799
        game.wave = 2
        game.asteroid_spawn_rate = 75
        game.meteor_spawn_rate = 140
        game.difficulty_multiplier = 1.0

        game._update_internal()

        self.assertEqual(game.wave, 3)
        self.assertEqual(game.asteroid_spawn_rate, 69)
        self.assertEqual(game.meteor_spawn_rate, 128)
        self.assertEqual(game.difficulty_multiplier, 1.12)

    def test_web_base_spawn_rates_are_also_tighter(self):
        original_is_web = main.IS_WEB
        try:
            main.IS_WEB = True
            game = main.Game()
        finally:
            main.IS_WEB = original_is_web

        self.assertEqual(game.asteroid_spawn_rate, 110)
        self.assertEqual(game.meteor_spawn_rate, 230)

    def test_midgame_extra_pressure_starts_earlier(self):
        original_random = main.random.random
        try:
            main.random.random = lambda: 0.8
            game = main.Game()
            game.countdown = 0
            game.time_played = 839
            game.wave = 4
            game.asteroid_spawn_rate = 70
            game.meteor_spawn_rate = 120
            game.sprite_limit = 9999
            game.all_sprites.empty()
            game.asteroids.empty()
            game.meteors.empty()

            game._update_internal()

            self.assertGreaterEqual(len(game.asteroids), 2)
            self.assertGreaterEqual(len(game.meteors), 2)
        finally:
            main.random.random = original_random


if __name__ == "__main__":
    unittest.main()
