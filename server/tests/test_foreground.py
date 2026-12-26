"""Offline tests of the foreground guard (A22): which window it keeps and
when it gives the foreground back. No window is touched."""
import os
import sys
import threading
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import foreground  # noqa: E402
import foreground_guard  # noqa: E402

ALTIUM = {100, 101}          # windows of X2.EXE
is_altium = ALTIUM.__contains__


class StepTest(unittest.TestCase):
    def test_altium_taking_the_front_is_given_back(self):
        self.assertEqual(foreground.step(5, 100, is_altium), (5, True))

    def test_another_altium_window_too(self):
        self.assertEqual(foreground.step(5, 101, is_altium), (5, True))

    def test_the_kept_window_itself_is_left(self):
        self.assertEqual(foreground.step(5, 5, is_altium), (5, False))

    def test_no_foreground_window_is_left(self):
        self.assertEqual(foreground.step(5, 0, is_altium), (5, False))

    def test_the_user_moving_to_another_program_is_followed(self):
        self.assertEqual(foreground.step(5, 7, is_altium), (7, False))

    def test_nothing_done_when_altium_was_in_front_at_the_start(self):
        self.assertEqual(foreground.step(None, 100, is_altium), (None, False))
        self.assertEqual(foreground.step(None, 7, is_altium), (None, False))


class _Desk:
    """A desktop: the window in front, the ones that may not be brought up,
    and a give-back that works unless refused."""

    def __init__(self, front):
        self.front, self.gone, self.given = front, set(), []
        self.refused = False
        self.now = 100.0

    def give(self, hwnd):
        self.given.append(hwnd)
        if not self.refused:
            self.front = hwnd


