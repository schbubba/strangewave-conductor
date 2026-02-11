import hashlib
import os
from pathlib import Path
import aiofiles
import asyncio
from aiohttp import ClientSession
from aiohttp import web

from backend.api.api_context import ApiContext
from backend.api.api_request import ApiRequest
from backend.api.response_status import Status
from backend.base_service import BaseService
from backend.media.media_registry import MediaEntry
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

class MkvHandler(BaseService):

    def __init__(self, context: ApiContext):
        super().__init__(context)
        self.cache_dir = context.cache_dir

        self.active_downloads = {}
        self.download_threshold = 0.03  # 3%

    async def shutdown(self):
        for download_info in self.active_downloads.values():
            if download_info.download_task:
                download_info.download_task.cancel()

        await super().shutdown()

    async def _send_download_complete(self, media: MediaEntry):
        """Test endpoint to trigger SSE event"""
        
        data = EventData()
        data.data = {}
        data.data["itemId"] = media.media_id
        data.data["message"] = f"Download complete: {media.media_id}"
        data.type = 'intent'
        data.action = 'download_complete'
        
        # Send to specific client
        await self.sse_service.broadcast(data)

    def _get_cache_path(self, media_id: str, extension: str = 'mp4') -> Path:
        safe_filename = hashlib.md5(media_id.encode()).hexdigest()
        return Path(f"{self.cache_dir} /{safe_filename}.{extension}")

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
        media: MediaEntry,
        src_range: range, 
        filename: Path, 
        dst_start: int = 0,
    ):
        """Download specific byte range and write to file at offset"""
        headers = {'Range': f'bytes={src_range.start}-{src_range.stop - 1}'}


        if media.original.size > src_range.start and media.original.size > src_range.stop:
            async with ClientSession() as session:
                async with session.get(media.original.filename, headers=headers) as resp:
                    if resp.status != 206:
                        print(f"[download_range] Failed {src_range}: {resp.status}")
                        print(resp.headers)

                        return False

                    data = await resp.read()

                    async with aiofiles.open(filename, 'rb+') as f:
                        await f.seek(dst_start)
                        await f.write(data)

                    print(f"[download_range] Wrote {len(data):,} bytes to {filename} @ {dst_start:,}")
                    return True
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
                    self._download_range(media, r, meta_path, dst_start=r.start)
                )
            )

        # FOOTER: packed immediately after header
        cursor = header.size
        for r in footer.ranges:
            length = r.stop - r.start
            tasks.append(
                asyncio.create_task(
                    self._download_range(media, r, meta_path, dst_start=cursor)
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
        media: MediaEntry,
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
                        
                        # Log every 10 chunks
                        if chunk_count % 10 == 0:
                            print(
                                f"[background] Progress: {progress_pct:.1f}% "
                                f"({downloaded_bytes:,} / {total_size:,} bytes) "
                                f"[Chunk {chunk_count}]"
                            )
            
            print(f"[background] Download complete - 100% ({downloaded_bytes:,} bytes in {chunk_count} chunks)")
            download_info.bytes_downloaded = total_size
            await self._send_download_complete(media)
            return True
            
        except Exception as e:
            print(f"[background] ERROR after {downloaded_bytes:,} bytes ({(downloaded_bytes/total_size)*100:.1f}%): {e}")
            download_info.error = str(e)
            # Clean up partial file
            if dst_path.exists():
                dst_path.unlink(missing_ok=True)
            return False
    
    async def _prepare_mkv_transcode(self, media):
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
                    self._download_complete_and_retranscode(media, mkv_clean_path, mp4_path, download_info)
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
            lambda: self.transcode_service.transcode(mkv_path, mp4_path, duration=duration, overwrite=True)
        )
        
        if not success:
            print(f"[prepare_mkv] Transcode failed")
            return None

        print(f"[prepare_mkv] Initial MP4 ready to serve: {mp4_path}")

        # Step 4: Start background download with tracking
        download_info = DownloadInfo(mkv_clean_path, media.original.size, media.original.filename)
        self.active_downloads[media.media_id] = download_info
        
        asyncio.create_task(
            self._download_complete_and_retranscode(media, mkv_clean_path, mp4_path, download_info)
        )

        return mp4_path
    
    async def _download_complete_and_retranscode(self, media: MediaEntry, clean_mkv_path: Path, mp4_path: Path, download_info: DownloadInfo):
        """
        Background task: Download complete clean MKV with progress tracking, then retranscode.
        """
        if clean_mkv_path.exists():
            print(f"[retranscode] Clean MKV already exists, skipping download")
            download_info.is_complete = True
        else:
            print(f"[retranscode] Downloading complete clean MKV file")
            
            success = await self._download_complete_file_chunked_tracked(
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
            lambda: self.transcode_service.transcode(clean_mkv_path, mp4_temp_path, duration=duration, overwrite=True)
        )
        
        if success:
            # Replace old MP4 with new high-quality one
            print(f"[retranscode] Replacing initial MP4 with high-quality version")
            mp4_temp_path.replace(mp4_path)
            print(f"[retranscode] High-quality MP4 ready")
            media.original.size = os.path.getsize(mp4_path)
            self.media_registry.set_media(media)
        else:
            print(f"[retranscode] High-quality transcode failed, keeping initial MP4")
            if mp4_temp_path.exists():
                mp4_temp_path.unlink(missing_ok=True)
        
        # Clean up tracking
        if media.media_id in self.active_downloads:
            del self.active_downloads[media.media_id]
    

    async def _serve_cached_file(self, request: ApiRequest, file_path: Path, media_id: str = None):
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
        has_range_header = request.has_range
        
        if has_range_header:
            start = request.range.start
            end = request.range.stop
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
                safe_ratio = 0.2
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
    