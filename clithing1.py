import argparse
from pathlib import Path
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='filetool',
        description='bulk rename and manage files'
    )
    subparsers = parser.add_subparsers(dest='command', required=True)   

#subcommands for renaming
    rename_parser = subparsers.add_parser('rename', help='rename files in bulk')
    rename_parser.add_argument('folder',type=str, help='folder containing files to rename') 
    rename_parser.add_argument('--pattern', type=str, required=True, help='naming pattern: use {n} for numbering, {ext} for extension)'
                               'Example: "file_{n}.{ext}"')
    rename_parser.add_argument('--match', type=str, default="*", help='glob pattern to match files (default: all files "*")')
    rename_parser.add_argument('--start', type=int, default=1, help='starting number for numbering (default: 1)')
    rename_parser.add_argument('--dry-run', action='store_true', help='show what would be renamed without making changes')

#subcommands for converting
    convert_parser = subparsers.add_parser('convert', help='convert files to a different format')
    convert_parser.add_argument('folder', type=str, help='folder containing files to convert')
    convert_parser.add_argument('--from', type=str, required=True, help='source file extension (e.g., "txt")')
    convert_parser.add_argument('--to', type=str, required=True, help='target file extension (e.g., "md")')
    convert_parser.add_argument('--match', type=str, default="*", help='glob pattern to match files (default: all files "*")')
    convert_parser.add_argument('--dry-run', action='store_true', help='show what would be converted without making changes')

    return parser

def discover_files(folder: str, match: str) -> list[Path]:
    """Discover files in a folder matching the glob pattern."""
    folder_path = Path(folder)
    if not folder_path.is_dir():
        raise ValueError(f"{folder} is not a valid directory.")
    return list(folder_path.glob(match))
    files= sorted(i for i in folder_path.glob(match) if i.is_file())
    return files

def build_rename(files: list[Path], pattern:str, start:int) ->list[tuple[Path, Path]]:
    """Build a list of tuples containing original and new file names based on the pattern.
       Does not perform any renaming, just shows a preview."""
    prv=[]
    used=set()
    for i, old_path in enumerate(files, start=start):
        number=str(i)
        ext=old_path.suffix.lstrip('.')
        new_stem=pattern.replace("{n}", number).replace("{ext}", ext)

        if {ext} in pattern:
            new_name=new_stem
        else:
            new_name=f"{new_stem}.{old_path.suffix}"

        if new_name in used:
            raise ValueError(f"Duplicate new file name generated: {new_name}. Please adjust the pattern or starting number.")
            used.add(new_name)
            prv.append((old_path, new_path)))

        return prv

    def execute_rename(prv:list[tuple(Path, Path]]) -> None:
        """Executes the renaming of files based on the preview list."""
        for old_path, new_path in prv:
            if new_path.exists():
                raise FileExistsError(f"Cannot rename {old_path} to {new_path}: target file already exists.")
            try:
                old_path.rename(new_path)
                print(f"Renamed: {old_path} -> {new_path}")
            except Exception as e:
                print(f"Error renaming {old_path}: {e}")
