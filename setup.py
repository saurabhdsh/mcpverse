"""Setup script for MCPify."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

# Read requirements
requirements = [
    "typer[all]>=0.9.0",
    "rich>=13.7.0",
    "fastapi>=0.104.1",
    "uvicorn[standard]>=0.24.0",
    "pydantic>=2.5.0",
    "structlog>=23.2.0",
    "opentelemetry-api>=1.21.0",
    "opentelemetry-sdk>=1.21.0",
    "opentelemetry-instrumentation-fastapi>=0.42b0",
    "opentelemetry-instrumentation-requests>=0.42b0",
    "pyyaml>=6.0.1",
    "httpx>=0.25.2",
    "click>=8.1.7",
    "jinja2>=3.1.2",
    "libcst>=1.1.0",
]

dev_requirements = [
    "pytest>=7.4.3",
    "pytest-cov>=4.1.0",
    "pytest-asyncio>=0.21.1",
    "ruff>=0.1.6",
    "black>=23.11.0",
    "mypy>=1.7.1",
    "pre-commit>=3.6.0",
]

setup(
    name="mcpify",
    version="0.1.0",
    description="Universal MCP Converter with Interactive CLI",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="MCPify Team",
    author_email="team@mcpify.dev",
    url="https://github.com/mcpify/mcpify",
    packages=find_packages(),
    python_requires=">=3.11",
    install_requires=requirements,
    extras_require={
        "dev": dev_requirements,
    },
    entry_points={
        "console_scripts": [
            "mcpify=mcpify.cli.app:app",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Software Development :: Tools",
    ],
    keywords="mcp, model-context-protocol, cli, tools, agents, langgraph, crewai, autogen",
    project_urls={
        "Bug Reports": "https://github.com/mcpify/mcpify/issues",
        "Source": "https://github.com/mcpify/mcpify",
        "Documentation": "https://github.com/mcpify/mcpify#readme",
    },
)
