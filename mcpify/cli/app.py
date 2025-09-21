"""Main CLI application for MCPify."""

import json
from pathlib import Path
from typing import List, Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text

from mcpify.core.converter import MCPConverter
from mcpify.core.schemas import GovernancePolicy
from mcpify.cli.utils import (
    display_tools_table,
    display_metadata_panel,
    display_error_panel,
    display_success_panel,
    load_governance_policy,
    save_governance_policy,
)

app = typer.Typer(
    name="mcpify",
    help="🚀 Universal MCP Converter with Interactive CLI",
    no_args_is_help=True,
    add_completion=False,
)

console = Console()


@app.command()
def convert(
    source: Path = typer.Argument(..., help="Source project path to convert"),
    output: Path = typer.Option(Path("./mcp-server"), "--output", "-o", help="Output directory for MCP server"),
    server_name: Optional[str] = typer.Option(None, "--name", "-n", help="Name for the MCP server"),
    description: Optional[str] = typer.Option(None, "--description", "-d", help="Description for the MCP server"),
    framework: Optional[str] = typer.Option(None, "--framework", "-f", help="Source framework (langgraph, crewai, autogen, etc.)"),
    protocol: str = typer.Option("stdio", "--protocol", "-p", help="MCP protocol (stdio, http)"),
    host: str = typer.Option("localhost", "--host", help="Host for HTTP protocol"),
    port: int = typer.Option(8000, "--port", help="Port for HTTP protocol"),
    author: Optional[str] = typer.Option(None, "--author", "-a", help="Author of the MCP server"),
    governance: Optional[Path] = typer.Option(None, "--governance", "-g", help="Path to governance policy file"),
    no_observability: bool = typer.Option(False, "--no-observability", help="Disable observability features"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging"),
):
    """Convert a project to MCP server."""
    try:
        # Load governance policy if provided
        governance_policy = None
        if governance and governance.exists():
            governance_policy = load_governance_policy(governance)
        
        # Initialize converter
        converter = MCPConverter(governance_policy)
        
        # Display conversion info
        console.print(Panel(
            f"[bold blue]Converting[/bold blue] {source} → {output}\n"
            f"[dim]Framework:[/dim] {framework or 'auto-detect'}\n"
            f"[dim]Protocol:[/dim] {protocol}\n"
            f"[dim]Observability:[/dim] {'disabled' if no_observability else 'enabled'}",
            title="🔄 MCP Conversion",
            border_style="blue"
        ))
        
        # Convert project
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
                observability=not no_observability,
                logging_level="DEBUG" if verbose else "INFO"
            )
            
            progress.update(task, description="✅ Conversion complete!")
        
        # Display results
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
        raise typer.Exit(1)


