from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from memcleaner import (
    AUTO_OPTIMIZE_MIN_WORKING_SET,
    AUTO_OPTIMIZATION_STEP_DELAY_MS,
    DEFAULT_SETTINGS,
    MemCleanerApp,
    format_bytes,
    is_windows_process,
    select_auto_candidates,
    validate_settings,
)


class FormatBytesTests(unittest.TestCase):
    def test_formats_bytes_and_larger_units(self):
        self.assertEqual(format_bytes(512), "512 B")
        self.assertEqual(format_bytes(1024), "1.0 KB")
        self.assertEqual(format_bytes(5 * 1024**3), "5.0 GB")


class SettingsTests(unittest.TestCase):
    def test_default_settings_are_valid(self):
        validate_settings(DEFAULT_SETTINGS.copy())
        self.assertEqual(DEFAULT_SETTINGS["theme"], "system")
        self.assertEqual(DEFAULT_SETTINGS["language"], "en")

    def test_rejects_out_of_range_warning_threshold(self):
        settings = DEFAULT_SETTINGS.copy()
        settings["warning_threshold"] = 99
        with self.assertRaises(ValueError):
            validate_settings(settings)

    def test_rejects_unsupported_refresh_interval(self):
        settings = DEFAULT_SETTINGS.copy()
        settings["refresh_seconds"] = 4
        with self.assertRaises(ValueError):
            validate_settings(settings)

    def test_rejects_unknown_theme(self):
        settings = DEFAULT_SETTINGS.copy()
        settings["theme"] = "blue"
        with self.assertRaises(ValueError):
            validate_settings(settings)


class ThemeAndLanguageTests(unittest.TestCase):
    def test_theme_palettes_produce_different_colors(self):
        class ThemeProbe:
            PALETTES = MemCleanerApp.PALETTES

            def __init__(self, theme):
                self.settings = {"theme": theme}

            def system_theme(self):
                return "dark"

        light = ThemeProbe("light")
        dark = ThemeProbe("dark")
        system = ThemeProbe("system")
        MemCleanerApp.apply_palette(light)
        MemCleanerApp.apply_palette(dark)
        MemCleanerApp.apply_palette(system)
        self.assertNotEqual(light.BG, dark.BG)
        self.assertEqual(system.BG, dark.BG)

    def test_confirmation_labels_follow_selected_language(self):
        class TranslationProbe:
            settings = {"language": "pt"}

        self.assertEqual(MemCleanerApp.tr(TranslationProbe(), "Yes"), "Sim")
        self.assertEqual(MemCleanerApp.tr(TranslationProbe(), "No"), "Não")


