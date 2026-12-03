from song import Song

class CircularNode:
    def __init__(self, song):
        self.song = song
        self.next = None


class CircularPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def _id_exists(self, song_id):
            node = self.head                 
            for _ in range(self.size):
                if node.song.song_id == song_id:
                    return True
                node = node.next             
            return False

    def addSong(self, song):
        if self._id_exists(song.song_id):
            print("ID already exists!")
            return False
        newNode = CircularNode(song)
        if self.head is None:
            self.head = self.tail = self.current = newNode
            newNode.next = newNode
        else:
            newNode.next = self.head
            self.tail.next = newNode
            self.tail = newNode
        self.size += 1
        return True


    def displayPlaylist(self):
        node = self.head
        if node == None: print("no playlist")

        for _ in range(self.size):
            print(node.song)
            node = node.next

    def totalDuration(self):    
        node = self.head
        totalTime = 0
        for _ in range(self.size):
            totalTime += node.song.duration
            node = node.next
        return totalTime

    def currentSong(self):
        if self.current is None: return None
        return self.current.song

    def nextSong(self):
        if self.current is None:
            print("Playlist is empty")
            return None    
        self.current = self.current.next
        return self.current.song

    def insertSong(self, position, song):
        if not isinstance(position, int) or position < 0 or position > self.size:
            print("Invalid position")
            return False
        if self._id_exists(song.song_id):
            print("ID already exists")
            return False

        newNode = CircularNode(song)
        if position == 0:
            newNode.next = self.head
            self.head = newNode
            if self.tail is None:            
                self.tail = newNode
                self.current = newNode
            self.tail.next = newNode
        else:
            prev = self.head
            for _ in range(position - 1):
                prev = prev.next
            newNode.next = prev.next
            prev.next = newNode
            if newNode.next is self.head:
                self.tail = newNode
        self.size += 1
        return True

    def removeSong(self, song_id):
        if self.head is None:
            print("Playlist is empty")
            return False

        prev, node, found = self.tail, self.head, False
        for _ in range(self.size):
            if node.song.song_id == song_id:
                found = True
                break
            prev = node
            node = node.next

        if not found:
            print("Song ID not found")
            return False

        if self.size == 1:
            self.head = self.tail = self.current = None
        else:
            if node is self.current:
                self.current = node.next
            prev.next = node.next
            if node is self.head:
                self.head = node.next
            if node is self.tail:
                self.tail = prev
        self.size -= 1
        return True

    def searchSong(self, title):
        results = []
        node = self.head
        for _ in range(self.size):
            if node.song.title.lower() == title.lower():
                results.append(node.song)
            node = node.next
        return results

    def reversePlaylist(self):
        if self.head is None:
            print("Playlist is empty")
            return False
        prev = self.tail
        node = self.head
        for _ in range(self.size):
            temp = node.next
            node.next = prev
            prev = node
            node = temp
        self.head, self.tail = self.tail, self.head
        return True


def check_circular(p):
    if p.size == 0:
        assert p.head is None and p.tail is None and p.current is None
        return
    assert p.tail.next is p.head
    node = p.head
    for _ in range(p.size - 1):
        node = node.next
        assert node is not p.head       # circle closed too early
    assert node is p.tail

p = CircularPlaylist()
check_circular(p)
for i, (t, d) in enumerate([("A", 180), ("B", 240), ("C", 200)], start=1):
    p.addSong(Song(i, t, "x", "y", d))
    check_circular(p)

assert p.totalDuration() == 620
assert p.nextSong().title == "B"
assert p.nextSong().title == "C"
assert p.nextSong().title == "A"            # wraps around

# spec demo: select B, delete B, reverse
p.nextSong()                                # current = B
p.removeSong(2)
check_circular(p)
assert p.currentSong().title == "C"
assert p.totalDuration() == 380
p.reversePlaylist()
check_circular(p)
assert p.head.song.title == "C" and p.tail.song.title == "A"
assert p.currentSong().title == "C"

# single-song playlist
q = CircularPlaylist()
q.addSong(Song(1, "Solo", "x", "y", 100))
check_circular(q)
assert q.nextSong().title == "Solo"         # next of itself
q.reversePlaylist(); check_circular(q)
q.removeSong(1)
check_circular(q)
assert q.size == 0 and q.currentSong() is None

# remove head / tail / missing ID
r = CircularPlaylist()
for i in range(1, 5):
    r.addSong(Song(i, f"S{i}", "x", "y", 10))
assert r.removeSong(1); check_circular(r)   # head
assert r.removeSong(4); check_circular(r)   # tail
assert r.removeSong(99) is False            # missing: nothing changes
assert r.size == 2; check_circular(r)

# inserts
assert r.insertSong(0, Song(10, "H", "x", "y", 1)); check_circular(r)
assert r.insertSong(r.size, Song(11, "T", "x", "y", 1)); check_circular(r)
assert r.tail.song.title == "T"
assert r.insertSong(99, Song(12, "X", "x", "y", 1)) is False