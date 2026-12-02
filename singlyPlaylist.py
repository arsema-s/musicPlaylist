from song import Song

class SinglyNode:
    def __init__(self, song):
        self.song = song
        self.next = None


class SinglyPlaylist:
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

    def addSong(self, song):
        if self._id_exists(song.song_id):
            print("ID already exists!")
            return False
        newNode = SinglyNode(song)
        if self.head is None:
            self.head = self.tail = self.current = newNode
        else:
            self.tail.next = newNode
            self.tail = newNode
        self.size += 1
        return True


    def displayPlaylist(self):
        node = self.head
        if node == None: print("no playlist")

        while node is not None:
            print(node.song)
            node = node.next

    def totalDuration(self):    
        node = self.head
        totalTime = 0
        while node is not None:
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
        if self.current is self.tail:
            print("End of playlist")
            return self.current.song     
        self.current = self.current.next
        return self.current.song

    def insertSong(self, position, song):
        if not isinstance(position, int) or position < 0 or position > self.size:
            print("Invalid position")
            return False
        if self._id_exists(song.song_id):
            print("ID already exists")
            return False

        newNode = SinglyNode(song)
        if position == 0:
            newNode.next = self.head
            self.head = newNode
            if self.tail is None:            
                self.tail = newNode
                self.current = newNode
        else:
            prev = self.head
            for _ in range(position - 1):
                prev = prev.next
            newNode.next = prev.next
            prev.next = newNode
            if newNode.next is None:
                self.tail = newNode
        self.size += 1
        return True

    # def remove_song(self, song_id):
    #     if self.size == 0:
    #         return 'the playlist is empty'
    #     node = self.head
    #     while node is not None:
    #         if node.song.song_id == song_id: #if node is head
    #             if self.current == node:
    #                 if node.next is None:
    #                     return 'playlist emptied successfully'
    #                 self.current = node.next
    #             self.head = node.next
    #             return 'song removed succesfully'
    #         elif node.next.song.song_id == song_id:
    #             if node.next.next is None: #if node is tail
    #                 self.tail = node
    #             if node.next == self.current: #if node is current
    #                 if node.next.next is None: #if current is tail
    #                     self.current = node
    #                 else:
    #                     self.current = node.next.next
    #                     node.next = node.next.next
    #             else:
    #                 node.next = node.next.next
    #             return 'song successfully removed'
    #         else:
    #             node = node.next

    def removeSong(self, song_id):
        if self.head is None:
            print("Playlist is empty")
            return False

        prev, node = None, self.head
        while node is not None and node.song.song_id != song_id:
            prev = node
            node = node.next

        if node is None:
            print("Song ID not found")
            return False

        if node is self.current: #node proceeding else preceding
            self.current = node.next if node.next is not None else prev

        if prev is None: #if node is head
            self.head = node.next
        else:
            prev.next = node.next

        if node is self.tail:
            self.tail = prev #if node is tail

        self.size -= 1
        return True

    def searchSong(self, title):
        results = []
        node = self.head
        while node is not None:
            if node.song.title.lower() == title.lower():
                results.append(node.song)
            node = node.next
        return results

    def reversePlaylist(self):
        if self.head is None:
            print("Playlist is empty")
            return False
        prev = None
        node = self.head
        while node is not None:
            temp = node.next
            node.next = prev
            prev = node
            node = temp
        self.head, self.tail = self.tail, self.head
        return True