class ProcessSafetyTests(unittest.TestCase):
    def test_detects_windows_directory_process(self):
        self.assertTrue(
            is_windows_process(
                r"C:\Windows\System32\notepad.exe",
                "notepad.exe",
                windows_dir=r"C:\Windows",
            )
        )

    def test_protects_critical_windows_process_without_path(self):
        self.assertTrue(is_windows_process(None, "services.exe"))

    def test_auto_candidates_exclude_system_self_and_small_processes(self):
        processes = [
            {"pid": 10, "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET, "is_windows": False},
            {"pid": 11, "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET * 2, "is_windows": True},
            {"pid": 12, "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET - 1, "is_windows": False},
            {"pid": 13, "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET * 3, "is_windows": False},
        ]
        self.assertEqual(
            [process["pid"] for process in select_auto_candidates(processes, own_pid=13)],
            [10],
        )

    def test_auto_candidates_respect_limit(self):
        processes = [
            {
                "pid": pid,
                "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET * pid,
                "is_windows": False,
            }
            for pid in range(10, 20)
        ]
        candidates = select_auto_candidates(processes, own_pid=1)
        self.assertEqual([process["pid"] for process in candidates], [19, 18, 17, 16, 15])


class AutomaticOptimizationTests(unittest.TestCase):
    def test_forced_automatic_pass_starts_even_during_cooldown(self):
        app = SimpleNamespace(
            auto_optimize_last_run=100,
            optimization_state=None,
            auto_status_label=Mock(),
            start_optimization=Mock(return_value=True),
            tr=lambda text, **kwargs: text.format(**kwargs),
        )
        process = {
            "pid": 42,
            "working_set": AUTO_OPTIMIZE_MIN_WORKING_SET,
            "is_windows": False,
        }
        with patch("memcleaner.time.monotonic", return_value=110), patch(
            "memcleaner.os.getpid", return_value=7
        ), patch("memcleaner.reduce_working_set") as reduce:
            MemCleanerApp.auto_optimize(app, [process], force=True)
        reduce.assert_not_called()
        app.start_optimization.assert_called_once_with([42], automatic=True)
        self.assertEqual(app.auto_optimize_last_run, 110)

    def test_optimization_processes_one_pid_per_scheduled_callback(self):
        scheduled = []
        app = SimpleNamespace(
            optimization_state=None,
            optimization_job=None,
            optimization_hide_job=None,
            root=Mock(),
            optimization_progress=Mock(),
            optimization_progress_label=Mock(),
            optimization_progress_container=Mock(),
            optimize_button=Mock(),
            auto_status_label=Mock(),
            tr=lambda text, **kwargs: text.format(**kwargs),
            refresh_data=Mock(),
        )
        app.run_next_optimization_step = (
            lambda: MemCleanerApp.run_next_optimization_step(app)
        )
        app.finish_optimization = lambda: MemCleanerApp.finish_optimization(app)
        app.hide_optimization_progress = (
            lambda: MemCleanerApp.hide_optimization_progress(app)
        )
        app.root.after.side_effect = (
            lambda delay, callback: scheduled.append((delay, callback))
            or len(scheduled)
        )

        with patch(
            "memcleaner.reduce_working_set", side_effect=[(True, 0), (True, 0)]
        ) as reduce:
            self.assertTrue(
                MemCleanerApp.start_optimization(
                    app, [42, 43], automatic=True
                )
            )
            delay, callback = scheduled.pop(0)
            self.assertEqual(delay, AUTO_OPTIMIZATION_STEP_DELAY_MS)
            callback()

            reduce.assert_called_once_with(42)
            self.assertEqual(app.optimization_state["position"], 1)
            delay, callback = scheduled.pop(0)
            self.assertEqual(delay, AUTO_OPTIMIZATION_STEP_DELAY_MS)
            callback()

            self.assertEqual(reduce.call_args_list[1].args, (43,))
            delay, callback = scheduled.pop(0)
            self.assertEqual(delay, 200)
            callback()
            self.assertIsNone(app.optimization_state)
            app.refresh_data.assert_called_once()
            app.optimize_button.configure.assert_called_with(state="normal")

    def test_auto_mode_button_stays_enabled_and_requests_a_forced_pass(self):
        app = SimpleNamespace(
            settings={"auto_optimize": True},
            mode_var=Mock(),
            optimize_button=Mock(),
            mode_description=Mock(),
            auto_status_label=Mock(),
            tr=lambda text: text,
        )
        MemCleanerApp.update_optimization_mode_controls(app)
        self.assertEqual(
            app.optimize_button.configure.call_args.kwargs["state"], "normal"
        )
        self.assertEqual(
            app.optimize_button.configure.call_args.kwargs["text"], "Optimize now"
        )

        app.refresh_data = Mock()
        MemCleanerApp.activate_optimization(app)
        app.refresh_data.assert_called_once_with(force_auto=True)

    def test_auto_mode_never_asks_for_manual_process_selection(self):
        app = SimpleNamespace(
            settings={"auto_optimize": False},
            mode_var=Mock(),
            refresh_data=Mock(),
            auto_optimize_needs_initial_run=False,
        )
        app.mode_var.get.return_value = "automatic"
        app.activate_optimization = lambda: MemCleanerApp.activate_optimization(app)
        MemCleanerApp.optimize_selected(app)
        app.refresh_data.assert_called_once_with(force_auto=True)


if __name__ == "__main__":
    unittest.main()