class _Case(unittest.TestCase):
    def setUp(self):
        for name, value in (("_last_kept", None), ("_box_closed_at", float("-inf"))):
            p = mock.patch.object(foreground, name, value)
            p.start()
            self.addCleanup(p.stop)

    def desk(self, front):
        desk = _Desk(front)
        for target, name, value in (
                (foreground, "usable", lambda h: bool(h) and h not in desk.gone),
                (foreground.ForegroundGuard, "_foreground", lambda _: desk.front)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        return desk


class LookTest(_Case):
    """What one look does, the clock and the threads replaced."""

    def guard(self, front):
        desk = self.desk(front)
        thread = mock.MagicMock()

        def start(target, args=(), **_):
            made = mock.MagicMock()
            made.is_alive.return_value = False
            made.start.side_effect = (lambda: target(*args)) if args else None
            return made
        thread.side_effect = start
        for target, name, value in ((foreground.threading, "Thread", thread),
                                    (foreground, "ForegroundEvents", mock.MagicMock()),
                                    (foreground.time, "monotonic", lambda: desk.now)):
            p = mock.patch.object(target, name, value)
            p.start()
            self.addCleanup(p.stop)
        g = foreground.ForegroundGuard(desk.give, is_altium=is_altium)
        g.__enter__()
        return g, desk

    def look(self, g, desk, seconds=0.02):
        desk.now += seconds
        g._look()

    def test_altium_seen_by_the_poll_alone_is_given_back(self):
        g, desk = self.guard(5)
        desk.front = 100
        self.look(g, desk)
        self.assertEqual((desk.given, desk.front, g.given_back), ([5], 5, 1))

    def test_given_back_again_while_altium_still_has_it(self):
        g, desk = self.guard(5)
        desk.front, desk.refused = 100, True
        self.look(g, desk)
        self.look(g, desk)
        desk.refused = False
        self.look(g, desk)
        self.assertEqual((desk.given, desk.front), ([5, 5, 5], 5))

    def test_give_backs_windows_refuses_end(self):
        g, desk = self.guard(5)
        desk.front, desk.refused = 100, True
        for _ in range(3000):       # a minute
            self.look(g, desk)
        self.assertEqual(len(desk.given), foreground.MAX_TRIES)

    def test_altium_taking_it_back_each_time_does_not_flash_on(self):
        g, desk = self.guard(5)
        for _ in range(3000):
            desk.front = 100
            self.look(g, desk)
            self.look(g, desk)
        self.assertEqual(len(desk.given), foreground.MAX_TRIES)

    def test_a_new_row_once_the_window_kept_the_front(self):
        g, desk = self.guard(5)
        for n in range(1, 31):
            desk.front = 100
            self.look(g, desk)
            self.assertEqual(len(desk.given), n)
            for _ in range(15):
                self.look(g, desk)

    def test_a_late_event_naming_altium_gives_nothing_back(self):
        g, desk = self.guard(5)
        g._on_event(100)
        self.assertEqual(desk.given, [])

    def test_the_user_is_followed(self):
        g, desk = self.guard(5)
        desk.front = 7
        self.look(g, desk)
        desk.front = 100
        self.look(g, desk)
        self.assertEqual(desk.given, [7])

    def test_a_window_gone_hidden_or_minimized_is_not_brought_up(self):
        g, desk = self.guard(5)
        desk.gone.add(5)
        desk.front = 100
        self.look(g, desk)
        self.assertEqual(desk.given, [])

    def test_a_failed_give_back_is_not_counted(self):
        g, desk = self.guard(5)
        g._give_back = mock.Mock(side_effect=OSError("refused"))
        desk.front = 100
        self.look(g, desk)
        self.assertEqual(g.given_back, 0)

    def test_a_capture_that_wants_altium_is_let_be(self):
        g, desk = self.guard(5)
        foreground_guard.altium_wanted()
        desk.front = 100
        for _ in range(5):
            self.look(g, desk)
        self.assertEqual(desk.given, [])

    def test_no_window_in_front_after_a_closed_box_is_given_back_once(self):
        g, desk = self.guard(5)
        desk.refused = True
        desk.front = 0
        for _ in range(5):
            self.look(g, desk)
        self.assertEqual(desk.given, [], "no box was closed")
        foreground.box_closed()
        for _ in range(20):
            self.look(g, desk)
        self.assertEqual(desk.given, [5])

    def test_another_window_in_front_after_a_closed_box_is_left(self):
        g, desk = self.guard(5)
        foreground.box_closed()
        desk.front = 7
        for _ in range(5):
            self.look(g, desk)
        self.assertEqual((desk.given, desk.front), ([], 7))


class CallsTest(_Case):
    """Whole calls, with the guard's own threads."""

    def setUp(self):
        super().setUp()
        p = mock.patch.object(foreground, "ForegroundEvents", mock.MagicMock())
        p.start()
        self.addCleanup(p.stop)

    def threads(self):
        return [t.name for t in threading.enumerate() if t.name.startswith("foreground-")]

    def guard(self, desk):
        return foreground.ForegroundGuard(desk.give, is_altium=is_altium)

    def wait(self, desk, front):
        end = time.monotonic() + 5
        while desk.front != front and time.monotonic() < end:
            time.sleep(0.005)
        self.assertEqual(desk.front, front)

    def test_the_poll_gives_back_and_ends_with_the_call(self):
        desk = self.desk(5)
        with self.guard(desk):
            self.assertIn("foreground-poll", self.threads())
            desk.front = 100
            self.wait(desk, 5)
        self.assertEqual(self.threads(), [])

    def test_no_thread_is_left_when_the_call_raises(self):
        desk = self.desk(5)
        with self.assertRaises(ValueError):
            with self.guard(desk):
                desk.front = 100
                raise ValueError("the call failed")
        self.assertEqual((desk.front, self.threads()), (5, []))

    def test_a_give_back_held_up_by_altium_does_not_stop_the_watching(self):
        desk = self.desk(5)
        free = threading.Event()
        self.addCleanup(free.set)

        def give(hwnd):     # the foreground moves at once, the call returns late
            desk.give(hwnd)
            free.wait(5)
        with foreground.ForegroundGuard(give, is_altium=is_altium):
            for _ in range(2):
                desk.front = 100
                self.wait(desk, 5)
            free.set()
        self.assertEqual((desk.given, self.threads()), ([5, 5], []))

    def test_nothing_is_watched_when_altium_is_in_front(self):
        desk = self.desk(100)
        with self.guard(desk) as g:
            self.assertIsNone(g.kept)
            self.assertEqual(self.threads(), [])

    def test_no_window_in_front_takes_the_one_of_the_call_before(self):
        desk = self.desk(5)
        with self.guard(desk):
            desk.front = 7
            time.sleep(0.1)
        desk.front = 0
        with self.guard(desk) as g:
            self.assertEqual(g.kept, 7)
            desk.front = 100
            self.wait(desk, 7)

    def test_none_is_kept_from_a_call_that_found_altium_in_front(self):
        desk = self.desk(5)
        with self.guard(desk):
            pass
        desk.front = 100
        with self.guard(desk):
            pass
        desk.front = 0
        with self.guard(desk) as g:
            self.assertIsNone(g.kept)

    def test_a_window_of_the_call_before_that_is_gone_is_not_kept(self):
        desk = self.desk(5)
        with self.guard(desk):
            pass
        desk.front = 0
        desk.gone.add(5)
        with self.guard(desk) as g:
            self.assertIsNone(g.kept)


if __name__ == "__main__":
    unittest.main()
