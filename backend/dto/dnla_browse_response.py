import json
from api_dto import api_dto, BaseDTO
import re

@api_dto
class BrowseResponse(BaseDTO):
    result: str
    number_returned: int
    total_matches: int
    update_id: int
 
@api_dto
class Body(BaseDTO):
    browse_response: BrowseResponse
 
@api_dto
class Envelope(BaseDTO):
    body: Body
 
@api_dto
class AlbumArtURI(BaseDTO):
    _text: str


@api_dto
class Res(BaseDTO):
    text: str

@api_dto
class Container(BaseDTO):
    title: str
    album_art_uri: list[AlbumArtURI]
    container_class: str
    id: int
    child_count: int
    parent_id: int
    restricted: int
    date: str

@api_dto
class Res(BaseDTO):
    duration: str
    resolution: str
    bitrate: int
    nr_audio_channels: int
    sample_frequency: int
    color_depth: int
    _text: str
    size: int
    protocol_info: str
        
    @property
    def media_type(self) -> str | None:
        """
        audio | video | image | application
        """
        if not self.content_type:
            return None
        return self.content_type.split("/", 1)[0]

    @property
    def is_image(self) -> bool:
        return self.media_type == 'image'


    @property
    def is_jpeg(self) -> bool:
        if not self.content_type:
            return False
        return self.content_type.lower().endswith("/jpeg") or self.content_type.lower().endswith("/jpg")
        
    @property
    def is_png(self) -> bool:
        if not self.content_type:
            return False
        return self.content_type.lower().endswith("/png")

    @property
    def content_type(self) -> str | None:
        if not self.protocol_info:
            return None

        parts = self.protocol_info.split(":", 3)
        if len(parts) < 3:
            return None

        return parts[2]  

    @property
    def video_codec(self) -> str | None:
        if not self.protocol_info:
            return None
        
        parts = self.protocol_info.split(':')
        if len(parts) < 4:
            return "Unknown"

        mime_type = parts[2]
        dlna_params = parts[3]

        if "AVC_MP4" in dlna_params:
            return "h264"
        elif "AVC_MKV" in dlna_params:
            return "h264"
        elif "HEVC" in dlna_params:
            return "hevc"
        elif "MPEG" in mime_type:
            return "mpeg2"
        elif "WMV" in mime_type:
            return "wmv"

        return "unknown"

    
    @property
    def audio_codec(self) -> str | None:
        if not self.protocol_info:
            return None
        
        parts = self.protocol_info.split(':')
        if len(parts) < 4:
            return "Unknown"
        
        mime_type = parts[2]
        params = parts[3]
        
        # Check for specific codec in DLNA profile name (DLNA.ORG_PN)
        if 'DLNA.ORG_PN=' in params:
            profile = params.split('DLNA.ORG_PN=')[1].split(';')[0]
            # Common Mapping
            if 'MP3' in profile: return 'mp3'
            if 'AAC' in profile: return 'aac'
            if 'FLAC' in profile: return 'flac'
            if 'AC3' in profile: return 'ac3'
            if 'MP4' in profile: return 'aac'  

            return profile # Return raw profile if no direct map
        
        # Fallback to MIME type
        if 'audio/mpeg' in mime_type: return 'mp3'
        if 'audio/x-flac' in mime_type: return 'flac'
        
        return "Unknown"
    
    @property
    def is_media(self) -> bool:
        return self.media_type in {"audio", "video"}


    @property
    def url(self):
        return self._text

@api_dto
class Item(BaseDTO):
    title: str
    album: str
    artist: str
    genre: str
    date: str
    playback_count: str
    last_playback_time: str
    last_playback_position: str
    res: list[Res]
    album_art_uri: list[AlbumArtURI]
    item_class: str
    id: int
    parent_id: int
    restricted: int
    
    @property
    def url(self):
        return next((r.url for r in self.res if r.is_media), None)
    
    @property
    def thumbnail_url(self):
        res = max(
            (r for r in self.res if r.is_png),
            key=lambda r: r.resolution,
            default=None
        )

        if not res:
            res = max(
                (r for r in self.res if r.is_jpeg),
                key=lambda r: r.resolution,
                default=None
            )

        return res.url if res else None

    @property
    def protocol_info(self):
        return next((r.protocol_info for r in self.res if r.is_media), None)
    
    @property
    def size(self):
        return next((r.size for r in self.res if r.is_media), 0)

    @property
    def duration(self):
        return self._parse_timestamp_to_seconds(next((r.duration for r in self.res if r.is_media), "00:05:00"))

    @property
    def content_type(self):
        return next((r.content_type for r in self.res if r.is_media), None)
    
    @property
    def media_type(self):
        return next((r.media_type for r in self.res if r.is_media), None)
    
    @property
    def video_codec(self):
        return next((r.video_codec for r in self.res if r.is_media), None)
    
    @property
    def audio_codec(self):
        return next((r.audio_codec for r in self.res if r.is_media), None)
    
    def _parse_timestamp_to_seconds(self, timestamp: str) -> float:
        """
        Convert a timestamp string 'HH:MM:SS.mmm' to total seconds.
        Examples:
            '1:05:47.307' -> 3947.307
            '00:12:34.123' -> 754.123
        """
        parts = timestamp.split(":")
        if len(parts) != 3:
            raise ValueError(f"Invalid timestamp format: {timestamp}")

        hours = int(parts[0])
        minutes = int(parts[1])

        # seconds may have fractional part
        seconds = float(parts[2])

        total_seconds = hours * 3600 + minutes * 60 + seconds
        return total_seconds



@api_dto
class DIDLLite(BaseDTO):
    container: list[Container]
    item: list[Item]

    @classmethod
    def from_xml(cls, xml):
        xml = xml.replace("DIDL-Lite", "DIDLLite")
        return super().from_xml(xml)

    
@api_dto
class AlbumArtURI(BaseDTO):
    text: str



