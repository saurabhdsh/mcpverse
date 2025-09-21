# MCPify Architecture Diagram

## Complete System Architecture

```mermaid
graph TB
    %% External Input Sources
    subgraph "Source Agent Frameworks"
        LG[LangGraph Projects]
        CA[CrewAI Projects]
        AG[AutoGen Projects]
        OA[OpenAI Assistants]
        SK[Semantic Kernel]
        CF[Custom Frameworks]
    end

    %% User Interface Layer
    subgraph "User Interface Layer"
        CLI[CLI Interface]
        SIMPLE[Simple CLI<br/>argparse fallback]
        INTERACTIVE[Interactive Mode]
        WEB[Web Interface<br/>Future]
    end

    %% Core MCPify Engine
    subgraph "MCPify Core Engine"
        CONVERTER[MCPConverter<br/>Main Orchestrator]
        
        subgraph "Discovery Layer"
            DISCOVERY[ToolDiscovery]
            PARSER[AST Parser]
            DECORATORS[Decorator Scanner]
            TYPES[Type Inference]
        end
        
        subgraph "Generation Layer"
            GENERATOR[MCPGenerator]
            TEMPLATES[Jinja2 Templates]
            SCHEMAS[JSON Schema Generator]
            WRAPPER[Tool Wrapper Generator]
        end
        
        subgraph "Validation Layer"
            VALIDATOR[Tool Validator]
            GOVERNANCE[Governance Engine]
            POLICY[Policy Engine]
        end
    end

    %% Output Generation
    subgraph "Generated MCP Servers"
        MCP_SERVER[MCP Server<br/>server.py]
        MCP_CONFIG[MCP Config<br/>mcp_config.json]
        TOOL_SCHEMAS[Tool Schemas<br/>JSON files]
        WRAPPERS[Tool Wrappers<br/>Python files]
        DOCKER[Docker Files<br/>Dockerfile + compose]
        README[Documentation<br/>README.md]
    end

    %% Registry Service
    subgraph "Registry Service"
        REGISTRY[FastAPI Registry]
        DATABASE[Database Layer]
        AUTH[Authentication]
        ANALYTICS[Analytics Service]
        API[REST API Endpoints]
    end

    %% Observability & Monitoring
    subgraph "Observability Layer"
        LOGGING[Structured Logging<br/>structlog]
        TELEMETRY[OpenTelemetry<br/>Spans & Metrics]
        MONITORING[Health Checks]
        AUDIT[Audit Trail]
    end

    %% Data Storage
    subgraph "Data Layer"
        JSON_FILES[JSON Files<br/>tools.json, analytics.json]
        LOGS[Log Files]
        CACHE[Cache Layer]
    end

    %% Container & Deployment
    subgraph "Container & Deployment"
        DOCKER_COMPOSE[Docker Compose]
        REGISTRY_CONTAINER[Registry Container]
        CLI_CONTAINER[CLI Container]
        NETWORK[Docker Network]
    end

    %% External Integrations
    subgraph "External Integrations"
        MCP_PROTOCOL[MCP Protocol<br/>HTTP/stdio]
        AI_CLIENTS[AI Clients<br/>Claude, ChatGPT, etc.]
        TOOL_REGISTRIES[External Tool Registries]
    end

    %% Flow Connections
    LG --> CLI
    CA --> CLI
    AG --> CLI
    OA --> CLI
    SK --> CLI
    CF --> CLI

    CLI --> CONVERTER
    SIMPLE --> CONVERTER
    INTERACTIVE --> CONVERTER

    CONVERTER --> DISCOVERY
    CONVERTER --> GENERATOR
    CONVERTER --> VALIDATOR

    DISCOVERY --> PARSER
    DISCOVERY --> DECORATORS
    DISCOVERY --> TYPES

    GENERATOR --> TEMPLATES
    GENERATOR --> SCHEMAS
    GENERATOR --> WRAPPER

    VALIDATOR --> GOVERNANCE
    GOVERNANCE --> POLICY

    GENERATOR --> MCP_SERVER
    GENERATOR --> MCP_CONFIG
    GENERATOR --> TOOL_SCHEMAS
    GENERATOR --> WRAPPERS
    GENERATOR --> DOCKER
    GENERATOR --> README

    MCP_SERVER --> MCP_PROTOCOL
    MCP_PROTOCOL --> AI_CLIENTS

    CONVERTER --> REGISTRY
    REGISTRY --> DATABASE
    REGISTRY --> AUTH
    REGISTRY --> ANALYTICS
    REGISTRY --> API

    API --> TOOL_REGISTRIES

    CONVERTER --> LOGGING
    REGISTRY --> LOGGING
    LOGGING --> TELEMETRY
    TELEMETRY --> MONITORING

    DATABASE --> JSON_FILES
    LOGGING --> LOGS
    ANALYTICS --> CACHE

    DOCKER_COMPOSE --> REGISTRY_CONTAINER
    DOCKER_COMPOSE --> CLI_CONTAINER
    DOCKER_CONTAINER --> NETWORK

    %% Styling
    classDef sourceFrameworks fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef uiLayer fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef coreEngine fill:#e8f5e8,stroke:#1b5e20,stroke-width:2px
    classDef output fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef registry fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef observability fill:#f1f8e9,stroke:#33691e,stroke-width:2px
    classDef data fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    classDef container fill:#e3f2fd,stroke:#0d47a1,stroke-width:2px
    classDef external fill:#fff8e1,stroke:#f57f17,stroke-width:2px

    class LG,CA,AG,OA,SK,CF sourceFrameworks
    class CLI,SIMPLE,INTERACTIVE,WEB uiLayer
    class CONVERTER,DISCOVERY,GENERATOR,VALIDATOR,PARSER,DECORATORS,TYPES,TEMPLATES,SCHEMAS,WRAPPER,GOVERNANCE,POLICY coreEngine
    class MCP_SERVER,MCP_CONFIG,TOOL_SCHEMAS,WRAPPERS,DOCKER,README output
    class REGISTRY,DATABASE,AUTH,ANALYTICS,API registry
    class LOGGING,TELEMETRY,MONITORING,AUDIT observability
    class JSON_FILES,LOGS,CACHE data
    class DOCKER_COMPOSE,REGISTRY_CONTAINER,CLI_CONTAINER,NETWORK container
    class MCP_PROTOCOL,AI_CLIENTS,TOOL_REGISTRIES external
```

## Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Converter
    participant Discovery
    participant Generator
    participant Registry
    participant MCP_Server

    User->>CLI: mcpify convert ./project
    CLI->>Converter: convert_project()
    Converter->>Discovery: discover_tools()
    Discovery->>Discovery: Parse AST, scan decorators
    Discovery-->>Converter: List of discovered tools
    Converter->>Generator: generate_mcp_server()
    Generator->>Generator: Create templates, schemas
    Generator-->>Converter: Generated MCP server files
    Converter->>Registry: publish_tool_metadata()
    Registry-->>Converter: Tool published successfully
    Converter-->>CLI: Conversion complete
    CLI-->>User: MCP server generated

    User->>MCP_Server: python server.py
    MCP_Server->>MCP_Server: Start MCP protocol server
    MCP_Server-->>User: Server running on stdio/HTTP
```

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph "Input Processing"
        A[Source Code] --> B[AST Parser]
        B --> C[Decorator Scanner]
        C --> D[Type Inference]
        D --> E[Tool Discovery]
    end

    subgraph "Conversion Pipeline"
        E --> F[Schema Generation]
        F --> G[Template Processing]
        G --> H[Code Generation]
        H --> I[Validation]
    end

    subgraph "Output Generation"
        I --> J[MCP Server]
        I --> K[JSON Schemas]
        I --> L[Docker Files]
        I --> M[Documentation]
    end

    subgraph "Registry & Storage"
        J --> N[Tool Registry]
        K --> N
        N --> O[Database]
        N --> P[Analytics]
    end

    subgraph "Runtime"
        J --> Q[MCP Protocol]
        Q --> R[AI Clients]
    end
```

## Technology Stack

```mermaid
graph TB
    subgraph "Frontend/CLI"
        TYPER[Typer CLI Framework]
        RICH[Rich TUI Library]
        ARGPARSE[argparse Fallback]
    end

    subgraph "Backend Core"
        PYTHON[Python 3.11+]
        PYDANTIC[Pydantic v2]
        STRUCTLOG[structlog]
        JINJA2[Jinja2 Templates]
    end

    subgraph "Web Services"
        FASTAPI[FastAPI]
        UVICORN[Uvicorn ASGI]
        CORS[CORS Middleware]
    end

    subgraph "Data & Storage"
        JSON[JSON Files]
        SQLITE[SQLite Database]
        CACHE[In-memory Cache]
    end

    subgraph "Container & DevOps"
        DOCKER[Docker]
        COMPOSE[Docker Compose]
        MAKEFILE[Makefile]
    end

    subgraph "Testing & Quality"
        PYTEST[pytest]
        COVERAGE[Coverage.py]
        RUFF[Ruff Linter]
        BLACK[Black Formatter]
        MYPY[mypy Type Checker]
    end

    subgraph "Observability"
        OTEL[OpenTelemetry]
        HEALTH[Health Checks]
        AUDIT[Audit Logging]
    end
```

## Deployment Architecture

```mermaid
graph TB
    subgraph "Development Environment"
        DEV_CLI[CLI Tool]
        DEV_REGISTRY[Registry Service]
        DEV_DATA[Local Data Files]
    end

    subgraph "Production Environment"
        PROD_REGISTRY[Registry Service<br/>Docker Container]
        PROD_DB[Database<br/>PostgreSQL/MySQL]
        PROD_CACHE[Redis Cache]
        PROD_LOGS[Log Aggregation]
    end

    subgraph "Generated MCP Servers"
        MCP1[MCP Server 1]
        MCP2[MCP Server 2]
        MCP3[MCP Server N]
    end

    subgraph "External Systems"
        AI_CLIENTS[AI Clients]
        TOOL_REGISTRIES[External Registries]
        MONITORING[Monitoring Systems]
    end

    DEV_CLI --> DEV_REGISTRY
    DEV_REGISTRY --> DEV_DATA

    PROD_REGISTRY --> PROD_DB
    PROD_REGISTRY --> PROD_CACHE
    PROD_REGISTRY --> PROD_LOGS

    MCP1 --> AI_CLIENTS
    MCP2 --> AI_CLIENTS
    MCP3 --> AI_CLIENTS

    PROD_REGISTRY --> TOOL_REGISTRIES
    PROD_REGISTRY --> MONITORING
```

This comprehensive architecture diagram shows:

1. **Source Frameworks**: All supported agentic frameworks (LangGraph, CrewAI, etc.)
2. **User Interface**: Multiple CLI interfaces and future web interface
3. **Core Engine**: The main conversion pipeline with discovery, generation, and validation
4. **Output Generation**: Generated MCP servers with all necessary files
5. **Registry Service**: FastAPI-based tool registry with database and analytics
6. **Observability**: Comprehensive logging, telemetry, and monitoring
7. **Data Layer**: File-based and database storage
8. **Container & Deployment**: Docker-based deployment architecture
9. **External Integrations**: MCP protocol and AI client connections

The architecture is designed to be modular, scalable, and production-ready with comprehensive observability and governance features.
