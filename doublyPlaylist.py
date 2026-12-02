from song import Song

class DoublyNode:
    def __init__(self, song):
        self.song = song
        self.next = None
        self.prev = None


class DoublyPlaylist:
    def __init__(self):
        self.head = None
        self.tail = None
        self.current = None
        self.size = 0

    def _id_exists(self, song_id):
        node = self.head                 
        while node is not None:
            if node.song.song_id == song_id:
                return True
            node = node.next             
        return False
    def add_song(self, song):
        if self._id_exists(song.song_id):
            print("ID already exists!")
            return False
        newNode = DoublyNode(song)
        if self.head is None:
            self.head = self.tail = self.current = newNode
        else:
            self.tail.next = newNode
            newNode.prev = self.tail
            self.tail = newNode
        self.size += 1
        return True
    def insert_song(self, position, song):
        if not isinstance(position, int) or position < 0 or position > self.size:
            print("Invalid position")
            return False
        if self._id_exists(song.song_id):
            print("ID already exists")
            return False

        newNode = DoublyNode(song)
        if position == 0:
            newNode.next = self.head
            if self.head is not None:
                self.head.prev = newNode
            self.head = newNode
            if self.tail is None:
                self.tail = newNode
                self.current = newNode
        else:
            prev = self.head
            for _ in range(position - 1):
                prev = prev.next
            newNode.next = prev.next
            newNode.prev = prev
            prev.next = newNode
            if newNode.next is not None:
                newNode.next.prev = newNode
            else:
                self.tail = newNode

        self.size += 1
        return True
    def remove_song(self, song_id):
        if self.head is None:
            print("Playlist is empty")
            return False

        node = self.head
        while node is not None and node.song.song_id != song_id:
            node = node.next

        if node is None:
            print("Song ID not found")
            return False

        if node is self.current:
            self.current = node.next if node.next is not None else node.prev

        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        self.size -= 1
        return True
    def search_song(self, title):
        results = []
        node = self.head
        while node is not None:
            if node.song.title.lower() == title.lower():
                results.append(node.song)
            node = node.next
        return results
    def current_song(self):
        if self.current is None: return None
        return self.current.song
        
    def next_song(self):
        if self.current is None:
            print("Playlist is empty")
            return None
        if self.current is self.tail:
            print("End of playlist")
            return self.current.song     
        self.current = self.current.next
        return self.current.song
    def previous_song(self):
        if self.current is None:
            print('Playlist is empty')
            return None
        if self.current is self.head:
            print("Start of playlist")
            return self.current.song
        self.current = self.current.prev
        return self.current.song
    def display_playlist(self):
        node = self.head
        if node == None: print("no playlist")
        while node is not None:
            print(node.song)
            node = node.next
    def total_duration(self):
        node = self.head
        totalTime = 0
        while node is not None:
            totalTime += node.song.duration
            node = node.next
        return totalTime
    def reverse_playlist(self):
        if self.head is None:
            print("Playlist is empty")
            return False
        prev = None
        node = self.head
        while node is not None:
            temp = node.next
            node.next = prev
            node.prev = temp
            prev = node
            node = temp
        self.head, self.tail = self.tail, self.head
        return True