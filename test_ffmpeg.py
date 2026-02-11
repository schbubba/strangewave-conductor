from datetime import datetime
from pathlib import Path
from backend.api.api_context import ApiContext
from backend.media.transcode_service import TranscodingService
from backend.media.media_registry import MediaEntry, MediaRegistry
import asyncio
import aiohttp
import aiofiles

context = ApiContext()
transcoder_service = TranscodingService(context)


async def download_range(url: str, src_range: range, filename, dst_start: int = 0):

    headers = {'Range': f'bytes={src_range.start}-{src_range.stop - 1}'}

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            if resp.status != 206:
                print(f"Failed: {src_range}: {resp.status}")
                print(f"Status: {resp.status}")
                return

            data = await resp.read()

            async with aiofiles.open(filename, 'rb+') as f:
                await f.seek(dst_start)
                await f.write(data)

            print(
                f"Wrote {len(data)} bytes "
                f"to {filename} @ {dst_start}"
            )

async def download_remaining_ranges(media: MediaEntry, dst_path: Path,
    src_path: Path = None,
    chunk_size: int = 4 * 1024 * 1024,  # 4 MB
    should_transcode: bool = False
):
    header = media.original.header
    footer = media.original.footer

    start = header.size
    end = media.original.size - footer.size

    async with aiohttp.ClientSession() as session:
        async with aiofiles.open(dst_path, 'rb+') as f:
            offset = start

            while offset < end:
                next_end = min(offset + chunk_size, end) - 1

                headers = {
                    'Range': f'bytes={offset}-{next_end}'
                }

                async with session.get(media.original.filename, headers=headers) as resp:
                    if resp.status != 206:
                        print(f"Background download failed at {offset}: {resp.status}")
                        return

                    data = await resp.read()

                await f.seek(offset)
                await f.write(data)

                offset += len(data)
    if should_transcode:
        transcoder_service.transcode(src_path, dst_path, duration=media.original.duration, overwrite=True)

def create_sparse_file(file_path, size_bytes):
    """
    Creates a sparse file of a specified size.

    :param file_path: The path to the file to create.
    :param size_bytes: The desired logical size of the file in bytes.
    """
    try:
        with open(file_path, 'wb') as f:
            # Seek to the position just before the end of the desired size
            f.seek(size_bytes - 1)
            # Write a single byte to ensure the file reaches the target size
            f.write(b'\0')
        print(f"Sparse file '{file_path}' created with logical size {size_bytes} bytes.")

    except IOError as e:
        print(f"Error creating sparse file: {e}")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")

async def cache_meta(media: MediaEntry):
    header = media.original.header
    footer = media.original.footer

    sparse_file_size = header.size + footer.size
    sparse_file_path = Path(f'{context.cache_dir}/{media.media_id}.meta')

    if sparse_file_path.exists():
        print("Metadata file already exists")
        return

    create_sparse_file(sparse_file_path, sparse_file_size)

    tasks = []

    # HEADER: direct mapping
    for r in header.ranges:
        tasks.append(asyncio.create_task(download_range( media.original.filename, r, sparse_file_path, dst_start=r.start)))

    # FOOTER: packed immediately after header
    cursor = header.size

    for r in footer.ranges:
        length = r.stop - r.start

        tasks.append(asyncio.create_task(download_range(media.original.filename, r, sparse_file_path, dst_start=cursor)))

        cursor += length

    await asyncio.gather(*tasks)

async def expand_metadata(media: MediaEntry):
    def get_extension(container):
        if container == "video/x-matroska":
            return "mkv.tmp"
        elif container == "audio/mpeg":
            return "mp3"
        else:
            return "mp4.tmp"

    header = media.original.header
    footer = media.original.footer

    # Full-size sparse media file
    sparse_file_size = media.original.size
    sparse_file_path = Path(
        f'{context.cache_dir}/{media.media_id}.{get_extension(media.original.container)}'
    )

    create_sparse_file(sparse_file_path, sparse_file_size)

    # Condensed metadata file
    meta_path = Path(f'{context.cache_dir}/{media.media_id}.meta')

    async with aiofiles.open(meta_path, 'rb') as meta, \
               aiofiles.open(sparse_file_path, 'rb+') as out:

        # ---- write header ----
        await meta.seek(0)
        header_bytes = await meta.read(header.size)

        await out.seek(0)
        await out.write(header_bytes)

        # ---- write footer ----
        await meta.seek(header.size)
        footer_bytes = await meta.read(footer.size)

        footer_dst = media.original.size - footer.size
        await out.seek(footer_dst)
        await out.write(footer_bytes)

async def download_media(media: MediaEntry):
    should_transcode = False
    await cache_meta(media)
    await expand_metadata(media)

    # Optional transcode
    if media.original.container == "video/x-matroska":
        src_path = Path(f"{context.cache_dir}/{media.media_id}.mkv.tmp")
        dst_path = Path(f"{context.cache_dir}/{media.media_id}.mp4")
        should_transcode = True
    elif media.original.container == "audio/mpeg":
        src_path = Path(f"{context.cache_dir}/{media.media_id}.mp3")
        dst_path = Path(f"{context.cache_dir}/{media.media_id}.mp3")
        should_transcode = False
    else:
        src_path = Path(f"{context.cache_dir}/{media.media_id}.mp4.tmp")
        dst_path = Path(f"{context.cache_dir}/{media.media_id}.mp4")
        should_transcode = True

    if should_transcode:
        transcoder_service.transcode(src_path, dst_path, media.original.duration, True)

    # Background full download
    asyncio.create_task(download_remaining_ranges(media, dst_path, src_path, should_transcode))


import time

async def test2(media_id):
    registry = MediaRegistry(context.cache_dir)
    await registry.initialize()
    media = await registry.get_media(media_id)

    start = time.perf_counter()

    await download_media(media)

    elapsed = time.perf_counter() - start
    print(f"download_media returned in {elapsed:.2f}s")

    if elapsed > 30:
        print("⚠️ download_media is too slow for browse-time usage")



asyncio.run(test2('7cee67f8-25b2-4fed-b5ad-0cae79deef40'))