@app.command()
def discover(
    source: Path = typer.Argument(..., help="Source project path to scan"),
    framework: Optional[str] = typer.Option(None, "--framework", "-f", help="Source framework"),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Output file for discovered tools"),
    governance: Optional[Path] = typer.Option(None, "--governance", "-g", help="Path to governance policy file"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging"),
):
    """Discover tools in a project without generating MCP server."""
    try:
        # Load governance policy if provided
        governance_policy = None
        if governance and governance.exists():
            governance_policy = load_governance_policy(governance)
        
        # Initialize discovery
        converter = MCPConverter(governance_policy)
        
        console.print(Panel(
            f"[bold blue]Discovering[/bold blue] tools in {source}\n"
            f"[dim]Framework:[/dim] {framework or 'auto-detect'}",
            title="🔍 Tool Discovery",
            border_style="blue"
        ))
        
        # Discover tools
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Scanning project...", total=None)
            
            tools = converter.discovery.discover_tools(source, framework)
            
            progress.update(task, description="✅ Discovery complete!")
        
        # Display results
        if tools:
            display_tools_table(tools)
            
            # Save to file if requested
            if output:
                converter.export_tool_registry(tools, output)
                console.print(f"[green]Tools exported to {output}[/green]")
        else:
            console.print(Panel(
                "[yellow]No tools discovered[/yellow]\n\n"
                "Make sure your project contains functions with tool decorators:\n"
                "• @tool (LangGraph, custom)\n"
                "• @agent (CrewAI, AutoGen)\n"
                "• @task (CrewAI)\n"
                "• @kernel_function (Semantic Kernel)\n"
                "• @assistant_tool (OpenAI Assistants)",
                title="⚠️ No Tools Found",
                border_style="yellow"
            ))
        
    except Exception as e:
        display_error_panel(f"Discovery failed: {str(e)}")
        raise typer.Exit(1)


@app.command()
def serve(
    server_dir: Path = typer.Argument(..., help="Directory containing MCP server"),
    host: str = typer.Option("localhost", "--host", help="Host to bind to"),
    port: int = typer.Option(8000, "--port", help="Port to bind to"),
    protocol: str = typer.Option("stdio", "--protocol", "-p", help="Protocol to use"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging"),
):
    """Start an MCP server."""
    try:
        server_file = server_dir / "server.py"
        
        if not server_file.exists():
            console.print(Panel(
                f"[red]Server file not found:[/red] {server_file}\n\n"
                "Make sure you're pointing to a directory containing an MCP server.",
                title="❌ Server Not Found",
                border_style="red"
            ))
            raise typer.Exit(1)
        
        console.print(Panel(
            f"[bold green]Starting[/bold green] MCP server\n"
            f"[dim]Directory:[/dim] {server_dir}\n"
            f"[dim]Protocol:[/dim] {protocol}\n"
            f"[dim]Host:[/dim] {host}\n"
            f"[dim]Port:[/dim] {port}",
            title="🚀 MCP Server",
            border_style="green"
        ))
        
        # Start server
        import subprocess
        import sys
        
        cmd = [sys.executable, str(server_file)]
        if protocol == "http":
            cmd.extend(["--host", host, "--port", str(port)])
        
        subprocess.run(cmd, cwd=server_dir)
        
    except Exception as e:
        display_error_panel(f"Failed to start server: {str(e)}")
        raise typer.Exit(1)


@app.command()
def validate(
    source: Path = typer.Argument(..., help="Source project path or MCP server directory"),
    governance: Optional[Path] = typer.Option(None, "--governance", "-g", help="Path to governance policy file"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Enable verbose logging"),
):
    """Validate discovered tools or existing MCP server."""
    try:
        # Load governance policy if provided
        governance_policy = None
        if governance and governance.exists():
            governance_policy = load_governance_policy(governance)
        
        converter = MCPConverter(governance_policy)
        
        console.print(Panel(
            f"[bold blue]Validating[/bold blue] {source}",
            title="🔍 Validation",
            border_style="blue"
        ))
        
        # Check if it's an MCP server directory
        if (source / "server.py").exists():
            # Validate existing MCP server
            console.print("[dim]Validating MCP server...[/dim]")
            # TODO: Implement MCP server validation
            console.print("[green]✅ MCP server validation not yet implemented[/green]")
        else:
            # Discover and validate tools
            tools = converter.discovery.discover_tools(source)
            errors = converter.validate_tools(tools)
            
            if errors:
                console.print(Panel(
                    f"[red]Validation failed with {len(errors)} errors:[/red]\n\n" +
                    "\n".join(f"• {error}" for error in errors),
                    title="❌ Validation Errors",
                    border_style="red"
                ))
                raise typer.Exit(1)
            else:
                console.print(Panel(
                    f"[green]✅ All {len(tools)} tools are valid![/green]",
                    title="✅ Validation Success",
                    border_style="green"
                ))
        
    except Exception as e:
        display_error_panel(f"Validation failed: {str(e)}")
        raise typer.Exit(1)


@app.command()
def interactive():
    """Launch interactive mode."""
    console.print(Panel(
        "[bold blue]Welcome to MCPify Interactive Mode![/bold blue]\n\n"
        "This interactive mode will guide you through:\n"
        "• Discovering tools in your project\n"
        "• Configuring MCP server settings\n"
        "• Generating and testing your MCP server\n\n"
        "Let's get started! 🚀",
        title="🎯 Interactive Mode",
        border_style="blue"
    ))
    
    # TODO: Implement interactive mode
    console.print("[yellow]Interactive mode coming soon![/yellow]")


@app.command()
def init(
    project_dir: Path = typer.Argument(..., help="Project directory to initialize"),
    framework: str = typer.Option("custom", "--framework", "-f", help="Framework to initialize for"),
    governance: bool = typer.Option(False, "--governance", help="Initialize with governance policy"),
):
    """Initialize a new project with MCPify configuration."""
    try:
        project_dir = Path(project_dir)
        project_dir.mkdir(parents=True, exist_ok=True)
        
        console.print(Panel(
            f"[bold blue]Initializing[/bold blue] MCPify project in {project_dir}\n"
            f"[dim]Framework:[/dim] {framework}",
            title="🏗️ Project Initialization",
            border_style="blue"
        ))
        
        # Create basic project structure
        (project_dir / "src").mkdir(exist_ok=True)
        (project_dir / "tests").mkdir(exist_ok=True)
        
        # Create example tool file
        example_tool = project_dir / "src" / "example_tool.py"
        example_tool.write_text(f'''"""
Example tool for {framework} framework.
"""

from typing import Dict, Any


def example_tool(input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Example tool that processes input data.
    
    Args:
        input_data: Dictionary containing input parameters
        
    Returns:
        Dictionary containing processed results
    """
    return {{"result": f"Processed: {{input_data}}", "status": "success"}}
''')
        
        # Create governance policy if requested
        if governance:
            policy = GovernancePolicy(
                allow_frameworks=[framework],
                require_pii_tags=True,
                max_tools_per_project=10,
            )
            save_governance_policy(project_dir / "governance.yaml", policy)
        
        # Create .mcpify config
        config = {
            "framework": framework,
            "governance": "governance.yaml" if governance else None,
            "output_dir": "mcp-server",
            "observability": True,
        }
        
        config_file = project_dir / ".mcpify.json"
        config_file.write_text(json.dumps(config, indent=2))
        
        console.print(Panel(
            f"[green]✅ Project initialized successfully![/green]\n\n"
            f"[dim]Created:[/dim]\n"
            f"• {project_dir / 'src' / 'example_tool.py'}\n"
            f"• {project_dir / '.mcpify.json'}\n"
            f"{f'• {project_dir / 'governance.yaml'}' if governance else ''}\n\n"
            f"[dim]Next steps:[/dim]\n"
            f"1. Add your tools to the src/ directory\n"
            f"2. Run [bold]mcpify convert {project_dir}[/bold] to generate MCP server",
            title="🎉 Project Ready",
            border_style="green"
        ))
        
    except Exception as e:
        display_error_panel(f"Initialization failed: {str(e)}")
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
