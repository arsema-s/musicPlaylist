from song import Song
from singlyPlaylist import SinglyPlaylist
from doublyPlaylist import DoublyPlaylist
from circularPlaylist import CircularPlaylist


def build(playlist):
    songs = [
        Song(1, "A", "Artist 1", "Album 1", 180),
        Song(2, "B", "Artist 2", "Album 2", 240),
        Song(3, "C", "Artist 3", "Album 3", 200),
    ]
    for s in songs:
        playlist.addSong(s)


def header(text):
    print("\n" + "=" * 50)
    print(text)
    print("=" * 50)


def demo_singly():
    header("SINGLY LINKED PLAYLIST:  A -> B -> C")
    p = SinglyPlaylist()
    build(p)
    p.displayPlaylist()
    print("Total duration:", p.totalDuration(), "(expected 620)")
    print("Current:", p.currentSong().title)
    p.nextSong()
    p.nextSong()
    print("Now on:", p.currentSong().title)
    print("Advancing at the end ->")
    p.nextSong()
    print("Still on:", p.currentSong().title)
    return p


def demo_doubly():
    header("DOUBLY LINKED PLAYLIST:  A <-> B <-> C")
    p = DoublyPlaylist()
    build(p)
    p.displayPlaylist()
    p.nextSong()
    print("After next:", p.currentSong().title, "(expected B)")
    p.nextSong()
    print("After next:", p.currentSong().title, "(expected C)")
    p.previousSong()
    print("After previous:", p.currentSong().title, "(expected B)")
    return p


def demo_circular():
    header("CIRCULAR SINGLY LINKED PLAYLIST:  A -> B -> C -> A")
    p = CircularPlaylist()
    build(p)
    p.displayPlaylist()
    p.nextSong()
    p.nextSong()
    print("On:", p.currentSong().title, "(expected C)")
    p.nextSong()
    print("After advancing from C:", p.currentSong().title, "(expected A)")
    return p


def delete_and_reverse(name, playlist_class):
    header(f"{name}: select B, delete B, reverse")
    p = playlist_class()
    build(p)
    p.nextSong()
    print("Selected:", p.currentSong().title, "(expected B)")
    p.removeSong(2)
    print("After deleting B:")
    p.displayPlaylist()
    print("Selected:", p.currentSong().title, "(expected C)")
    print("Total duration:", p.totalDuration(), "(expected 380)")
    p.reversePlaylist()
    print("After reversing:")
    p.displayPlaylist()
    print("Selected:", p.currentSong().title, "(expected C)")


if __name__ == "__main__":
    demo_singly()
    demo_doubly()
    demo_circular()
    delete_and_reverse("SINGLY", SinglyPlaylist)
    delete_and_reverse("DOUBLY", DoublyPlaylist)
    delete_and_reverse("CIRCULAR", CircularPlaylist)