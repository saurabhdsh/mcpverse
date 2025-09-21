#!/usr/bin/env python3
"""Simple CLI for MCPify that bypasses typer compatibility issues."""

import sys
import argparse
from pathlib import Path
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from mcpify.core.converter import MCPConverter
from mcpify.cli.utils import display_tools_table, display_metadata_panel, display_error_panel

console = Console()


def discover_tools(source: Path, framework: Optional[str] = None):
    """Discover tools in a project."""
    try:
        converter = MCPConverter()
        
        console.print(Panel(
            f"[bold blue]Discovering[/bold blue] tools in {source}\n"
            f"[dim]Framework:[/dim] {framework or 'auto-detect'}",
            title="🔍 Tool Discovery",
            border_style="blue"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Scanning project...", total=None)
            
            tools = converter.discovery.discover_tools(source, framework)
            
            progress.update(task, description="✅ Discovery complete!")
        
        if tools:
            display_tools_table(tools)
        else:
            console.print(Panel(
                "[yellow]No tools discovered[/yellow]\n\n"
                "Make sure your project contains functions with tool decorators.",
                title="⚠️ No Tools Found",
                border_style="yellow"
            ))
            
    except Exception as e:
        display_error_panel(f"Discovery failed: {str(e)}")
        sys.exit(1)


def convert_project(
    source: Path, 
    output: Path, 
    server_name: Optional[str] = None,
    description: Optional[str] = None,
    framework: Optional[str] = None,
    protocol: str = "stdio",
    host: str = "localhost",
    port: int = 8000,
    author: Optional[str] = None
):
    """Convert a project to MCP server."""
    try:
        converter = MCPConverter()
        
        console.print(Panel(
            f"[bold blue]Converting[/bold blue] {source} → {output}\n"
            f"[dim]Framework:[/dim] {framework or 'auto-detect'}\n"
            f"[dim]Protocol:[/dim] {protocol}\n"
            f"[dim]Observability:[/dim] enabled",
            title="🔄 MCP Conversion",
            border_style="blue"
        ))
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Converting project...", total=None)
            
            metadata = converter.convert_project(
                source_path=source,
                output_dir=output,
                server_name=server_name,
                server_description=description,
                framework=framework,
                protocol=protocol,
                host=host,
                port=port,
                author=author,
                observability=True,
                logging_level="INFO"
            )
            
            progress.update(task, description="✅ Conversion complete!")
        
        display_metadata_panel(metadata)
        display_tools_table(metadata.tools)
        
        console.print(Panel(
            f"[bold green]Success![/bold green] MCP server generated in [bold]{output}[/bold]\n\n"
            f"[dim]To start the server:[/dim]\n"
            f"[bold]cd {output} && python server.py[/bold]\n\n"
            f"[dim]To test with Docker:[/dim]\n"
            f"[bold]cd {output} && docker-compose up[/bold]",
            title="🎉 Next Steps",
            border_style="green"
        ))
        
    except Exception as e:
        display_error_panel(f"Conversion failed: {str(e)}")
        sys.exit(1)


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="🚀 Universal MCP Converter with Interactive CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mcpify discover examples/langgraph_example.py --framework langgraph
  mcpify convert examples/langgraph_example.py --output ./my-server --name "my-server" --framework langgraph
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Discover command
    discover_parser = subparsers.add_parser('discover', help='Discover tools in a project')
    discover_parser.add_argument('source', type=Path, help='Source project path to scan')
    discover_parser.add_argument('--framework', '-f', help='Source framework')
    
    # Convert command
    convert_parser = subparsers.add_parser('convert', help='Convert a project to MCP server')
    convert_parser.add_argument('source', type=Path, help='Source project path to convert')
    convert_parser.add_argument('--output', '-o', type=Path, default=Path('./mcp-server'), help='Output directory for MCP server')
    convert_parser.add_argument('--name', '-n', help='Name for the MCP server')
    convert_parser.add_argument('--description', '-d', help='Description for the MCP server')
    convert_parser.add_argument('--framework', '-f', help='Source framework')
    convert_parser.add_argument('--protocol', '-p', default='stdio', choices=['stdio', 'http'], help='MCP protocol')
    convert_parser.add_argument('--host', default='localhost', help='Host for HTTP protocol')
    convert_parser.add_argument('--port', type=int, default=8000, help='Port for HTTP protocol')
    convert_parser.add_argument('--author', '-a', help='Author of the MCP server')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    if args.command == 'discover':
        discover_tools(args.source, args.framework)
    elif args.command == 'convert':
        convert_project(
            source=args.source,
            output=args.output,
            server_name=args.name,
            description=args.description,
            framework=args.framework,
            protocol=args.protocol,
            host=args.host,
            port=args.port,
            author=args.author
        )


if __name__ == "__main__":
    main()

