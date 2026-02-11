import os
import uuid
from api_dto import api_dto, BaseDTO

from backend.base_service import BaseService
from backend.core.log_exceptions import log_exceptions

class Marginal:
    def __init__(self, size: int, start_pct: float = 0.0, range_size: float = 0.25, max_steps: int = 4):
        self._start_pct = start_pct
        self._total_size = size
        self._range_size = range_size
        self._max_steps = max_steps
        
    @property
    def ranges(self) -> list[range]:
        # Slicing the list of range objects to respect max_steps
        return self._get_ranges()[:self._max_steps]

    @property
    def size(self):
        # len(range) is very efficient in Python 3
        return sum(len(r) for r in self.ranges)

    def to_dict(self):
        ranges_data = [{"size": len(r), "start": r.start, "stop": r.stop} for r in self.ranges]
        return {"size": self.size, "ranges": ranges_data}

    def _get_ranges(self) -> list[range]:
        actual_start = int(self._total_size * self._start_pct)
        step = int(self._total_size * self._range_size)
        
        ranges = []
        current = actual_start
        
        for _ in range(self._max_steps):
            if current >= self._total_size:
                break
            # For the last range, extend to the end of the file
            end = min(current + step, self._total_size)
            ranges.append(range(current, end))
            current += step
        
        return ranges

    
class Header(Marginal):
    def __init__(self, size, start_pct = 0.0, range_size = 0.025, max_steps = 4):
        super().__init__(size, start_pct, range_size, max_steps)


class Footer(Marginal):
    def __init__(self, size, start_pct = 0.95, range_size = 0.025, max_steps = 2):
        super().__init__(size, start_pct, range_size, max_steps)


@api_dto
class MediaSource(BaseDTO):
    id: str
    size: int
    duration: int
    filename: str
    container: str
    video_codec: str
    audio_codec: str

    @property
    def header(self):
        header, footer = self.metadata_budget()
        return header
        
    @header.setter
    def header(self, value):
        pass
    
    @property
    def footer(self):
        header, footer = self.metadata_budget()
        return footer

    @footer.setter
    def footer(self, value):
        pass

    def metadata_budget(self):
        """
        Returns Header and Footer objects with sizes calculated
        based on the total file size.
        """

        # crude bytes/sec estimate
        bytes_per_sec = self.size / self.duration

        # target sizes
        target_duration = 1200 * 3
        target_bytes = int(bytes_per_sec * target_duration)

        # minimum / maximum clamping
        MIN_HEADER = 512 * 1024
        MAX_HEADER = 64 * 1024 * 1024 * 20
        MIN_FOOTER = 512 * 1024
        MAX_FOOTER = 128 * 1024 * 1024 * 20


        header_size = max(MIN_HEADER, min(target_bytes, MAX_HEADER))
        footer_size = max(MIN_FOOTER, min(target_bytes, MAX_FOOTER))

        header = Header(size=header_size)
        footer = Footer(size=footer_size)

        return header, footer



@api_dto
class MediaEntry(BaseDTO):
    media_id: str
    original: MediaSource
    variants: dict

@api_dto
class Registry(BaseDTO):
    media: dict[str, MediaEntry]
    media_reverse: dict
    images: dict
    images_reverse: dict


class MediaRegistry:
    _instance = None
    _initialized = False
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            instance = super().__new__(cls)
            cls._instance = instance
        return cls._instance

    def __init__(self, cache_dir: str):

        if MediaRegistry._initialized:
            return

        self.cache_dir = cache_dir
        self._registry = Registry()
        self.file_path = os.path.join(cache_dir, "media_registry.json")
        MediaRegistry._initialized = True

    async def initialize(self):
        if os.path.exists(self.file_path):
            with open(self.file_path, 'r', encoding='utf-8') as file:
                data = file.read()

            self._registry: Registry = Registry.from_json(data)

        if not self._registry:
            self._registry = Registry()

        await self._save_registry()


    async def shutdown(self):
        await self._save_registry()


    async def get_image_id(self, url: str):
        image_id = self._registry.images.get(url, None)

        if not image_id:
            image_id = str(uuid.uuid4())
            self._registry.images[url] = image_id

            await self._save_registry()

        self._registry.images_reverse[image_id] = url
        
        return image_id
    
    def get_image_url(self, image_id: str):
        url = self._registry.images_reverse.get(image_id, None)
        return url
    
    async def get_media(self, media_id: str):
        return self._registry.media.get(media_id, None)
    
    async def set_media(self, media: MediaEntry):
        self._registry.media[media.media_id] = media
        await self._save_registry()
        
    async def get_media_id(self, url: str, size: int=None, duration: int=None, container: str=None, video_codec: str=None, audio_codec: str=None):
        # If this URL already belongs to a media entry, reuse it
        media_id = self._registry.media_reverse.get(url)
        if media_id:
            return media_id

        # Otherwise create a new media entry
        media_id = str(uuid.uuid4())

        entry = MediaEntry(
            media_id=media_id,
            original=MediaSource(
                id=media_id,
                duration=duration,
                size=size,
                filename=url,
                container=container,
                video_codec=video_codec,
                audio_codec=audio_codec,
            ),
            variants={}
        )

        self._registry.media[media_id] = entry
        self._registry.media_reverse[url] = media_id

        await self._save_registry()
        return media_id

    def get_media_url(self, media_id: str):
        entry = self._registry.media.get(media_id)
        if not entry:
            return None

        return entry.original.filename
    
    async def _save_registry(self):
        await self._registry.save_json_file(self.file_path, indent=2)