from pathlib import Path
import ffmpeg
from backend.api.api_context import ApiContext
from backend.base_service import BaseService


class TranscodingService(BaseService):

    def __init__(self, context: ApiContext):
        super().__init__(context)
        self.command = context.ffmpeg_path

    def transcode(self, src_path: Path, dst_path: Path, is_final: bool = False, overwrite: bool=False) -> bool:
        if dst_path.exists() and not overwrite:
            print(f"Already transcoded: {dst_path}")
            return True

        print(f"Transcoding: {src_path} -> {dst_path}")

        if not is_final:
            try:
                (
                    ffmpeg
                    .input(str(src_path))
                    .output(
                        str(dst_path),
                        movflags="faststart",
                        vcodec="copy",
                        acodec="copy"
                    )
                    .run(cmd=self.command, overwrite_output=True)
                )
                print("Transcode complete")
                return True

            except ffmpeg.Error as e:
                print("Transcode failed")
                if e.stderr:
                    print(e.stderr.decode(errors="ignore"))
                dst_path.unlink(missing_ok=True)
                return False
        else:
            try:
                (
                    ffmpeg
                    .input(str(src_path))
                    .output(
                        str(dst_path),
                        movflags="faststart",
                        vcodec="copy",
                        acodec="copy",
                    )
                    .run(cmd=self.command, overwrite_output=True)
                )
                print("Transcode complete")
                return True

            except ffmpeg.Error as e:
                print("Transcode failed")
                if e.stderr:
                    print(e.stderr.decode(errors="ignore"))
                dst_path.unlink(missing_ok=True)
                return False
            
    def _format_duration(self, seconds):
        hours, remainder = divmod(int(seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02}:{minutes:02}:{seconds:02}"