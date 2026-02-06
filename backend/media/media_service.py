import os
import hashlib
import asyncio
from pathlib import Path
from aiohttp import ClientSession
from aiohttp import web
import aiohttp
from backend.api.response_status import Status
from backend.api.api_context import ApiContext
from backend.media.media_registry import MediaRegistry

from backend.base_service import BaseService

class DownloadInfo:
    """Tracks active download progress"""
    def __init__(self, file_path: Path, total_size: int, url: str):
        self.file_path = file_path
        self.total_size = total_size
        self.url = url
        self.bytes_downloaded = 0
        self.is_ready = False
        self.download_task = None
        self.is_complete = False
        self.error = None

class MediaService(BaseService):

    def __init__(self, cache_dir: str, media_registry: MediaRegistry, transcode_service=None):
        super().__init__(ApiContext())

        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.media_registry = media_registry
        self.transcode_service = transcode_service
        self.active_downloads = {}
        self.download_threshold = 0.03  # 3%

    async def initialize(self):
        return await super().initialize()
    
    async def shutdown(self):
        for download_info in self.active_downloads.values():
            if download_info.download_task:
                download_info.download_task.cancel()
        return await super().shutdown()

    def _get_response(self, status: Status, message=None, data=None):
        result = {"status": status.name}
        if message:
            result["message"] = message
        if data:
            result["data"] = data
        return web.json_response(result, status=self._status_to_http(status))
    
    def _status_to_http(self, status: Status) -> int:
        mapping = {
            Status.NOT_FOUND: 404,
            Status.INTERNAL_SERVER_ERROR: 500,
            Status.SUCCESS: 200,
        }
        return mapping.get(status, 500)
    
    def _get_cache_path(self, media_id: str, extension: str = 'mp4') -> Path:
        safe_filename = hashlib.md5(media_id.encode()).hexdigest()
        return self.cache_dir / f"{safe_filename}.{extension}"
    
    async def _download_complete_file(self, url: str, dst_path: Path) -> bool:
        """Download entire file. Simple and blocking."""
        print(f"[download] Downloading {url} -> {dst_path}")
        
        try:
            async with ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=None)) as resp:
                    if resp.status != 200:
                        print(f"[download] HTTP error {resp.status}")
                        return False
                    
                    with open(dst_path, 'wb') as f:
                        async for chunk in resp.content.iter_chunked(1024 * 1024):
                            f.write(chunk)
                    
                    print(f"[download] SUCCESS: {dst_path}")
                    return True
                    
        except Exception as e:
            print(f"[download] ERROR: {e}")
            if dst_path.exists():
                dst_path.unlink(missing_ok=True)
            return False
    
    async def serve_media(self, request):
        """Serve media with simple download + optional transcode flow"""
        media_id = request.match_info.get('media_id')
        
        if not media_id:
            return self._get_response(Status.NOT_FOUND, "Media ID required")
        
        print(f"\n=== Serving media request for {media_id} ===")
        
        # Get URL from registry
        media_url = self.media_registry.get_media_url(media_id)
        if not media_url:
            return self._get_response(Status.NOT_FOUND, f"Media not found: {media_id}")
        
        print(f"URL: {media_url}")
        
        # Determine file extension
        url_path = Path(media_url)
        source_ext = url_path.suffix[1:] if url_path.suffix else 'mkv'
        needs_transcode = source_ext.lower() not in ['mp4', 'm4v', 'mp3']
        
        # Determine final file to serve
        if needs_transcode:
            # Will serve transcoded MP4
            source_path = self._get_cache_path(media_id, source_ext)
            final_path = self._get_cache_path(media_id, 'mp4')
            
            # Check if already transcoded
            if not final_path.exists():
                print(f"Need to transcode {source_ext} -> mp4")
                
                # Download source if not cached
                if not source_path.exists():
                    print(f"Downloading source file...")
                    success = await self._download_complete_file(media_url, source_path)
                    if not success:
                        return self._get_response(Status.INTERNAL_SERVER_ERROR, "Download failed")
                
                # Transcode (blocking, synchronous)
                if self.transcode_service:
                    print(f"Transcoding...")
                    success = self.transcode_service.transcode(source_path, final_path)
                    if not success:
                        return self._get_response(Status.INTERNAL_SERVER_ERROR, "Transcode failed")
                else:
                    return self._get_response(Status.INTERNAL_SERVER_ERROR, "Transcode service not available")
        else:
            # Serve MP4 directly
            final_path = self._get_cache_path(media_id, source_ext)
            
            # Download if not cached
            if not final_path.exists():
                print(f"Downloading...")
                success = await self._download_complete_file(media_url, final_path)
                if not success:
                    return self._get_response(Status.INTERNAL_SERVER_ERROR, "Download failed")
        
        # At this point, final_path exists and is ready to serve
        print(f"Serving file: {final_path}")
        
        # Get file size
        try:
            file_size = final_path.stat().st_size
        except OSError as e:
            return self._get_response(Status.INTERNAL_SERVER_ERROR, f"Error accessing file: {e}")
        
        # Parse Range header
        range_header = request.headers.get('Range', '')
        has_range_header = bool(range_header)
        
        # Determine range
        if range_header.startswith('bytes='):
            try:
                range_spec = range_header[6:]
                if '-' in range_spec:
                    parts = range_spec.split('-')
                    start = int(parts[0]) if parts[0] else 0
                    end = int(parts[1]) if parts[1] else file_size - 1
                else:
                    start = 0
                    end = file_size - 1
            except (ValueError, IndexError):
                start = 0
                end = file_size - 1
        else:
            start = 0
            end = file_size - 1
        
        # Validate range
        if start < 0 or end >= file_size or start > end:
            return web.Response(
                status=416,
                reason='Range Not Satisfiable',
                headers={'Content-Range': f'bytes */{file_size}'}
            )
        
        print(f"Range: {start}-{end}/{file_size}")
        
        # Build headers
        headers = {
            'Content-Type': 'video/mp4',
            'Accept-Ranges': 'bytes',
            'Connection': 'keep-alive',
            'Server': 'Python/aiohttp MediaServer/1.0'
        }
        
        # Status code: 206 if Range header, else 200
        if has_range_header:
            headers['Content-Range'] = f'bytes {start}-{end}/{file_size}'
            headers['Content-Length'] = str(end - start + 1)
            status = 206
            reason = 'Partial Content'
        else:
            headers['Content-Length'] = str(file_size)
            status = 200
            reason = 'OK'
        
        print(f"Response: {status} {reason}")
        
        # Stream file
        response = web.StreamResponse(status=status, reason=reason, headers=headers)
        await response.prepare(request)
        
        try:
            buffer_size = 64 * 1024  # 64KB
            
            with open(final_path, 'rb') as f:
                f.seek(start)
                bytes_remaining = end - start + 1
                total_written = 0
                
                while bytes_remaining > 0:
                    chunk_size = min(buffer_size, bytes_remaining)
                    chunk = f.read(chunk_size)
                    
                    if not chunk:
                        print(f"ERROR: Unexpected EOF")
                        break
                    
                    await response.write(chunk)
                    bytes_remaining -= len(chunk)
                    total_written += len(chunk)
                    
                    if bytes_remaining > 0:
                        await asyncio.sleep(0.001)
                
                print(f"Stream complete: {total_written} bytes")
            
            await response.write_eof()
            
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError) as e:
            print(f"Client disconnected (normal): {e}")
        except asyncio.CancelledError:
            print("Request cancelled (normal)")
            raise
        except Exception as e:
            print(f"ERROR: {e}")
            raise
        
        return response