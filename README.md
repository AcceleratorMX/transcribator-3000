# Transcribator-3000

A cross-platform desktop application built with Python (`customtkinter` and `faster-whisper`) for fast, offline speech-to-text transcription of local video and audio files into clean Markdown (`.md`) documents using the Whisper `large-v3` model.

## Quick Start (Download Pre-built Releases)

Download the latest portable version for your operating system from the **[Releases page](https://github.com/AcceleratorMX/transcribator-3000/releases/latest)** or via direct links:

- **[Download for Windows (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/Transcribator-3000-Windows.zip)**
- **[Download for macOS (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/Transcribator-3000-macOS.zip)**
- **[Download for Linux (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/Transcribator-3000-Linux.zip)**

1. Extract the archive and launch the application:

  **Windows:** Open the extracted `Transcribator-3000` folder and double-click 
  
  `Transcribator-3000.exe` (keep `_internal` next to the `.exe`).
  
  **Linux:** Run `./Transcribator-3000` from the extracted `Transcribator-3000` folder.
  
  **macOS:** Move `Transcribator-3000.app` to your `Applications` folder (or anywhere convenient). Because the app is not signed with an Apple Developer certificate, macOS will block it on the first double-click. To open it:
  
    **Right-click** (or Control-click) `Transcribator-3000.app` -> select **Open** -> click **Open** in the confirmation dialog *(or run `xattr -cr Transcribator-3000.app` in Terminal)*.

> **Note on First Run:** The first time you transcribe a file, the app will automatically download the `large-v3` model weights (~3 GB) from Hugging Face to your local cache (`~/.cache/huggingface/hub/`). Every subsequent run will load the model locally and work completely offline.

## Features

- **Offline & Private:** Runs completely locally after the initial model download. No API keys, subscriptions, or cloud uploads required.
- **Maximum Accuracy:** Powered by `faster-whisper` using the `large-v3` model and Voice Activity Detection (VAD) filtering to skip silence and prevent hallucinations.
- **Hardware Acceleration:** Automatically detects and uses NVIDIA GPUs (`cuda` with `float16`) via bundled CUDA 12 libraries, with seamless fallback to CPU (`int8`) on systems without an NVIDIA GPU (including macOS).
- **Direct Media Decoding:** Extracts and resamples audio tracks directly from video and audio containers using PyAV (`av`) without requiring a separate system-wide FFmpeg installation.
- **Markdown Export:** Outputs structured `.md` files with language detection metadata and optional segment timestamps.

## Supported Formats

`.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`

---

## Running from Source (Developers)

### Prerequisites

- **Python 3.10+**
- **Linux (Debian/Ubuntu):** Install Tkinter and `venv` system packages:

  ```bash
  sudo apt update && sudo apt install -y python3-tk python3-venv
  ```

- **macOS (Homebrew Python only):** If you installed Python via Homebrew, ensure Tkinter is installed:

  ```bash
  brew install python-tk
  ```

### Setup & Launch

1. **Clone the repository:**

   ```bash
   git clone [https://github.com/AcceleratorMX/transcribator-3000.git](https://github.com/AcceleratorMX/transcribator-3000.git)
   cd transcribator-3000
   ```

2. **Create and activate a virtual environment:**
   **Windows (PowerShell):**

     ```powershell
     python -m venv .venv
     .\.venv\Scripts\activate
     ```

   **Linux / macOS (Bash/Zsh):**

     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies:**
   **Windows & Linux (with NVIDIA GPU / CUDA support):**

     ```bash
     pip install -r requirements-cuda.txt
     ```

   **macOS or CPU-only systems:**

     ```bash
     pip install -r requirements.txt
     ```

4. **Run the application:**

   ```bash
   python transcribator.py
   ```

---

## Building Manually with PyInstaller

If you prefer to build the standalone executable locally instead of using GitHub Actions:

**Windows (PowerShell):**

  ```powershell
  pyinstaller --noconfirm --onedir --windowed --name "Transcribator-3000" --collect-all customtkinter --collect-all faster_whisper --collect-binaries nvidia.cublas --collect-binaries nvidia.cudnn transcribator.py
  ```

**Linux (Bash):**

  ```bash
  pyinstaller --noconfirm --onedir --windowed --name "Transcribator-3000" --collect-all customtkinter --collect-all faster_whisper --collect-binaries nvidia.cublas --collect-binaries nvidia.cudnn transcribator.py
  ```

**macOS (Zsh/Bash):**

  ```bash
  pyinstaller --noconfirm --onedir --windowed --name "Transcribator-3000" --collect-all customtkinter --collect-all faster_whisper transcribator.py
  ```

## Uninstalling & Clearing Cached Model (~3 GB)

Because **Transcribator-3000** is distributed as a portable build, it does not register in system add/remove programs. To remove both the app and the downloaded `large-v3` model weights:

1. **Close the application** and delete the extracted `Transcribator-3000` folder (and the downloaded `.zip` archive).
2. **Delete the cached model folder** (`models--Systran--faster-whisper-large-v3`, or the entire `hub` folder if you do not use Hugging Face models elsewhere):
   **Windows (PowerShell or `Win + R`):**
     ```powershell
     Remove-Item -Recurse -Force "$env:USERPROFILE\.cache\huggingface\hub\models--Systran--faster-whisper-large-v3"
     ```
     *(Or open `%USERPROFILE%\.cache\huggingface\hub` in File Explorer and delete the folder manually.)*
   **macOS / Linux (Terminal):**
     ```bash
     rm -rf "$HOME/.cache/huggingface/hub/models--Systran--faster-whisper-large-v3"
     ```
