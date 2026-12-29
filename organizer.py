import logging
import shutil
import sys
from pathlib import Path

# Extension -> category folder
EXTENSION_MAP = {
    # Documents
    ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
    ".txt": "Documents", ".ppt": "Documents", ".pptx": "Documents",
    ".xls": "Documents", ".xlsx": "Documents", ".csv": "Documents",
    # Images
    ".jpg": "Images", ".jpeg": "Images", ".png": "Images",
    ".gif": "Images", ".bmp": "Images", ".svg": "Images", ".webp": "Images",
    # Videos
    ".mp4": "Videos", ".mkv": "Videos", ".avi": "Videos",
    ".mov": "Videos", ".wmv": "Videos",
    # Archives
    ".zip": "Archives", ".rar": "Archives", ".7z": "Archives",
    ".tar": "Archives", ".gz": "Archives",
    # Code
    ".py": "Code", ".js": "Code", ".html": "Code", ".css": "Code",
    ".java": "Code", ".c": "Code", ".cpp": "Code", ".json": "Code",
}
DEFAULT_CATEGORY = "Others"
SCRIPT_NAME = Path(__file__).name

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
    handlers=[logging.FileHandler("organizer.log", encoding="utf-8"),
              logging.StreamHandler()],
)
log = logging.getLogger("organizer")


def unique_destination(dest: Path) -> Path:
    """If dest exists, return 'name (1).ext', 'name (2).ext', ... (naming collisions)."""
    if not dest.exists():
        return dest
    counter = 1
    while True:
        candidate = dest.with_name(f"{dest.stem} ({counter}){dest.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def organize(folder: Path, dry_run: bool = False) -> dict:
    stats = {"moved": 0, "skipped": 0, "errors": 0}
    by_category = {}

    for entry in folder.iterdir():
        # Only regular files; skip folders, the script itself and the log file
        if not entry.is_file() or entry.name in (SCRIPT_NAME, "organizer.log"):
            stats["skipped"] += 1
            continue

        category = EXTENSION_MAP.get(entry.suffix.lower(), DEFAULT_CATEGORY)
        target_dir = folder / category
        try:
            if not dry_run:
                target_dir.mkdir(exist_ok=True)       # create subfolder dynamically
            destination = unique_destination(target_dir / entry.name)
            if dry_run:
                log.info("[DRY RUN] %s -> %s/%s", entry.name, category, destination.name)
            else:
                shutil.move(str(entry), str(destination))
                log.info("Moved %s -> %s/%s", entry.name, category, destination.name)
            stats["moved"] += 1
            by_category[category] = by_category.get(category, 0) + 1
        except PermissionError:
            log.error("Permission denied: %s", entry.name)
            stats["errors"] += 1
        except FileExistsError:
            log.error("File already exists: %s", entry.name)
            stats["errors"] += 1
        except OSError as e:
            log.error("Could not move %s: %s", entry.name, e)
            stats["errors"] += 1

    stats["by_category"] = by_category
    return stats


def print_summary(stats: dict, dry_run: bool):
    print("\n" + "=" * 40)
    print(" FILE ORGANIZER SUMMARY" + (" (DRY RUN)" if dry_run else ""))
    print("=" * 40)
    for category, count in sorted(stats["by_category"].items()):
        print(f" {category:<12}: {count} file(s)")
    print("-" * 40)
    print(f" Total relocated : {stats['moved']}")
    print(f" Skipped         : {stats['skipped']}")
    print(f" Errors          : {stats['errors']}")
    print("=" * 40)


def main():
    print("=== AUTOMATED FILE ORGANIZER & CLEANUP UTILITY ===")
    path = sys.argv[1] if len(sys.argv) > 1 else input(
        "Enter folder path to organize (e.g. C:\\Users\\You\\Downloads): ").strip().strip('"')
    folder = Path(path).expanduser()

    if not folder.is_dir():
        print("Error: that folder does not exist.")
        return

    dry_run = input("Preview only (dry run)? (y/n): ").strip().lower() == "y"
    log.info("Organizing folder: %s", folder.resolve())
    stats = organize(folder, dry_run)
    print_summary(stats, dry_run)
    print("Log saved to organizer.log")


if __name__ == "__main__":
    main()
