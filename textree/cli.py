#!/usr/bin/env python3
"""CLI tool to generate directory structures from text files."""

import sys
from pathlib import Path
from typing import Iterator
import click


def parse_structure(lines: Iterator[str]) -> list[tuple[int, str, bool]]:
    """Parse indented text into (depth, name, is_file) tuples."""
    return [
        (
            len(line) - len(line.lstrip()),
            line.strip().rstrip('/'),
            not line.strip().endswith('/')
        )
        for line in lines
        if line.strip() and not line.strip().startswith('#')
    ]


def create_structure(base: Path, items: list[tuple[int, str, bool]]) -> None:
    """Create directories and files from parsed structure."""
    path_stack = [base]
    prev_depth = -1

    for depth, name, is_file in items:
        depth_diff = depth - prev_depth
        
        if depth_diff > 0:
            pass  # going deeper, stack is correct
        else:
            # going back up or same level
            path_stack = path_stack[:depth + 1]
        
        current_path = path_stack[-1] / name
        
        if is_file:
            current_path.parent.mkdir(parents=True, exist_ok=True)
            current_path.touch()
        else:
            current_path.mkdir(parents=True, exist_ok=True)
            path_stack.append(current_path)
        
        prev_depth = depth


@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
@click.option('-o', '--output', type=click.Path(path_type=Path), 
              help='Output directory (default: current directory)')
@click.option('-d', '--dry-run', is_flag=True, 
              help='Show what would be created without creating it')
def main(input_file: Path, output: Path | None, dry_run: bool) -> None:
    """Generate directory structure from text file.
    
    Format:
      - Directories end with /
      - Files don't end with /
      - Indentation defines nesting
      - Lines starting with # are ignored
    """
    output = output or Path.cwd()
    
    with input_file.open() as f:
        items = parse_structure(f)
    
    if dry_run:
        click.echo(f"Would create in {output}:")
        for _, name, is_file in items:
            click.echo(f"  {'📄' if is_file else '📁'} {name}")
    else:
        create_structure(output, items)
        click.echo(f"✓ Created structure in {output}")


if __name__ == '__main__':
    main()