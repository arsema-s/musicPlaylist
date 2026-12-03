# Music Playlist Engine

Core logic of a music playlist manager built on **singly**, **doubly** and **circular singly** linked lists, implemented from scratch in Python for a Data Structures and Algorithms course. There is no audio playback, GUI, database or external API: playlists store song metadata and simulate navigation by moving a `current` reference.

The engine uses no built-in lists, dictionaries, sets or deques for the playlist structure, indexing or navigation. All operations work on node references.

## Project structure

| File | Purpose |
|---|---|
| `song.py` | `Song` model with validation (unique ID, title, artist, album, positive integer duration) |
| `singlyPlaylist.py` | `SinglyNode`, `SinglyPlaylist` |
| `doublyPlaylist.py` | `DoublyNode`, `DoublyPlaylist` |
| `circularPlaylist.py` | `CircularNode`, `CircularPlaylist` |
| `testPlaylists.py` | Automated tests (`unittest`) for all three variants |
| `demo.py` | Demonstration of the A/B/C example from the specification |
| `REPORT.md` | Design diagrams, complexity analysis, test outcomes, comparison |

## Requirements

Python 3.8 or newer.

## How to run

Run these from the project folder.

Run the tests:

```bash
python -m unittest -v testPlaylists.py
```

Run the demonstration:

```bash
python demo.py
```

## Interface

Every playlist class provides the same methods:

| Method | Description |
|---|---|
| `addSong(song)` | Append a song to the end. Rejects duplicate IDs. |
| `insertSong(position, song)` | Insert at zero-based position `0..size` inclusive. |
| `removeSong(song_id)` | Remove the song with the given ID. |
| `searchSong(title)` | Return all songs matching the title, ignoring case. |
| `currentSong()` | Return the selected song, or `None` if empty. |
| `nextSong()` | Advance the selection and return the selected song. |
| `previousSong()` | Move backwards (**doubly linked list only**). |
| `displayPlaylist()` | Print each song in playlist order. |
| `totalDuration()` | Combined duration in seconds. |
| `reversePlaylist()` | Reverse by rearranging node references. |

Each playlist maintains `head`, `tail`, `current` and `size`. All three references are `None` when the playlist is empty.

## Behaviour summary

- The first inserted song becomes the selected song. Later insertions and reversal keep the selection unchanged.
- **Singly:** advancing past the tail reports the end and leaves the selection unchanged. The last node points to `None`.
- **Doubly:** `head.prev` and `tail.next` are `None`. Moving before the head or past the tail reports the boundary and leaves the selection unchanged. Forward and backward links stay consistent after every change.
- **Circular:** `tail.next` is `head` whenever the playlist is non-empty, so advancing from the last song selects the first. Traversals run exactly `size` steps, visiting each node once.
- If the current song is removed, its successor is selected (circular successor in the circular list), otherwise its predecessor. Removing the only song clears `head`, `tail` and `current`.
- Duplicate IDs, invalid durations and out-of-range positions are rejected without modifying the playlist. Missing IDs and empty-list operations are reported without crashing.

## Example (from the specification)

Songs A (180 s), B (240 s) and C (200 s) are appended in order, giving a total duration of 620 s.

- Singly: A → B → C. Advancing at C reports the end and leaves C selected.
- Doubly: A ⇄ B ⇄ C. Advancing from B selects C, and moving back selects B.
- Circular: A → B → C → A. Advancing from C selects A.
- With B selected, remove B. The order is A, C, the selection moves to C and the total is 380 s. Reversing gives C, A with C still selected.

## Complexity and design

See [`report.md`](report.md) for the pointer diagrams, the worst-case time and auxiliary-space table for every operation in every variant, per-node memory overhead, test outcomes and the comparison of the three variants.