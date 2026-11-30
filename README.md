# Transcribator 3000

A cross-platform desktop application built with Python (`customtkinter` and `faster-whisper`) for fast, offline speech-to-text transcription of local video and audio files into clean Markdown (`.md`) documents using the Whisper `large-v3` model.

## Quick Start (Download Pre-built Releases)

Download the latest portable version for your operating system from the **[Releases page](https://github.com/AcceleratorMX/transcribator-3000/releases/latest)** or via direct links:

- **[Download for Windows (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/WhisperTranscriber-Windows.zip)**
- **[Download for macOS (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/WhisperTranscriber-macOS.zip)**
- **[Download for Linux (.zip)](https://github.com/AcceleratorMX/transcribator-3000/releases/latest/download/WhisperTranscriber-Linux.zip)**

## Features

- **Offline & Private:** Runs completely locally after the initial model download. No API keys, subscriptions, or cloud uploads required.
- **Maximum Accuracy:** Powered by `faster-whisper` using the `large-v3` model and Voice Activity Detection (VAD) filtering to skip silence and prevent hallucinations.
- **Hardware Acceleration:** Automatically detects and uses NVIDIA GPUs (`cuda` with `float16`) via bundled CUDA 12 libraries, with seamless fallback to CPU (`int8`) on systems without an NVIDIA GPU (including macOS).
- **Direct Media Decoding:** Extracts and resamples audio tracks directly from video and audio containers using PyAV (`av`) without requiring a separate system-wide FFmpeg installation.
- **Markdown Export:** Outputs structured `.md` files with language detection metadata and optional segment timestamps.

## Supported Formats

`.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.mp3`, `.wav`, `.m4a`, `.ogg`, `.flac`

---

## Quick Start (Pre-built Portable Releases)

If you do not want to install Python or build the app manually, pre-built portable packages for **Windows**, **Linux**, and **macOS** are automatically generated via GitHub Actions:

1. Go to the **Actions** tab (or **Releases**) in this repository and download the archive for your OS (`WhisperTranscriber-Windows.zip`, `WhisperTranscriber-Linux.zip`, or `WhisperTranscriber-macOS.zip`).
2. Extract the archive and launch the application:
   - **Windows:** Double-click `WhisperTranscriber.exe` inside the extracted folder.
   - **Linux:** Run `./WhisperTranscriber` from the extracted folder.
   - **macOS:** Move `WhisperTranscriber.app` to your `Applications` folder (or anywhere convenient). Because the app is not signed with an Apple Developer certificate, macOS will block it on the first double-click. To open it:
     - **Right-click** (or Control-click) `WhisperTranscriber.app` -> select **Open** -> click **Open** in the confirmation dialog *(or run `xattr -cr WhisperTranscriber.app` in Terminal)*.

> **Note on First Run:** The first time you transcribe a file, the app will automatically download the `large-v3` model weights (~3 GB) from Hugging Face to your local cache (`~/.cache/huggingface/hub/`). Every subsequent run will load the model locally and work completely offline.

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
   git clone <your-repo-url>
   cd transcribator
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
  pyinstaller --noconfirm --onedir --windowed --name "WhisperTranscriber" --collect-all customtkinter --collect-all faster_whisper --collect-binaries nvidia.cublas --collect-binaries nvidia.cudnn transcribator.py
  ```

**Linux (Bash):**

  ```bash
  pyinstaller --noconfirm --onedir --windowed --name "WhisperTranscriber" --collect-all customtkinter --collect-all faster_whisper --collect-binaries nvidia.cublas --collect-binaries nvidia.cudnn transcribator.py
  ```

**macOS (Zsh/Bash):**

  ```bash
  pyinstaller --noconfirm --onedir --windowed --name "WhisperTranscriber" --collect-all customtkinter --collect-all faster_whisper transcribator.py
  ```
