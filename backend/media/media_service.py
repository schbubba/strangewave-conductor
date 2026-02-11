import os
import hashlib
import asyncio
from pathlib import Path
from aiohttp import ClientSession
from aiohttp import web
import aiohttp
import aiofiles
from functools import partial
from backend.api.api_request import ApiRequest
from backend.api.response_status import Status
from backend.api.api_context import ApiContext
from backend.media.media_registry import MediaEntry, MediaRegistry

from backend.base_service import BaseService
from backend.media.transcode_service import TranscodingService
from backend.sse.sse_service import EventData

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
        self.downloaded_ranges = []  # List of (start, end) tuples that have been downloaded

class MediaService(BaseService):

    def __init__(self, cache_dir: str, media_registry: MediaRegistry, transcode_service: TranscodingService=None):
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
    
    def _get_extension(self, container: str) -> str:
        """Map container type to file extension"""
        if container == "video/x-matroska":
            return "mkv"
        elif container == "audio/mpeg":
            return "mp3"
        else:
            return "mp4"
    
    def _create_sparse_file(self, file_path: Path, size_bytes: int):
        """Creates a sparse file of specified size"""
        try:
            with open(file_path, 'wb') as f:
                f.seek(size_bytes - 1)
                f.write(b'\0')
            print(f"[sparse] Created '{file_path}' with logical size {size_bytes:,} bytes")
        except Exception as e:
            print(f"[sparse] ERROR creating file: {e}")
            raise
    
    async def _download_range(
        self, 
        url: str, 
        src_range: range, 
        filename: Path, 
        dst_start: int = 0
    ):
        """Download specific byte range and write to file at offset"""
        headers = {'Range': f'bytes={src_range.start}-{src_range.stop - 1}'}

        async with ClientSession() as session:
            async with session.get(url, headers=headers) as resp:
                if resp.status != 206:
                    if resp.status != 200:
                        print(f"[download_range] Failed {src_range}: {resp.status}")
                        return False
                    else:
                        return True

                data = await resp.read()

                async with aiofiles.open(filename, 'rb+') as f:
                    await f.seek(dst_start)
                    await f.write(data)

                print(f"[download_range] Wrote {len(data):,} bytes to {filename} @ {dst_start:,}")
                return True
    
    async def _cache_metadata(self, media):
        """Download header and footer metadata into condensed .meta file"""
        header = media.original.header
        footer = media.original.footer

        sparse_file_size = header.size + footer.size
        meta_path = self._get_cache_path(media.media_id, 'meta')

        if meta_path.exists():
            print("[cache_meta] Metadata file already exists")
            return True

        self._create_sparse_file(meta_path, sparse_file_size)

        tasks = []

        # HEADER: direct mapping to start of file
        for r in header.ranges:
            tasks.append(
                asyncio.create_task(
                    self._download_range(media.original.filename, r, meta_path, dst_start=r.start)
                )
            )

        # FOOTER: packed immediately after header
        cursor = header.size
        for r in footer.ranges:
            length = r.stop - r.start
            tasks.append(
                asyncio.create_task(
                    self._download_range(media.original.filename, r, meta_path, dst_start=cursor)
                )
            )
            cursor += length

        results = await asyncio.gather(*tasks)
        return all(results)
    
    async def _expand_metadata(self, media):
        """Expand condensed .meta file into full-size sparse media file"""
        header = media.original.header
        footer = media.original.footer

        extension = self._get_extension(media.original.container)
        sparse_file_size = media.original.size
        sparse_file_path = self._get_cache_path(media.media_id, extension)

        if sparse_file_path.exists():
            print("[expand_meta] Sparse file already exists")
            return True

        self._create_sparse_file(sparse_file_path, sparse_file_size)

        # Condensed metadata file
        meta_path = self._get_cache_path(media.media_id, 'meta')

        async with aiofiles.open(meta_path, 'rb') as meta, \
                   aiofiles.open(sparse_file_path, 'rb+') as out:

            # Write header at start
            await meta.seek(0)
            header_bytes = await meta.read(header.size)
            await out.seek(0)
            await out.write(header_bytes)

            # Write footer at end
            await meta.seek(header.size)
            footer_bytes = await meta.read(footer.size)
            footer_dst = media.original.size - footer.size
            await out.seek(footer_dst)
            await out.write(footer_bytes)

        print("[expand_meta] Metadata expanded to sparse file")
        return True
    
    async def _download_complete_file_chunked_tracked(
        self,
        request,
        media,
        url: str,
        dst_path: Path,
        total_size: int,
        download_info: DownloadInfo,
        chunk_size: int = 4 * 1024 * 1024  # 4 MB
    ):
        """
        Background task: download entire file in chunks with progress tracking.
        Updates download_info with bytes downloaded for range limiting.
        """
        downloaded_bytes = 0
        chunk_count = 0

        print(f"[background] Starting complete file download")
        print(f"[background] URL: {url}")
        print(f"[background] Destination: {dst_path}")
        print(f"[background] Total size: {total_size:,} bytes ({total_size / (1024**2):.1f} MB)")

        try:
            async with ClientSession() as session:
                async with aiofiles.open(dst_path, 'wb') as f:
                    offset = 0

                    while offset < total_size:
                        next_end = min(offset + chunk_size, total_size) - 1
                        chunk_count += 1

                        headers = {'Range': f'bytes={offset}-{next_end}'}

                        async with session.get(url, headers=headers) as resp:
                            if resp.status not in (200, 206):
                                print(f"[background] Download failed at {offset:,}: {resp.status}")
                                return False

                            data = await resp.read()

                        await f.write(data)

                        downloaded_bytes += len(data)
                        offset += len(data)
                        
                        # Update download tracking
                        download_info.bytes_downloaded = downloaded_bytes
                        
                        # Calculate progress
                        progress_pct = (downloaded_bytes / total_size) * 100
                        
                        await self._send_download_progress(request, media, progress_pct)

                        # Log every 10 chunks
                        if chunk_count % 10 == 0:
                            print(
                                f"[background] Progress: {progress_pct:.1f}% "
                                f"({downloaded_bytes:,} / {total_size:,} bytes) "
                                f"[Chunk {chunk_count}]"
                            )
            
            print(f"[background] Download complete - 100% ({downloaded_bytes:,} bytes in {chunk_count} chunks)")
            download_info.bytes_downloaded = total_size
            return True
            
        except Exception as e:
            print(f"[background] ERROR after {downloaded_bytes:,} bytes ({(downloaded_bytes/total_size)*100:.1f}%): {e}")
            download_info.error = str(e)
            # Clean up partial file
            if dst_path.exists():
                dst_path.unlink(missing_ok=True)
            return False
    
    
    async def _prepare_mkv_transcode(self, request: ApiRequest, media):
        """
        Fast MKV transcode preparation:
        1. Download metadata (header + footer)
        2. Expand into sparse file
        3. Transcode sparse file to MP4 (starts immediately)
        4. Background: download complete MKV with progress tracking
        
        While downloading, we limit the range served to avoid serving gaps.
        Returns path to MP4 file in ~15 seconds (serves with range limiting)
        """
        print(f"[prepare_mkv] Starting fast MKV transcode for {media.media_id}")
        
        mp4_path = self._get_cache_path(media.media_id, 'mp4')
        mkv_path = self._get_cache_path(media.media_id, 'mkv')
        mkv_clean_path = self._get_cache_path(media.media_id, 'mkv.clean')
        
        # Check if already transcoded and clean file exists
        if mp4_path.exists() and mkv_clean_path.exists():
            await self._send_download_progress(request, media, 100)
            print(f"[prepare_mkv] Complete MP4 exists in cache")
            # Remove from active downloads if present
            if media.media_id in self.active_downloads:
                del self.active_downloads[media.media_id]
            return mp4_path
        
        # Check if MP4 exists but still downloading clean file
        if mp4_path.exists():
            print(f"[prepare_mkv] MP4 exists, checking download status")
            if media.media_id not in self.active_downloads and not mkv_clean_path.exists():
                # Restart background download
                print(f"[prepare_mkv] Restarting background download")
                download_info = DownloadInfo(mkv_clean_path, media.original.size, media.original.filename)
                self.active_downloads[media.media_id] = download_info
                asyncio.create_task(
                    self._download_complete_and_retranscode(request, media, mkv_clean_path, mp4_path, download_info)
                )
            return mp4_path
        
        # Step 1: Cache metadata
        success = await self._cache_metadata(media)
        if not success:
            return None

        # Step 2: Expand metadata to sparse file
        success = await self._expand_metadata(media)
        if not success:
            return None

        # Step 3: Transcode sparse file (fast initial transcode)
        print(f"[prepare_mkv] Transcoding sparse mkv -> mp4")
        
        loop = asyncio.get_event_loop()
        duration = media.duration if hasattr(media, 'duration') else None
        success = await loop.run_in_executor(
            None, 
            lambda: self.transcode_service.transcode(mkv_path, mp4_path, overwrite=True)
        )
        
        if not success:
            print(f"[prepare_mkv] Transcode failed")
            return None

        print(f"[prepare_mkv] Initial MP4 ready to serve: {mp4_path}")

        # Step 4: Start background download with tracking
        download_info = DownloadInfo(mkv_clean_path, media.original.size, media.original.filename)
        self.active_downloads[media.media_id] = download_info
        
        asyncio.create_task(
            self._download_complete_and_retranscode(request, media, mkv_clean_path, mp4_path, download_info)
        )

        return mp4_path
    
    async def _send_download_ready(self, request: ApiRequest, media: MediaEntry):
        data = EventData()
        data.data = {}
        data.data["clientUUID"] = request.client_id
        data.data["itemUUID"] = media.media_id
        data.data["status"] = "ready"
        data.data["message"] = f"Download status: {media.media_id}"
        data.type = 'intent'
        data.action = 'download_status'        

        await self.sse_service.broadcast(data)


    async def _send_download_complete(self, request: ApiRequest, media: MediaEntry):
        """Test endpoint to trigger SSE event"""
        
        data = EventData()
        data.data = {}
        data.data["clientUUID"] = request.client_id
        data.data["itemUUID"] = media.media_id
        data.data["message"] = f"Download complete: {media.media_id}"
        data.type = 'intent'
        data.action = 'download_complete'
        
        # Send to specific client
        await self.sse_service.broadcast(data)

    async def _send_download_progress(self, request: ApiRequest, media: MediaEntry, progress: float):
        data = EventData()
        data.data = {}
        data.data["clientUUID"] = request.client_id
        data.data["itemUUID"] = media.media_id
        data.data["message"] = f"Download progress: {media.media_id}"
        data.data["progress"] = str(round(progress))
        data.type = 'intent'
        data.action = 'download_progress'

        await self.sse_service.broadcast(data)

    async def _download_complete_and_retranscode(self, request: ApiRequest, media, clean_mkv_path: Path, mp4_path: Path, download_info: DownloadInfo):
        """
        Background task: Download complete clean MKV with progress tracking, then retranscode.
        """
        if clean_mkv_path.exists():
            print(f"[retranscode] Clean MKV already exists, skipping download")
            download_info.is_complete = True
        else:
            print(f"[retranscode] Downloading complete clean MKV file")
            
            success = await self._download_complete_file_chunked_tracked(
                request,
                media,
                media.original.filename,
                clean_mkv_path,
                media.original.size,
                download_info
            )
            
            if not success:
                print(f"[retranscode] Clean MKV download failed")
                download_info.error = "Download failed"
                return
            
            download_info.is_complete = True
        
        # Now retranscode from clean MKV to high-quality MP4
        print(f"[retranscode] Starting high-quality transcode from clean MKV")
        
        # Create temp path for new MP4
        mp4_temp_path = mp4_path.parent / f"{mp4_path.stem}.tmp.mp4"
        
        loop = asyncio.get_event_loop()
        duration = media.duration if hasattr(media, 'duration') else None
        success = await loop.run_in_executor(
            None,
            lambda: self.transcode_service.transcode(clean_mkv_path, mp4_temp_path, is_final=True, overwrite=True)
        )
        
        if success:
            # Replace old MP4 with new high-quality one
            print(f"[retranscode] Replacing initial MP4 with high-quality version")
            mp4_temp_path.replace(mp4_path)
            print(f"[retranscode] High-quality MP4 ready")
            await self._send_download_complete(request, media)
            await self._send_download_ready(request, media)
        else:
            print(f"[retranscode] High-quality transcode failed, keeping initial MP4")
            if mp4_temp_path.exists():
                mp4_temp_path.unlink(missing_ok=True)
        
        # Clean up tracking
        if media.media_id in self.active_downloads:
            del self.active_downloads[media.media_id]
    
    async def _proxy_stream(self, request: ApiRequest, media: MediaEntry, upstream_url: str):
        """
        Proxy mode: pass through request to upstream server and stream response back.
        No caching - just a transparent proxy for non-MKV files.
        """
        print(f"[proxy] Proxying request to {upstream_url}")
        # Forward Range header if present
        headers = {}
        if 'Range' in request.headers:
            headers['Range'] = request.headers['Range']
            print(f"[proxy] Forwarding Range: {headers['Range']}")
        
        try:
            async with ClientSession() as session:
                async with session.get(upstream_url, headers=headers) as upstream_resp:
                    if upstream_resp.status not in (200, 206):
                        print(f"[proxy] Upstream error: {upstream_resp.status}")
                        return self._get_response(
                            Status.INTERNAL_SERVER_ERROR,
                            f"Upstream server error: {upstream_resp.status}"
                        )
                    
                    # Forward response headers
                    response_headers = {
                        'Content-Type': upstream_resp.headers.get('Content-Type', 'video/mp4'),
                        'Accept-Ranges': 'bytes',
                        'Connection': 'keep-alive',
                        'Server': 'Python/aiohttp MediaServer/1.0 (Proxy Mode)'
                    }
                    
                    if 'Content-Length' in upstream_resp.headers:
                        response_headers['Content-Length'] = upstream_resp.headers['Content-Length']
                    
                    if 'Content-Range' in upstream_resp.headers:
                        response_headers['Content-Range'] = upstream_resp.headers['Content-Range']
                    
                    # Determine status code
                    status = upstream_resp.status
                    reason = upstream_resp.reason or ('Partial Content' if status == 206 else 'OK')
                    
                    print(f"[proxy] Streaming response: {status} {reason}")
                    
                    # Create streaming response
                    response = web.StreamResponse(
                        status=status,
                        reason=reason,
                        headers=response_headers
                    )
                    await response.prepare(request)
                    
                    # Stream data from upstream to client
                    total_bytes = 0
                    async for chunk in upstream_resp.content.iter_chunked(64 * 1024):
                        await response.write(chunk)
                        total_bytes += len(chunk)
                    
                    await response.write_eof()
                    
                    print(f"[proxy] Stream complete: {total_bytes:,} bytes")
                    return response
                    
        except asyncio.CancelledError:
            print("[proxy] Request cancelled (normal)")
            raise
        except Exception as e:
            print(f"[proxy] ERROR: {e}")
            return self._get_response(
                Status.INTERNAL_SERVER_ERROR,
                f"Proxy error: {str(e)}"
            )
    
    async def _serve_cached_file(self, request, file_path: Path, media_id: str = None):
        """Serve a locally cached file with range support and download-aware range limiting"""
        print(f"[serve_cached] Serving file: {file_path}")
        
        # Get file size
        try:
            file_size = file_path.stat().st_size
        except OSError as e:
            return self._get_response(
                Status.INTERNAL_SERVER_ERROR,
                f"Error accessing file: {e}"
            )
        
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
        
        # Check if download is in progress and limit range if needed
        if media_id and media_id in self.active_downloads:
            download_info = self.active_downloads[media_id]
            if not download_info.is_complete:
                # Get source file size (the MKV being downloaded)
                source_size = download_info.total_size
                bytes_downloaded = download_info.bytes_downloaded
                
                # Calculate safe end position in transcoded file
                # Assume transcoded file is roughly same size or smaller
                # Be conservative: only serve up to 80% of what's been downloaded
                safe_ratio = 0.8
                safe_source_bytes = int(bytes_downloaded * safe_ratio)
                
                # Map to transcoded file position (assume similar ratio)
                size_ratio = file_size / source_size if source_size > 0 else 1.0
                safe_transcoded_bytes = int(safe_source_bytes * size_ratio)
                
                if end > safe_transcoded_bytes:
                    old_end = end
                    end = safe_transcoded_bytes
                    print(f"[serve_cached] Download in progress: limiting range from {old_end} to {end}")
                    print(f"[serve_cached] Download progress: {bytes_downloaded:,} / {source_size:,} ({(bytes_downloaded/source_size)*100:.1f}%)")
        
        # Validate range
        if start < 0 or end >= file_size or start > end:
            return web.Response(
                status=416,
                reason='Range Not Satisfiable',
                headers={'Content-Range': f'bytes */{file_size}'}
            )
        
        print(f"[serve_cached] Range: {start}-{end}/{file_size}")
        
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
        
        print(f"[serve_cached] Response: {status} {reason}")
        
        # Stream file
        response = web.StreamResponse(status=status, reason=reason, headers=headers)
        await response.prepare(request)
        
        try:
            buffer_size = 64 * 1024  # 64KB
            
            with open(file_path, 'rb') as f:
                f.seek(start)
                bytes_remaining = end - start + 1
                total_written = 0
                
                while bytes_remaining > 0:
                    chunk_size = min(buffer_size, bytes_remaining)
                    chunk = f.read(chunk_size)
                    
                    if not chunk:
                        print(f"[serve_cached] ERROR: Unexpected EOF")
                        break
                    
                    await response.write(chunk)
                    bytes_remaining -= len(chunk)
                    total_written += len(chunk)
                    
                    if bytes_remaining > 0:
                        await asyncio.sleep(0.001)
                
                print(f"[serve_cached] Stream complete: {total_written:,} bytes")
            
            await response.write_eof()
            
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError) as e:
            print(f"[serve_cached] Client disconnected (normal): {e}")
        except asyncio.CancelledError:
            print("[serve_cached] Request cancelled (normal)")
            raise
        except Exception as e:
            print(f"[serve_cached] ERROR: {e}")
            raise
        
        return response
    
    async def serve_media(self, request: ApiRequest):
        """
        Serve media with smart routing:
        - MKV files: Cache + transcode to MP4
        - Everything else: Proxy mode (no caching)
        """
        media_id = request.media_id
        
        if not media_id:
            return self._get_response(Status.NOT_FOUND, "Media ID required")
        
        print(f"\n=== Serving media request for {media_id} ===")
        
        # Get media entry from registry
        media = await self.media_registry.get_media(media_id)
        if not media:
            return self._get_response(Status.NOT_FOUND, f"Media not found: {media_id}")
        
        upstream_url = media.original.filename
        container = media.original.container
        
        print(f"[serve] URL: {upstream_url}")
        print(f"[serve] Container: {container}")
        
        # Route based on container type
        is_mkv = container == "video/x-matroska"
        
        if is_mkv:
            # MKV files: transcode and cache
            print(f"[serve] Mode: CACHE + TRANSCODE (MKV)")
            
            if not self.transcode_service:
                return self._get_response(
                    Status.INTERNAL_SERVER_ERROR,
                    "Transcode service not available"
                )
            
            # Check if metadata is available
            if not (hasattr(media.original, 'header') and hasattr(media.original, 'footer')):
                return self._get_response(
                    Status.INTERNAL_SERVER_ERROR,
                    "MKV metadata (header/footer) not available in registry"
                )
            
            # Prepare MKV transcode (fast path with metadata)
            mp4_path = await self._prepare_mkv_transcode(request, media)
            
            if not mp4_path:
                return self._get_response(
                    Status.INTERNAL_SERVER_ERROR,
                    "MKV transcode preparation failed"
                )
            
            # Serve cached MP4
            await self._send_download_ready(request, media)
            return await self._serve_cached_file(request, mp4_path, media_id)
            
        else:
            # Non-MKV files: proxy mode (no caching)
            print(f"[serve] Mode: PROXY (no caching)")
            await self._send_download_ready(request, media)
            return await self._proxy_stream(request, media, upstream_url)