"""CLI utility functions for display and file operations."""

import json
from pathlib import Path
from typing import List, Optional

import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from mcpify.core.schemas import MCPTool, MCPToolMetadata, GovernancePolicy

console = Console()


def display_tools_table(tools: List[MCPTool]) -> None:
    """Display a table of discovered tools."""
    if not tools:
        return
    
    table = Table(title="🔧 Discovered Tools", show_header=True, header_style="bold blue")
    table.add_column("Name", style="cyan", no_wrap=True)
    table.add_column("Framework", style="magenta")
    table.add_column("Description", style="white")
    table.add_column("Input Params", justify="center", style="green")
    table.add_column("Tags", style="yellow")
    
    for tool in tools:
        input_params = len(tool.input_schema.get("properties", {}))
        tags = ", ".join(tool.tags) if tool.tags else "-"
        
        table.add_row(
            tool.name,
            tool.framework or "unknown",
            tool.description[:50] + "..." if len(tool.description) > 50 else tool.description,
            str(input_params),
            tags
        )
    
    console.print(table)


def display_metadata_panel(metadata: MCPToolMetadata) -> None:
    """Display project metadata in a panel."""
    panel_content = f"""[bold]Project:[/bold] {metadata.project_name}
[bold]Framework:[/bold] {metadata.framework}
[bold]Tools:[/bold] {metadata.total_tools}
[bold]Generated:[/bold] {metadata.generated_at}
[bold]MCPify Version:[/bold] {metadata.mcpify_version}"""
    
    console.print(Panel(
        panel_content,
        title="📊 Project Metadata",
        border_style="blue"
    ))


def display_error_panel(message: str) -> None:
    """Display an error message in a panel."""
    console.print(Panel(
        f"[red]{message}[/red]",
        title="❌ Error",
        border_style="red"
    ))


def display_success_panel(message: str) -> None:
    """Display a success message in a panel."""
    console.print(Panel(
        f"[green]{message}[/green]",
        title="✅ Success",
        border_style="green"
    ))


def load_governance_policy(policy_path: Path) -> Optional[GovernancePolicy]:
    """Load governance policy from YAML or JSON file."""
    try:
        with open(policy_path, 'r') as f:
            if policy_path.suffix.lower() in ['.yaml', '.yml']:
                data = yaml.safe_load(f)
            else:
                data = json.load(f)
        
        return GovernancePolicy(**data)
    except Exception as e:
        console.print(f"[yellow]Warning: Failed to load governance policy: {e}[/yellow]")
        return None


def save_governance_policy(policy_path: Path, policy: GovernancePolicy) -> None:
    """Save governance policy to YAML file."""
    try:
        with open(policy_path, 'w') as f:
            yaml.dump(policy.dict(), f, default_flow_style=False, indent=2)
    except Exception as e:
        console.print(f"[yellow]Warning: Failed to save governance policy: {e}[/yellow]")


def display_conversion_summary(
    source_path: Path,
    output_path: Path,
    tools_count: int,
    framework: str
) -> None:
    """Display a summary of the conversion process."""
    console.print(Panel(
        f"[bold green]Conversion Complete![/bold green]\n\n"
        f"[dim]Source:[/dim] {source_path}\n"
        f"[dim]Output:[/dim] {output_path}\n"
        f"[dim]Framework:[/dim] {framework}\n"
        f"[dim]Tools:[/dim] {tools_count}",
        title="🎉 Summary",
        border_style="green"
    ))


def display_server_info(server_dir: Path, protocol: str, host: str, port: int) -> None:
    """Display MCP server information."""
    console.print(Panel(
        f"[bold blue]MCP Server Information[/bold blue]\n\n"
        f"[dim]Directory:[/dim] {server_dir}\n"
        f"[dim]Protocol:[/dim] {protocol}\n"
        f"[dim]Host:[/dim] {host}\n"
        f"[dim]Port:[/dim] {port}",
        title="🚀 Server Info",
        border_style="blue"
    ))


def display_help_text() -> None:
    """Display help text for the CLI."""
    help_text = """
[bold blue]MCPify - Universal MCP Converter[/bold blue]

[bold]Commands:[/bold]
  convert     Convert a project to MCP server
  discover    Discover tools in a project
  serve       Start an MCP server
  validate    Validate tools or MCP server
  interactive Launch interactive mode
  init        Initialize a new project

[bold]Examples:[/bold]
  mcpify convert ./my-project
  mcpify discover ./my-project --framework langgraph
  mcpify serve ./mcp-server --protocol http
  mcpify validate ./my-project
  mcpify init ./new-project --framework crewai

[bold]For more help:[/bold]
  mcpify <command> --help
"""
    
    console.print(Panel(
        help_text,
        title="📖 Help",
        border_style="blue"
    ))
