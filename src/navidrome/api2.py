import  os
import aiohttp
import asyncio
import hashlib
import random
import string
from dotenv import load_dotenv

load_dotenv()



class NavidromeClient:
    def __init__(self):
        self.session = None
        self.password = os.getenv("NAVIDROME_PASSWORD")
        self.url = os.getenv("NAVIDROME_URL")

    async def start(self):
        self.session = aiohttp.ClientSession()

    def generate_token(self):
        
        salt = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(6))
        token = hashlib.md5((self.password + salt).encode('utf-8')).hexdigest()
        return token, salt

    def auth_params(self):
        token, salt = self.generate_token()

        return {
            "u": "NaviBot",
            "t": token,
            "s": salt,
            "v": "1.16.1",
            "c": "Navi Bot",
            "f": "json",
        }

    async def search_navidrome(self, query, s_type):
        params = {
            **self.auth_params(),
            "query": query,
        }
        
        url = self.url+f"/rest/{s_type}"

        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()

        try:
            return data["subsonic-response"]["searchResult2"]
        except KeyError:
            return {
                "artist": [],
                "album": [],
                "song": []
            }

    async def search_album(self, query):
        url = self.url+f"/rest/getAlbum"
        
        results = await self.search_navidrome(query, "search2")
        albums = results.get("album", [])
        if not albums:
            return []
        album_id = albums[0]["id"]


        params = {
            **self.auth_params(),
            "id": album_id
            }
        

        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
            
        try:
            return data["subsonic-response"]["album"]["song"]
        except KeyError:
            return []
    
    async def search_random(self, size):
        url = self.url+f"/rest/getRandomSongs"
    
        params = {
            **self.auth_params(),
            "size": size if size else 1
            }
        
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()

        try:
            return data["subsonic-response"]["randomSongs"]["song"]
        except KeyError:
            return []
        
    def build_stream_url(self, track_id):
        token, salt = self.generate_token()
    
        return (
            f"{self.url}/rest/stream"
            f"?id={track_id}"
            f"&u=NaviBot"
            f"&t={token}"
            f"&s={salt}"
            f"&v=1.16.1"
            f"&c=Navi%20Bot"
        )

    def get_image(self, coverArt):
        token, salt = self.generate_token()
        
        return(f"{self.url}/rest/getCoverArt?id={coverArt}&u=NaviBot&t={token}&s={salt}&v=1.16.1&c=Navi%20Bot")

    async def get_lyrics(self, track_id):
        url = self.url+f"/rest/getLyricsBySongId"

        params = {
            **self.auth_params(),
            "id": track_id
            }


        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
            
        try:
            return data["subsonic-response"]["lyricsList"]["structuredLyrics"][0]["line"]
        except KeyError:
            return []

    async def create_playlist(self, name):
        url = self.url+f"/rest/createPlaylist"

        
        params = {
            **self.auth_params(),
            "name": name
            }
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
            
        try:
            return data["subsonic-response"]["playlist"]["id"]
        except KeyError:
            return []

    async def add_to_playlist(self, id, song_id):
        url = self.url+f"/rest/updatePlaylist"
        
        
        params = {
            **self.auth_params(),
            "playlistId": id,
            "songIdToAdd": song_id
            }
        
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
        try:
            return data["subsonic-response"]["status"]
        except KeyError:
            return []

    async def get_playlist_id(self, name):
        url = self.url+f"/rest/getPlaylists"
        
        params = {
                **self.auth_params()
            }
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
        try:
            playlists = data["subsonic-response"]["playlists"]["playlist"]
            for playlist in playlists:
                if playlist["name"].lower() == name.lower():
                    return playlist["id"]
        except KeyError:
            return None

    async def get_playlist(self, id):
        url = self.url+f"/rest/getPlaylist"
    
        params = {
            **self.auth_params(),
            "id": id
            }
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
        try:
            return data["subsonic-response"]["playlist"]["entry"]
        except KeyError:
            return None

    async def get_playlists(self):
        url = self.url+f"/rest/getPlaylists"

        params = {
            **self.auth_params()
            }
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
        try:
            return data["subsonic-response"]["playlists"]["playlist"]
        except KeyError:
            return None

    async def remove_from_playlist(self, id, index):
        url = self.url+f"/rest/updatePlaylist"
    
        params = {
            **self.auth_params(),
            "playlistId": id,
            "songIndexToRemove": index,
            }
        
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()
            
        try:
            return data["subsonic-response"]["status"]
        except KeyError:
            return []

    async def get_album_songs(self, album_id):
        url = self.url+f"/rest/getAlbum"
        params_album = {
            **self.auth_params(),
            "id": album_id}
        
        async with self.session.get(url, params=params_album) as r1:
            r1.raise_for_status()
            album_data = await r1.json()
        try:
            return album_data["subsonic-response"]["album"]["song"]
        except KeyError:
             return []

    async def search_artist(self, query):
        url = self.url+f"/rest/getArtist"
        
            
        results = await self.search_navidrome(query, "search2")
        artists = results.get("artist", [])
        if not artists:
            return []
        artist_id = artists[0]["id"]
    
        params = {
            **self.auth_params(),
            "id": artist_id
            }
    
        async with self.session.get(url, params=params) as r:
            r.raise_for_status()
            data = await r.json()

        try:
            albums = data["subsonic-response"]["artist"]["album"]
        except KeyError:
            return []
        
    
        tasks = [self.get_album_songs(album["id"]) for album in albums]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        songs = []
        for album_songs in results:
            if isinstance(album_songs, Exception):
                continue
            songs.extend(album_songs)

        return songs
