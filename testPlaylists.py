import io
import unittest
from contextlib import redirect_stdout

from song import Song
from singlyPlaylist import SinglyPlaylist
from doublyPlaylist import DoublyPlaylist
from circularPlaylist import CircularPlaylist


def song(song_id, title="T", duration=100):
    return Song(song_id, title, "artist", "album", duration)


class CommonTests:
    # Tests shared by all three variants. Subclasses supply make/check/titles.

    def make(self):
        raise NotImplementedError

    def check(self, p):
        raise NotImplementedError

    def titles(self, p):
        raise NotImplementedError

    def setUp(self):
        self._out = io.StringIO()
        ctx = redirect_stdout(self._out)
        ctx.__enter__()
        self.addCleanup(ctx.__exit__, None, None, None)
        self.p = self.make()

    def abc(self):
        """Append A (180s), B (240s), C (200s) like the spec demo."""
        for sid, title, dur in [(1, "A", 180), (2, "B", 240), (3, "C", 200)]:
            self.assertTrue(self.p.addSong(song(sid, title, dur)))
            self.check(self.p)

    # song metadata
    def test_song_validation(self):
        with self.assertRaises(ValueError):
            Song(1, "t", "a", "b", 0)
        with self.assertRaises(ValueError):
            Song(1, "t", "a", "b", -5)
        with self.assertRaises(ValueError):
            Song(1, "t", "a", "b", 1.5)
        with self.assertRaises(ValueError):
            Song(1, "t", "a", "b", "180")
        with self.assertRaises(ValueError):
            Song(1, "", "a", "b", 10)
        with self.assertRaises(ValueError):
            Song(1, "t", "", "b", 10)
        with self.assertRaises(ValueError):
            Song(1, "t", "a", "", 10)

    # empty playlist
    def test_empty_playlist(self):
        p = self.p
        self.check(p)
        self.assertIsNone(p.head)
        self.assertIsNone(p.tail)
        self.assertIsNone(p.current)
        self.assertEqual(p.size, 0)
        self.assertIsNone(p.currentSong())
        self.assertIsNone(p.nextSong())
        self.assertEqual(p.totalDuration(), 0)
        self.assertEqual(p.searchSong("x"), [])
        self.assertFalse(p.removeSong(1))
        self.assertFalse(p.reversePlaylist())
        p.displayPlaylist()
        self.check(p)

    # addSong
    def test_first_song_is_selected(self):
        self.p.addSong(song(1, "A"))
        self.check(self.p)
        self.assertIs(self.p.head, self.p.tail)
        self.assertIs(self.p.head, self.p.current)
        self.assertEqual(self.p.currentSong().title, "A")

    def test_append_order_and_duration(self):
        self.abc()
        self.assertEqual(self.titles(self.p), ["A", "B", "C"])
        self.assertEqual(self.p.size, 3)
        self.assertEqual(self.p.totalDuration(), 620)
        self.assertEqual(self.p.currentSong().title, "A")

    def test_duplicate_id_rejected(self):
        self.abc()
        self.assertFalse(self.p.addSong(song(2, "Dup")))
        self.assertEqual(self.p.size, 3)
        self.assertEqual(self.titles(self.p), ["A", "B", "C"])
        self.check(self.p)

    def test_duplicate_titles_allowed(self):
        self.assertTrue(self.p.addSong(song(1, "Same")))
        self.assertTrue(self.p.addSong(song(2, "Same")))
        self.assertEqual(self.p.size, 2)
        self.check(self.p)

    # insertSong
    def test_insert_at_head(self):
        self.abc()
        self.assertTrue(self.p.insertSong(0, song(9, "Z")))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["Z", "A", "B", "C"])
        self.assertEqual(self.p.size, 4)

    def test_insert_in_middle(self):
        self.abc()
        self.assertTrue(self.p.insertSong(1, song(9, "X")))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "X", "B", "C"])

    def test_insert_at_end(self):
        self.abc()
        self.assertTrue(self.p.insertSong(3, song(9, "X")))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "B", "C", "X"])
        self.assertEqual(self.p.tail.song.title, "X")

    def test_insert_into_empty_selects_song(self):
        self.assertTrue(self.p.insertSong(0, song(1, "A")))
        self.check(self.p)
        self.assertIs(self.p.head, self.p.tail)
        self.assertIs(self.p.head, self.p.current)

    def test_insert_into_single_node(self):
        self.p.addSong(song(1, "A"))
        self.assertTrue(self.p.insertSong(0, song(2, "Z")))
        self.check(self.p)
        self.assertTrue(self.p.insertSong(2, song(3, "Y")))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["Z", "A", "Y"])

    def test_insert_invalid_position_rejected(self):
        self.abc()
        for bad in (-1, 4, 99, 1.5, "1"):
            self.assertFalse(self.p.insertSong(bad, song(9, "X")))
        self.assertEqual(self.p.size, 3)
        self.assertEqual(self.titles(self.p), ["A", "B", "C"])
        self.check(self.p)

    def test_insert_duplicate_id_rejected(self):
        self.abc()
        self.assertFalse(self.p.insertSong(1, song(3, "Dup")))
        self.assertEqual(self.p.size, 3)
        self.check(self.p)

    def test_insert_preserves_current(self):
        self.abc()
        self.p.nextSong()
        self.p.insertSong(0, song(9, "Z"))
        self.p.insertSong(2, song(8, "Y"))
        self.p.insertSong(self.p.size, song(7, "X"))
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")

    # removeSong
    def test_remove_head(self):
        self.abc()
        self.assertTrue(self.p.removeSong(1))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["B", "C"])
        self.assertEqual(self.p.head.song.title, "B")

    def test_remove_middle(self):
        self.abc()
        self.assertTrue(self.p.removeSong(2))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "C"])

    def test_remove_tail(self):
        self.abc()
        self.assertTrue(self.p.removeSong(3))
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "B"])
        self.assertEqual(self.p.tail.song.title, "B")

    def test_remove_only_song_clears_everything(self):
        self.p.addSong(song(1, "A"))
        self.assertTrue(self.p.removeSong(1))
        self.check(self.p)
        self.assertIsNone(self.p.head)
        self.assertIsNone(self.p.tail)
        self.assertIsNone(self.p.current)
        self.assertEqual(self.p.size, 0)

    def test_remove_missing_id(self):
        self.abc()
        self.assertFalse(self.p.removeSong(99))
        self.assertEqual(self.p.size, 3)
        self.assertEqual(self.titles(self.p), ["A", "B", "C"])
        self.check(self.p)

    def test_remove_non_current_preserves_current(self):
        self.abc()
        self.p.nextSong()
        self.p.removeSong(1)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")

    def test_remove_current_middle_selects_successor(self):
        self.abc()
        self.p.nextSong()
        self.p.removeSong(2)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "C")

    def test_remove_current_head_selects_successor(self):
        self.abc()
        self.p.removeSong(1)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")

    def test_search_ignores_case_and_finds_all(self):
        self.p.addSong(song(1, "Hello"))
        self.p.addSong(song(2, "World"))
        self.p.addSong(song(3, "hELLo"))
        found = self.p.searchSong("HELLO")
        self.assertEqual([s.song_id for s in found], [1, 3])

    def test_search_no_match(self):
        self.abc()
        self.assertEqual(self.p.searchSong("nope"), [])

    def test_display_uses_playlist_order(self):
        for sid, t in [(1, "Alpha"), (2, "Bravo"), (3, "Charlie")]:
            self.p.addSong(song(sid, t))
        self._out.seek(0)
        self._out.truncate(0)
        self.p.displayPlaylist()
        text = self._out.getvalue()
        positions = [text.index(t) for t in ("Alpha", "Bravo", "Charlie")]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(text.count("Alpha"), 1)    # each song shown once

    def test_totalDuration_updates_after_changes(self):
        self.abc()
        self.p.removeSong(2)
        self.assertEqual(self.p.totalDuration(), 380)
        self.p.insertSong(0, song(9, "Z", 20))
        self.assertEqual(self.p.totalDuration(), 400)

    def test_reverse_order_head_tail(self):
        self.abc()
        self.assertTrue(self.p.reversePlaylist())
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["C", "B", "A"])
        self.assertEqual(self.p.head.song.title, "C")
        self.assertEqual(self.p.tail.song.title, "A")

    def test_reverse_preserves_current(self):
        self.abc()
        self.p.nextSong()
        self.p.reversePlaylist()
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")

    def test_reverse_twice_restores_order(self):
        self.abc()
        self.p.reversePlaylist()
        self.p.reversePlaylist()
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "B", "C"])

    def test_reverse_single_song(self):
        self.p.addSong(song(1, "A"))
        self.assertTrue(self.p.reversePlaylist())
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A"])

    def test_reverse_keeps_same_node_objects(self):
        self.abc()
        songs_before = {s.song_id: s for s in
                        [self.p.head.song, self.p.head.next.song, self.p.tail.song]}
        self.p.reversePlaylist()
        self.assertIs(self.p.head.song, songs_before[3])
        self.assertIs(self.p.tail.song, songs_before[1])

    def test_spec_demo_delete_and_reverse(self):
        self.abc()
        self.assertEqual(self.p.totalDuration(), 620)
        self.p.nextSong()                          # select B
        self.assertEqual(self.p.currentSong().title, "B")
        self.p.removeSong(2)
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["A", "C"])
        self.assertEqual(self.p.currentSong().title, "C")
        self.assertEqual(self.p.totalDuration(), 380)
        self.p.reversePlaylist()
        self.check(self.p)
        self.assertEqual(self.titles(self.p), ["C", "A"])
        self.assertEqual(self.p.currentSong().title, "C")


