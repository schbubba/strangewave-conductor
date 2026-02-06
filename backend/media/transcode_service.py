import os
from pathlib import Path
from backend.api.api_context import ApiContext
from backend.base_service import BaseService
import ffmpeg

class TranscodingService(BaseService):

    def __init__(self, context: ApiContext):
        super().__init__(context)
        self.command = context.ffmpeg_path

    def transcode(self, src_path: Path, dst_path: Path) -> bool:
        """Transcode a video file synchronously. Returns True on success."""
        
        # Check if already transcoded
        if dst_path.exists():
            print(f"Already transcoded: {dst_path}")
            return True
        
        print(f"Transcoding: {src_path} -> {dst_path}")
        
        try:
            (
                ffmpeg
                .input(str(src_path))
                .output(
                    str(dst_path), 
                    movflags='faststart', 
                    vcodec='copy', 
                    acodec='copy'
                )
                .run(cmd=self.command, overwrite_output=True)
            )
            print("Transcode completed successfully")
            return True
            
        except ffmpeg.Error as e:
            print("Transcode failed:")
            if e.stderr:
                print(e.stderr.decode(errors="ignore"))
            # Clean up partial file
            if dst_path.exists():
                dst_path.unlink(missing_ok=True)
            return False
            
        except FileNotFoundError:
            print("FFmpeg executable not found")
            return False