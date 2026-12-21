from pytubefix import YouTube
from pathlib import Path
import shutil
import subprocess
import tkinter as tk
from tkinter import filedialog
import tempfile


def download_video(url, save_path):
    yt = YouTube(url)
    output_dir = Path(save_path)
    output_file = output_dir / f"{yt.video_id}.mp4"

    if output_file.exists():
        raise FileExistsError(f"Output file already exists: {output_file}")

    progressive = yt.streams.filter(
        progressive=True, file_extension="mp4"
    ).get_highest_resolution()

    if progressive is not None:
        progressive.download(
            output_path=str(output_dir),
            filename=output_file.name,
        )
    else:
        video = (
            yt.streams.filter(adaptive=True, type="video", file_extension="mp4")
            .order_by("resolution")
            .last()
        )
        audio = yt.streams.get_audio_only(subtype="mp4")

        if video is None or audio is None:
            raise RuntimeError("No compatible MP4 video and audio streams were found.")

        ffmpeg = shutil.which("ffmpeg")
        if ffmpeg is None:
            raise RuntimeError("ffmpeg is required to combine adaptive video and audio.")

        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = video.download(output_path=temp_dir)
            audio_path = audio.download(output_path=temp_dir)
            if video_path is None or audio_path is None:
                raise RuntimeError("A video or audio stream failed to download.")

            subprocess.run(
                [
                    ffmpeg,
                    "-nostdin",
                    "-i",
                    video_path,
                    "-i",
                    audio_path,
                    "-c",
                    "copy",
                    "-movflags",
                    "+faststart",
                    str(output_file),
                ],
                check=True,
            )

    print(f"Video downloaded successfully: {output_file}")

def open_file_dialog():
    folder = filedialog.askdirectory()
    if folder:
        print(f"Selected folder: {folder}")
    
    return folder


if __name__ == "__main__":
   root = tk.Tk()
   root.withdraw() 
   
   video_url = input("Please enter a YouTube url: ")
   save_dir = open_file_dialog() 
   
   if not save_dir:
       print("Invalid Save Location!")
   else:
       print("Started download")
       download_video(video_url, save_dir)
