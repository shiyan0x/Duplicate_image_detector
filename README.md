# Duplicate Image Detector

A powerful and efficient Python tool to find and remove duplicate images from your folders. It features both a command-line interface (CLI) and a modern Graphical User Interface (GUI).

## Features

-   **Smart Detection**: Uses MD5 hashing to identify exact duplicates.
-   **Optimized Performance**: Groups files by size first to minimize unnecessary hashing, making it extremely fast.
-   **Image Focused**: Specifically targets image files (`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`, `.webp`).
-   **Modern GUI**: Built with `customtkinter` for a sleek, dark-mode compatible interface.
-   **Safe Deletion**: Auto-selects duplicates while keeping one original safe. Allows manual review before deletion.
-   **Standalone Executable**: Available as a `.exe` file for easy use without Python installation.

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/duplicate-image-detector.git
    cd duplicate-image-detector
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

### Graphical User Interface (GUI)

Run the GUI application:
```bash
python gui_app.py
```

1.  Click **Browse** to select the folder you want to scan.
2.  Click **Start Scan**.
3.  Review the results in the list. Duplicates are automatically selected (one copy is always preserved).
4.  Click **Delete Selected** to remove the duplicates.

### Command Line Interface (CLI)

Run the script directly from the terminal:
```bash
python duplicate_detector.py "path/to/your/images"
```

### Standalone Executable

If you don't have Python installed, you can use the generated executable found in the `dist` folder:
1.  Navigate to `dist/`.
2.  Double-click `gui_app.exe`.

## Dependencies

-   `customtkinter`: For the modern GUI.
-   `Pillow`: For image handling.
-   `pyinstaller`: For creating the executable.

## Building the Executable

To rebuild the `.exe` file yourself:
```bash
pyinstaller --noconsole --onefile --collect-all customtkinter gui_app.py
```

## License

This project is open source and available under the [MIT License](LICENSE).
