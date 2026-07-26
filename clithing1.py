import argparse
from importlib.metadata import files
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
        prv.append((old_path, new_name))

        return prv

def execute_rename(prv:list[tuple[Path, Path]]) -> None:
    """Executes the renaming of files based on the preview list."""
    for old_path, new_name in prv:
        if new_name.exists():
            raise FileExistsError(f"Cannot rename {old_path} to {new_name}: target file already exists.")
        try:
            old_path.rename(new_name)
            print(f"Renamed: {old_path} -> {new_name}")
        except Exception as e:
            print(f"Error renaming {old_path}: {e}")
    
def run_rename(args) -> None:
    """Run the rename command based on parsed arguments."""
    files = discover_files(args.folder, args.match)
    if not files:
        print("No files found to rename.")
        return
    try:
        prv = build_rename(files, args.pattern, args.start)
    except ValueError as e:
        print(f"Error: {e}")
        return
    print(f"Found {len(prv)} files to rename:\n")
    for old_path, new_name in prv:
        print(f"{old_path} -> {new_name}")    
    if args.dry_run:
        print("\nDry run only - no files were changed. Remove --dry-run to apply.")

    return

    print("\nApplying changes...")
    execute_rename(prv)

def run_convert(args) -> None:
    files = discover_files(args.folder, args.match)
    if not files:
        print("No files found to convert.")
        return
    print(f"Found {len(files)} files to convert\n")
    for i in files:
        print(f"  {i.name}")


def main():
    parser=build_parser()
    args=parser.parse_args()
    try:
        if args.command == 'rename':
            run_rename(args)
        elif args.command == 'convert':
            run_convert(args)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()