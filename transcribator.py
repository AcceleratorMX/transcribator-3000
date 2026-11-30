import os
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

import platform
import site
import sys
import threading
import traceback
from pathlib import Path
from tkinter import filedialog, messagebox
import av
import ctranslate2
import customtkinter as ctk
import numpy as np

MODEL_NAME = "large-v3"


def _register_cuda_libs():
    system = platform.system()
    if system == "Darwin":
        return

    search_roots = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        search_roots.append(sys._MEIPASS)
    search_roots.extend(site.getsitepackages())
    search_roots.append(site.getusersitepackages())

    sub_dir = "bin" if system == "Windows" else "lib"
    env_var = "PATH" if system == "Windows" else "LD_LIBRARY_PATH"

    for root in search_roots:
        for rel in (
            "",
            os.path.join("nvidia", "cublas", sub_dir),
            os.path.join("nvidia", "cudnn", sub_dir),
        ):
            lib_dir = os.path.join(root, rel)
            if os.path.isdir(lib_dir):
                os.environ[env_var] = lib_dir + os.pathsep + os.environ.get(env_var, "")
                if system == "Windows" and hasattr(os, "add_dll_directory"):
                    os.add_dll_directory(lib_dir)


_register_cuda_libs()

try:
    HAS_CUDA = platform.system() != "Darwin" and ctranslate2.get_cuda_device_count() > 0
except Exception:
    HAS_CUDA = False

from faster_whisper import WhisperModel


class WhisperTranscriberApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Whisper Markdown Transcriber (large-v3)")
        self.geometry("620x460")
        self.resizable(False, False)
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.input_path = ctk.StringVar()
        self.output_path = ctk.StringVar()
        self.device_choice = ctk.StringVar(value="cuda" if HAS_CUDA else "cpu")
        self.include_timestamps = ctk.BooleanVar(value=True)
        self.is_running = False

        self._build_ui()

    def _build_ui(self):
        pad_x = 20

        header = ctk.CTkLabel(
            self,
            text="Local Video / Audio Transcription to Markdown",
            font=ctk.CTkFont(size=18, weight="bold"),
        )
        header.pack(pady=(18, 12), padx=pad_x, anchor="w")

        # Input file selection
        ctk.CTkLabel(self, text="1. Input video or audio file:").pack(
            padx=pad_x, anchor="w"
        )
        in_frame = ctk.CTkFrame(self, fg_color="transparent")
        in_frame.pack(fill="x", padx=pad_x, pady=(4, 12))

        ctk.CTkEntry(
            in_frame,
            textvariable=self.input_path,
            placeholder_text="Select a file (.mp4, .mkv, .mp3, .wav, .m4a...)",
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(
            in_frame, text="Browse...", width=100, command=self._select_input
        ).pack(side="right")

        # Output .md file selection
        ctk.CTkLabel(self, text="2. Output .md file path and name:").pack(
            padx=pad_x, anchor="w"
        )
        out_frame = ctk.CTkFrame(self, fg_color="transparent")
        out_frame.pack(fill="x", padx=pad_x, pady=(4, 14))

        ctk.CTkEntry(
            out_frame,
            textvariable=self.output_path,
            placeholder_text="Output path (.md)",
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))
        ctk.CTkButton(
            out_frame, text="Save As...", width=100, command=self._select_output
        ).pack(side="right")

        # Settings bar
        opts_frame = ctk.CTkFrame(self)
        opts_frame.pack(fill="x", padx=pad_x, pady=(0, 14))

        ctk.CTkLabel(
            opts_frame,
            text=f"Model: {MODEL_NAME}",
            font=ctk.CTkFont(weight="bold"),
        ).grid(row=0, column=0, padx=(14, 24), pady=12, sticky="w")

        ctk.CTkLabel(opts_frame, text="Device:").grid(
            row=0, column=1, padx=(0, 6), pady=12, sticky="w"
        )
        device_values = ["cuda", "cpu"] if HAS_CUDA else ["cpu"]
        ctk.CTkOptionMenu(
            opts_frame,
            variable=self.device_choice,
            values=device_values,
            width=95,
        ).grid(row=0, column=2, padx=(0, 24), pady=12)

        ctk.CTkCheckBox(
            opts_frame,
            text="Timestamps",
            variable=self.include_timestamps,
        ).grid(row=0, column=3, padx=(0, 12), pady=12)

        # Progress bar and status
        self.status_label = ctk.CTkLabel(
            self,
            text=f"Ready (OS: {platform.system()} | CUDA available: {'Yes' if HAS_CUDA else 'No'})",
            text_color="gray75",
        )
        self.status_label.pack(padx=pad_x, anchor="w")

        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(fill="x", padx=pad_x, pady=(6, 16))
        self.progress.set(0)

        # Start button
        self.run_btn = ctk.CTkButton(
            self,
            text="Transcribe to .md",
            height=42,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._start_transcription,
        )
        self.run_btn.pack(fill="x", padx=pad_x, pady=(0, 16))

    def _select_input(self):
        file_path = filedialog.askopenfilename(
            title="Select Media File",
            filetypes=[
                ("Media files", "*.mp4 *.mkv *.avi *.mov *.webm *.mp3 *.wav *.m4a *.ogg *.flac"),
                ("All files", "*.*"),
            ],
        )
        if file_path:
            normalized = str(Path(file_path))
            self.input_path.set(normalized)
            if not self.output_path.get():
                self.output_path.set(str(Path(normalized).with_suffix(".md")))

    def _select_output(self):
        initial_name = "transcript.md"
        initial_dir = None
        if self.input_path.get():
            p = Path(self.input_path.get())
            initial_name = p.with_suffix(".md").name
            initial_dir = str(p.parent)

        file_path = filedialog.asksaveasfilename(
            title="Save Transcript As",
            initialdir=initial_dir,
            initialfile=initial_name,
            defaultextension=".md",
            filetypes=[("Markdown file", "*.md"), ("All files", "*.*")],
        )
        if file_path:
            self.output_path.set(str(Path(file_path)))

    @staticmethod
    def _format_ts(seconds: float) -> str:
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        if hrs > 0:
            return f"{hrs:02d}:{mins:02d}:{secs:02d}"
        return f"{mins:02d}:{secs:02d}"

    @staticmethod
    def _load_audio_16k(file_path: str) -> np.ndarray:
        with av.open(file_path, mode="r") as container:
            resampler = av.audio.resampler.AudioResampler(
                format="fltp", layout="mono", rate=16000
            )
            chunks = []
            for frame in container.decode(audio=0):
                for resampled_frame in resampler.resample(frame):
                    chunks.append(resampled_frame.to_ndarray().flatten())
            for resampled_frame in resampler.resample(None):
                chunks.append(resampled_frame.to_ndarray().flatten())
        return np.concatenate(chunks) if chunks else np.array([], dtype=np.float32)

    def _start_transcription(self):
        if self.is_running:
            return

        src = self.input_path.get().strip()
        dst = self.output_path.get().strip()

        if not src or not os.path.isfile(src):
            messagebox.showerror("Error", "Please select a valid input file.")
            return
        if not dst:
            messagebox.showerror("Error", "Please specify a destination path for the .md file.")
            return

        self.is_running = True
        self.run_btn.configure(state="disabled", text="Processing...")
        self.progress.set(0)

        thread = threading.Thread(target=self._worker, args=(src, dst), daemon=True)
        thread.start()

    def _worker(self, src: str, dst: str):
        try:
            device = self.device_choice.get()
            compute_type = "float16" if device == "cuda" else "int8"

            self._update_status(f"Loading '{MODEL_NAME}' model on {device.upper()}...")
            model = WhisperModel(MODEL_NAME, device=device, compute_type=compute_type)

            self._update_status("Extracting and decoding audio track...")
            audio_array = self._load_audio_16k(src)

            self._update_status("Transcribing speech...")
            segments, info = model.transcribe(
                audio_array,
                vad_filter=True,
                beam_size=5,
                condition_on_previous_text=False,
            )

            total_duration = info.duration or 1.0
            lines = [
                f"# Transcript: {Path(src).name}\n",
                f"- **Language:** `{info.language}` (probability {info.language_probability:.0%})",
                f"- **Model:** `{MODEL_NAME}` (`{device}`)\n",
                "---\n",
            ]

            with_ts = self.include_timestamps.get()

            for seg in segments:
                text = seg.text.strip()
                if not text:
                    continue
                if with_ts:
                    ts = f"**[{self._format_ts(seg.start)} - {self._format_ts(seg.end)}]**"
                    lines.append(f"{ts} {text}\n")
                else:
                    lines.append(f"{text}\n")

                pct = min(seg.end / total_duration, 1.0)
                self.after(0, self.progress.set, pct)
                self._update_status(
                    f"Transcribing: {pct:.0%} ({self._format_ts(seg.end)} / {self._format_ts(total_duration)})"
                )

            Path(dst).parent.mkdir(parents=True, exist_ok=True)
            with open(dst, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            self.after(0, self.progress.set, 1.0)
            self._update_status("Done! File saved successfully.")
            self.after(
                0,
                lambda: messagebox.showinfo("Success", f"Transcript saved to:\n{dst}"),
            )

        except Exception as e:
            err_msg = f"{e}\n\n{traceback.format_exc()}"
            self._update_status("Error during processing.")
            self.after(0, lambda: messagebox.showerror("Transcription Error", err_msg))
        finally:
            self.is_running = False
            self.after(
                0,
                lambda: self.run_btn.configure(state="normal", text="Transcribe to .md"),
            )

    def _update_status(self, text: str):
        self.after(0, lambda: self.status_label.configure(text=text))


if __name__ == "__main__":
    app = WhisperTranscriberApp()
    app.mainloop()