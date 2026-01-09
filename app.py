import streamlit as st
import os

# ===============================
# Create folder for uploaded songs
# ===============================
SONG_DIR = "songs"
os.makedirs(SONG_DIR, exist_ok=True)

# --- Song Class ---
class Song:
    def __init__(self, title, artist, file_path):
        self.title = title
        self.artist = artist
        self.file_path = file_path
        self.next_song = None

    def __str__(self):
        return f"{self.title} by {self.artist}"

# --- MusicPlaylist Class ---
class MusicPlaylist:
    def __init__(self):
        self.head = None
        self.current_song = None
        self.length = 0

    # ===== ADD SONG (with audio file) =====
    def add_song(self, title, artist, file_path):
        new_song = Song(title, artist, file_path)
        if self.head is None:
            self.head = new_song
            self.current_song = new_song
        else:
            current = self.head
            while current.next_song:
                current = current.next_song
            current.next_song = new_song
        self.length += 1
        st.success(f"Added: {new_song}")

    # ===== DISPLAY PLAYLIST =====
    def display_playlist(self):
        if self.head is None:
            return []

        playlist_songs = []
        current = self.head
        count = 1
        while current:
            marker = "▶️ " if current == self.current_song else ""
            playlist_songs.append(
                f"{marker}{count}. {current.title} by {current.artist}"
            )
            current = current.next_song
            count += 1
        return playlist_songs

    # ===== PLAY CURRENT SONG =====
    def play_current_song(self):
        if self.current_song:
            st.info(f"Now playing: {self.current_song}")
            with open(self.current_song.file_path, "rb") as audio:
                st.audio(audio.read())
        else:
            st.warning("Playlist is empty or no song selected.")

    # ===== NEXT SONG =====
    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
        elif self.current_song:
            st.warning("End of playlist.")
        else:
            st.warning("Playlist is empty.")

    # ===== PREVIOUS SONG =====
    def prev_song(self):
        if self.head is None or self.current_song is None:
            st.warning("Playlist is empty or no song selected.")
            return

        if self.current_song == self.head:
            st.warning("Already at the beginning of the playlist.")
            return

        current = self.head
        while current.next_song != self.current_song:
            current = current.next_song
        self.current_song = current

    # ===== GET LENGTH =====
    def get_length(self):
        return self.length

    # ===== DELETE SONG (remove node + audio file) =====
    def delete_song(self, title):
        if self.head is None:
            st.error(f"Cannot delete '{title}'. Playlist is empty.")
            return

        # --- Delete head ---
        if self.head.title == title:
            song_to_delete = self.head
            self.head = self.head.next_song

            if self.current_song == song_to_delete:
                self.current_song = self.head

            self._delete_file(song_to_delete.file_path)
            self.length -= 1

            if self.length == 0:
                self.current_song = None

            st.success(f"Deleted: {title}")
            return

        # --- Delete middle / last ---
        prev = self.head
        current = self.head.next_song

        while current:
            if current.title == title:
                prev.next_song = current.next_song

                if self.current_song == current:
                    self.current_song = (
                        current.next_song if current.next_song else prev
                    )

                self._delete_file(current.file_path)
                self.length -= 1
                st.success(f"Deleted: {title}")
                return

            prev = current
            current = current.next_song

        st.error(f"Song '{title}' not found in the playlist.")

    # ===== DELETE AUDIO FILE =====
    def _delete_file(self, file_path):
        if os.path.exists(file_path):
            os.remove(file_path)

# ===============================
# Streamlit App Layout
# ===============================
st.title("🎶 Music Playlist App")

# Initialize playlist in session state
if "playlist" not in st.session_state:
    st.session_state.playlist = MusicPlaylist()

# ===== SIDEBAR : ADD SONG =====
st.sidebar.header("Add New Song")
new_title = st.sidebar.text_input("Title")
new_artist = st.sidebar.text_input("Artist")
uploaded_file = st.sidebar.file_uploader(
    "Upload Song", type=["mp3", "wav"]
)

if st.sidebar.button("Add Song to Playlist"):
    if new_title and new_artist and uploaded_file:
        file_path = os.path.join(SONG_DIR, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        st.session_state.playlist.add_song(
            new_title, new_artist, file_path
        )
    else:
        st.sidebar.warning("Please enter title, artist, and upload a song.")

# ===== SIDEBAR : DELETE SONG =====
st.sidebar.markdown("--- 🎶")
st.sidebar.header("Delete Song")
delete_title = st.sidebar.text_input("Song Title to Delete")

if st.sidebar.button("Delete Song"):
    if delete_title:
        st.session_state.playlist.delete_song(delete_title)
    else:
        st.sidebar.warning("Please enter a song title.")

# ===== MAIN : PLAYLIST DISPLAY =====
st.header("Your Current Playlist")
playlist_content = st.session_state.playlist.display_playlist()
if playlist_content:
    for song_str in playlist_content:
        st.write(song_str)
else:
    st.write("Playlist is empty. Add some songs from the sidebar!")

# ===== PLAYBACK CONTROLS =====
st.markdown("--- 🎶")
st.header("Playback Controls")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("⏪ Previous"):
        st.session_state.playlist.prev_song()
        st.session_state.playlist.play_current_song()

with col2:
    if st.button("▶️ Play Current"):
        st.session_state.playlist.play_current_song()

with col3:
    if st.button("⏩ Next"):
        st.session_state.playlist.next_song()
        st.session_state.playlist.play_current_song()

st.markdown("--- 🎶")
st.write(
    f"Total songs in playlist: "
    f"{st.session_state.playlist.get_length()} song(s)"
)