# Singly linked list
class TestSinglyPlaylist(CommonTests, unittest.TestCase):
    def make(self):
        return SinglyPlaylist()

    def titles(self, p):
        out, node = [], p.head
        while node is not None:
            out.append(node.song.title)
            node = node.next
        return out

    def check(self, p):
        if p.size == 0:
            self.assertIsNone(p.head)
            self.assertIsNone(p.tail)
            self.assertIsNone(p.current)
            return
        self.assertIsNotNone(p.head)
        self.assertIsNotNone(p.tail)
        self.assertIsNotNone(p.current)
        self.assertIsNone(p.tail.next)
        node, count = p.head, 1
        while node.next is not None:
            node = node.next
            count += 1
            self.assertLessEqual(count, p.size)
        self.assertIs(node, p.tail)
        self.assertEqual(count, p.size)

    def test_nextSong_advances(self):
        self.abc()
        self.assertEqual(self.p.nextSong().title, "B")
        self.assertEqual(self.p.nextSong().title, "C")

    def test_next_at_tail_reports_end_and_stays(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self._out.seek(0)
        self._out.truncate(0)
        self.assertEqual(self.p.nextSong().title, "C")
        self.assertEqual(self.p.currentSong().title, "C")
        self.assertTrue(self._out.getvalue())

    def test_remove_current_tail_selects_predecessor(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self.p.removeSong(3)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")


# Doubly linked list
class TestDoublyPlaylist(CommonTests, unittest.TestCase):
    def make(self):
        return DoublyPlaylist()

    def titles(self, p):
        out, node = [], p.head
        while node is not None:
            out.append(node.song.title)
            node = node.next
        return out

    def backward_titles(self, p):
        out, node = [], p.tail
        while node is not None:
            out.append(node.song.title)
            node = node.prev
        return out

    def check(self, p):
        if p.size == 0:
            self.assertIsNone(p.head)
            self.assertIsNone(p.tail)
            self.assertIsNone(p.current)
            return
        self.assertIsNotNone(p.current)
        self.assertIsNone(p.head.prev)
        self.assertIsNone(p.tail.next)
        node, count = p.head, 1
        while node.next is not None:
            self.assertIs(node.next.prev, node)
            node = node.next
            count += 1
            self.assertLessEqual(count, p.size)
        self.assertIs(node, p.tail)
        self.assertEqual(count, p.size)

    def test_backward_traversal_matches_forward(self):
        self.abc()
        self.assertEqual(self.backward_titles(self.p), ["C", "B", "A"])
        self.p.insertSong(1, song(9, "X"))
        self.assertEqual(self.backward_titles(self.p), ["C", "B", "X", "A"])
        self.p.removeSong(2)
        self.assertEqual(self.backward_titles(self.p), ["C", "X", "A"])
        self.p.reversePlaylist()
        self.assertEqual(self.backward_titles(self.p), ["A", "X", "C"])

    def test_spec_next_then_previous(self):
        self.abc()
        self.p.nextSong()
        self.assertEqual(self.p.nextSong().title, "C")
        self.assertEqual(self.p.previousSong().title, "B")

    def test_next_at_tail_reports_end_and_stays(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self._out.seek(0)
        self._out.truncate(0)
        self.assertEqual(self.p.nextSong().title, "C")
        self.assertEqual(self.p.currentSong().title, "C")
        self.assertTrue(self._out.getvalue())

    def test_previous_at_head_reports_start_and_stays(self):
        self.abc()
        self._out.seek(0)
        self._out.truncate(0)
        self.assertEqual(self.p.previousSong().title, "A")
        self.assertEqual(self.p.currentSong().title, "A")
        self.assertTrue(self._out.getvalue())

    def test_previous_on_empty(self):
        self.assertIsNone(self.p.previousSong())

    def test_previous_after_reverse(self):
        self.abc()
        self.p.reversePlaylist()
        self.assertEqual(self.p.previousSong().title, "B")
        self.assertEqual(self.p.previousSong().title, "C")

    def test_remove_current_tail_selects_predecessor(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self.p.removeSong(3)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "B")


# Circular singly linked list
class TestCircularPlaylist(CommonTests, unittest.TestCase):
    def make(self):
        return CircularPlaylist()

    def titles(self, p):
        out, node = [], p.head
        for _ in range(p.size):
            out.append(node.song.title)
            node = node.next
        return out

    def check(self, p):
        if p.size == 0:
            self.assertIsNone(p.head)
            self.assertIsNone(p.tail)
            self.assertIsNone(p.current)
            return
        self.assertIsNotNone(p.current)
        self.assertIs(p.tail.next, p.head)
        node = p.head
        for _ in range(p.size - 1):
            node = node.next
            self.assertIsNot(node, p.head)
        self.assertIs(node, p.tail)

    def test_next_wraps_from_tail_to_head(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self.assertEqual(self.p.nextSong().title, "A")
        self.assertEqual(self.p.nextSong().title, "B")

    def test_single_song_points_to_itself(self):
        self.p.addSong(song(1, "Solo"))
        self.assertIs(self.p.head.next, self.p.head)
        self.assertEqual(self.p.nextSong().title, "Solo")

    def test_traversal_terminates_and_visits_each_node_once(self):
        self.abc()
        visited, node = [], self.p.head
        for _ in range(self.p.size):
            visited.append(node)
            node = node.next
        self.assertIs(node, self.p.head)
        self.assertEqual(len({id(n) for n in visited}), self.p.size)
        self.assertEqual(self.p.totalDuration(), 620)
        self.assertEqual(len(self.p.searchSong("a")), 1)
        self._out.seek(0)
        self._out.truncate(0)
        self.p.displayPlaylist()
        self.assertEqual(self._out.getvalue().count("artist"), 3)

    def test_remove_current_tail_selects_circular_successor(self):
        self.abc()
        self.p.nextSong()
        self.p.nextSong()
        self.p.removeSong(3)
        self.check(self.p)
        self.assertEqual(self.p.currentSong().title, "A")

    def test_remove_head_keeps_circle_closed(self):
        self.abc()
        self.p.removeSong(1)
        self.check(self.p)
        self.assertIs(self.p.tail.next, self.p.head)
        self.assertEqual(self.p.head.song.title, "B")

    def test_insert_at_head_keeps_circle_closed(self):
        self.abc()
        self.p.insertSong(0, song(9, "Z"))
        self.check(self.p)
        self.assertIs(self.p.tail.next, self.p.head)

    def test_reverse_keeps_circle_closed(self):
        self.abc()
        self.p.reversePlaylist()
        self.assertIs(self.p.tail.next, self.p.head)


if __name__ == "__main__":
    unittest.main()