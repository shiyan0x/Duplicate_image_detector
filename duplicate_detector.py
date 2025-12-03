import hashlib
import os
import sys

def calculate_hash(filepath, block_size=65536):
    """Calculates the MD5 hash of a file."""
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            buf = f.read(block_size)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(block_size)
        return hasher.hexdigest()
    except OSError as e:
        print(f"Error reading {filepath}: {e}")
        return None

def find_duplicates(folder_path):
    """Scans the folder and identifies duplicate image files."""
    if not os.path.isdir(folder_path):
        print(f"Error: '{folder_path}' is not a valid directory.")
        return {}

    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'}
    files_by_size = {}
    duplicates = {}

    print(f"Scanning '{folder_path}' for duplicate images...")
    
    # Step 1: Group by file size
    for root, dirs, files in os.walk(folder_path):
        for filename in files:
            # Check extension
            ext = os.path.splitext(filename)[1].lower()
            if ext not in image_extensions:
                continue

            filepath = os.path.join(root, filename)
            try:
                file_size = os.path.getsize(filepath)
                if file_size in files_by_size:
                    files_by_size[file_size].append(filepath)
                else:
                    files_by_size[file_size] = [filepath]
            except OSError as e:
                print(f"Error accessing {filepath}: {e}")

    # Step 2: Check hashes for files with same size
    for size, file_list in files_by_size.items():
        if len(file_list) < 2:
            continue
        
        hashes = {}
        for filepath in file_list:
            file_hash = calculate_hash(filepath)
            if file_hash:
                if file_hash in hashes:
                    if file_hash not in duplicates:
                        duplicates[file_hash] = [hashes[file_hash]]
                    duplicates[file_hash].append(filepath)
                else:
                    hashes[file_hash] = filepath

    return duplicates, len(files_by_size)

def print_results(duplicates, total_scanned):
    """Prints the found duplicates."""
    print(f"\nScanned {total_scanned} groups of files (by size).")
    if not duplicates:
        print("No duplicate images found.")
        return

    print(f"Found {len(duplicates)} sets of duplicates:")
    for file_hash, file_list in duplicates.items():
        print(f"\nHash: {file_hash}")
        for filepath in file_list:
            print(f"  - {filepath}")

def main():
    if len(sys.argv) > 1:
        folder_path = sys.argv[1]
    else:
        folder_path = input("Enter the path to the image folder: ").strip()
        # Remove quotes if user copied path as "path"
        if folder_path.startswith('"') and folder_path.endswith('"'):
            folder_path = folder_path[1:-1]

    duplicates, scanned_count = find_duplicates(folder_path)
    print_results(duplicates, scanned_count)

if __name__ == "__main__":
    main()
