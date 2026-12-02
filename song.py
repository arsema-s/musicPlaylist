class Song:
    def __init__(self, song_id, title, artist, album, duration):
        if song_id is None or song_id == "":
            raise ValueError("song_id cannot be empty")
        for name, value in (("title", title), ("artist", artist), ("album", album)):
            if value is None or value == "":
                raise ValueError(f"{name} cannot be empty")
        if not isinstance(duration, int) or isinstance(duration, bool) or duration <= 0:
            raise ValueError("duration must be a positive integer")

        self.song_id = song_id
        self.title = title
        self.artist = artist
        self.album = album
        self.duration = duration

    def __str__(self):
        # for better-looking song prints
        return f"{self.song_id}. {self.title} - {self.artist} ({self.duration}s)"