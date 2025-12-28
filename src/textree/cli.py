#!/usr/bin/env python3
"""CLI tool to generate directory structures from text files."""

import re
from pathlib import Path
from typing import Iterator
import click


def strip_tree_chars(line: str) -> tuple[str, int]:
    """Remove tree drawing characters and calculate depth."""
    original = line
    
    # Remove common tree characters
    cleaned = re.sub(r'^[│├└─\s]+', '', line)
    
    # Calculate depth by counting indentation groups
    depth = 0
    for char in original:
        if char in '│├└':
            depth += 1
        elif char == ' ':
            continue
        else:
            break
    
    # Alternative: count by position if tree chars not present
    if depth == 0:
        leading_spaces = len(line) - len(line.lstrip())
        depth = leading_spaces // 4
    
    return cleaned.strip(), depth


def parse_structure(lines: Iterator[str]) -> list[tuple[int, str, bool]]:
    """Parse text (plain or tree format) into (depth, name, is_file) tuples."""
    items = []
    
    for line in lines:
        if not line.strip() or line.strip().startswith('#'):
            continue
        
        # Handle both formats
        if any(c in line for c in '│├└─'):
            name, depth = strip_tree_chars(line)
        else:
            depth = len(line) - len(line.lstrip())
            name = line.strip()
        
        if not name:
            continue
            
        # Directories end with / or are inferred by context
        is_file = not name.endswith('/')
        name = name.rstrip('/')
        
        # Skip if it's just a tree connector line
        if name:
            items.append((depth, name, is_file))
    
    return items


def create_structure(base: Path, items: list[tuple[int, str, bool]]) -> None:
    """Create directories and files from parsed structure."""
    if not items:
        return
    
    # Normalize depths to start from 0
    min_depth = min(d for d, _, _ in items)
    items = [(d - min_depth, n, f) for d, n, f in items]
    
    path_stack = [base]
    
    for depth, name, is_file in items:
        # Adjust stack to current depth
        path_stack = path_stack[:depth + 1]
        
        current_path = path_stack[-1] / name
        
        if is_file:
            current_path.parent.mkdir(parents=True, exist_ok=True)
            current_path.touch()
        else:
            current_path.mkdir(parents=True, exist_ok=True)
            path_stack.append(current_path)


@click.command()
@click.argument('input_file', type=click.Path(exists=True, path_type=Path))
@click.option('-o', '--output', type=click.Path(path_type=Path), 
              help='Output directory (default: current directory)')
@click.option('-d', '--dry-run', is_flag=True, 
              help='Show what would be created without creating it')
def main(input_file: Path, output: Path | None, dry_run: bool) -> None:
    """Generate directory structure from text file.
    
    Supports both plain indented format and tree format with │├└─ characters.
    
    Format:
      - Directories end with /
      - Files don't end with /
      - Indentation or tree chars define nesting
      - Lines starting with # are ignored
    """
    output = output or Path.cwd()
    
    with input_file.open() as f:
        items = parse_structure(f)
    
    if not items:
        click.echo("No valid structure found in file")
        return
    
    if dry_run:
        click.echo(f"Would create in {output}:")
        prev_depth = -1
        for depth, name, is_file in items:
            indent = "  " * depth
            icon = "📄" if is_file else "📁"
            click.echo(f"{indent}{icon} {name}")
    else:
        create_structure(output, items)
        click.echo(f"✓ Created structure in {output}")


if __name__ == '__main__':
    main()