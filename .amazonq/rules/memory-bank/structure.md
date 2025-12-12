# Project Structure

## Directory Organization

### Root Level
```
nexus_full_package/
├── .amazonq/rules/memory-bank/    # Amazon Q documentation and rules
├── bench/                          # Benchmarking tools and scripts
├── bin/                            # TortoiseGit binaries and documentation
├── chart/                          # Helm chart templates for Kubernetes
├── Git/                            # Git for Windows installation
├── hyve_vm_full_runnable/         # Core Hyve VM and UCK kernel
├── k8s/                            # Kubernetes manifests
├── Languages/                      # Spell check dictionaries
├── Notepad++/                      # Notepad++ editor installation
├── *.py                            # Core Python modules
├── *.md                            # Documentation files
└── docker-compose*.yml             # Docker orchestration configs
```

### Core Components

#### hyve_vm_full_runnable/
Primary application directory containing the UCK kernel and agent system:
- `main.py` - Original kernel bootstrap
- `vscode_uck_starter.py` - Flask API with file-watcher and Git auto-commit
- `uck_kernel.py` - Unified Context Kernel implementation
- `subagent.py` - Base agent architecture
- `scripts/` - Utility scripts for Git, secrets, and deployment
  - `scan_secrets.py` - Secret detection and prevention
  - `scrub_history.sh` - Git history cleaning
  - `github_api_push.py` - GitHub API integration
  - `fetch_repo_data.py` - Repository metadata fetching
  - `install_precommit_hook.sh` - Pre-commit hook installer

#### Root Python Modules
- `yberion_os_main.py` - Main OS entry point
- `yberion_os_gui.py` - PyQt5 GUI implementation
- `uck_kernel.py` - Kernel duplicate/reference
- `test_phase0.py` - Phase 0 validation tests
- `auto_python_bootstrap.py` - Automated environment setup

#### Infrastructure as Code

**Kubernetes (k8s/)**
- `deployment.yaml` - Pod deployment configuration
- `service.yaml` - Service exposure
- `hpa.yaml` - Horizontal Pod Autoscaler
- `model-pvc.yaml` - Persistent Volume Claims

**Helm (chart/)**
- `Chart.yaml` - Chart metadata
- `values.yaml` - Configuration values
- `templates/` - Kubernetes resource templates

**Docker**
- `docker-compose.yml` - Base composition
- `docker-compose.ollama.yml` - Ollama integration
- `entrypoint.sh` - Container entry point

#### Deployment Scripts
- `launch_yberion.ps1` - PowerShell launcher
- `launch_yberion.sh` - Bash launcher
- `setup_dev_env.ps1` - Development environment setup
- `deploy_nodes.sh` - Multi-node deployment

## Architectural Patterns

### Layered Architecture
```
┌─────────────────────────────────────┐
│   Yberion OS GUI (PyQt5)            │  Presentation Layer
├─────────────────────────────────────┤
│   FastAPI REST Endpoints            │  API Layer
├─────────────────────────────────────┤
│   UCK Kernel (Context Management)   │  Orchestration Layer
├─────────────────────────────────────┤
│   BaseSubagent (Agent Framework)    │  Agent Layer
├─────────────────────────────────────┤
│   Git/File System Integration       │  Persistence Layer
└─────────────────────────────────────┘
```

### Component Relationships

**UCK Kernel** (Central Orchestrator)
- Manages agent lifecycle and context synchronization
- Enforces resonance cycles and cross-pollination rules
- Aggregates metrics across agent archetypes

**Yberion OS** (User Interface)
- Provides GUI for kernel interaction
- Displays agent status and metrics
- Supports headless mode for server deployments

**BaseSubagent** (Agent Framework)
- Implements archetype-specific behaviors
- Respects UCK constraints (token budgets, resonance cycles)
- Participates in cross-pollination and swarm intelligence

**Flask/FastAPI Services** (API Layer)
- Exposes REST endpoints for external integration
- Handles file operations and Git automation
- Provides metrics and trend visualization endpoints

### Data Flow
```
User Input → Yberion OS GUI → UCK Kernel → BaseSubagent(s)
                                    ↓
                            Context Synchronization
                                    ↓
                        Cross-Pollination & Mutation
                                    ↓
                            Metrics Aggregation
                                    ↓
                    REST API (FastAPI) → External Systems
```

## Configuration Management

### Environment Setup
- `.venv/` - Python virtual environment (auto-generated)
- `.vscode/settings.json` - VS Code Python interpreter config
- `requirements_phase0.txt` - Python dependencies

### Git Integration
- `.gitignore` - Excludes secrets, keys, and build artifacts
- `.git/hooks/pre-commit` - Secret scanning hook
- Auto-commit watcher monitors `visual_code_export.txt`

### Deployment Configs
- `chart/values.yaml` - Helm chart customization
- `docker-compose.yml` - Container orchestration
- `k8s/*.yaml` - Kubernetes resource definitions

## Key Design Principles

1. **Constraints as Catalysts**: Token budgets and resonance cycles enforce clarity
2. **Cross-Pollination**: Agents mutate and remix each other's outputs
3. **Swarm Intelligence**: Emergent behavior from simple local rules
4. **Separation of Concerns**: Clear boundaries between layers
5. **Infrastructure as Code**: Declarative deployment configurations
6. **Security First**: Secret scanning and pre-commit hooks prevent leaks
