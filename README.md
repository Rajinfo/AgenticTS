# TIBCO BusinessWorks to Spring Boot Migration Tool

A comprehensive AI-powered tool for migrating TIBCO BusinessWorks applications to Spring Boot + Apache Camel using LangGraph multi-agent architecture.

## Overview

This tool implements a 13-agent workflow that analyzes TIBCO BusinessWorks projects and generates equivalent Spring Boot applications with Apache Camel integration routes. The system uses LangGraph for orchestrating specialized AI agents, each responsible for a specific aspect of the migration process.

## Architecture

### Multi-Agent Workflow

The migration process is divided into 13 specialized agents:

1. **Project Analyzer** - Analyzes TIBCO project structure and creates component inventory
2. **Complexity Assessor** - Evaluates migration complexity and recommends technology stack
3. **BPEL Mapper** - Maps BPEL patterns to Spring Boot + Camel equivalents
4. **Temporal Identifier** - Identifies processes suitable for Temporal Workflow
5. **Architecture Designer** - Designs target Spring Boot architecture
6. **Project Scaffolder** - Generates Spring Boot project structure
7. **Data Model Generator** - Converts XSD schemas to Java Records/DTOs
8. **Controller Generator** - Creates REST controllers from TIBCO service endpoints
9. **Camel Route Generator** - Generates Apache Camel routes from BPEL processes
10. **Service Generator** - Creates service layer bridging controllers and routes
11. **Processor Generator** - Generates Camel processors for data transformation
12. **Configuration Generator** - Creates application configuration files
13. **Validation Agent** - Validates generated code for correctness and best practices

### Technology Stack

- **LangGraph**: Multi-agent workflow orchestration
- **LangChain**: AI agent framework
- **Python 3.8+**: Core implementation language
- **Pydantic**: Data validation and settings management

### Generated Output

The tool generates complete Spring Boot applications with:

- **Spring Boot 3.2.0** framework
- **Apache Camel 4.2.0** for integration patterns
- **Java 17** target platform
- **Maven** build configuration
- **Comprehensive test suites** (unit, integration, contract tests)
- **Docker** deployment configuration
- **Monitoring and observability** setup

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd AgentT_Claude
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

```bash
python main.py
```

This runs the migration tool with sample TIBCO files and generates a Spring Boot application.

### Programmatic Usage

```python
from workflow import run_migration_workflow

# Define your TIBCO files
tibco_files = [
    {
        "name": "CreditAggregation.bwp",
        "type": "process",
        "path": "CreditScoring/CreditAggregation.bwp",
        "content": "<?xml version='1.0'?>..."
    }
    # ... more files
]

# Run migration
result = run_migration_workflow(tibco_files, "my_spring_boot_app")

# Access results
print(f"Migration completed: {result['current_step']}")
print(f"Generated {len(result['controllers'])} controllers")
print(f"Generated {len(result['camel_routes'])} Camel routes")
```

### Migration Output

The tool generates:

1. **Analysis Reports**:
   - Component inventory
   - Complexity assessment
   - BPEL pattern mapping
   - Temporal workflow recommendations

2. **Generated Code**:
   - Spring Boot application structure
   - Java data models (Records/DTOs)
   - REST controllers
   - Apache Camel routes
   - Service layer classes
   - Configuration files
   - Comprehensive test suites

3. **Migration Artifacts**:
   - `migration_output.json`: Complete analysis and generation results
   - `migration.log`: Detailed execution log

## Key Features

### Enterprise Integration Patterns (EIP)

The tool automatically identifies and implements common EIP patterns:

- **Scatter-Gather**: Parallel service calls with response aggregation
- **Content-Based Router**: Conditional message routing
- **Message Translator**: Data format transformation
- **Service Adapter**: External service integration
- **Aggregator**: Response combination logic

### Complexity Assessment

Processes are scored on three dimensions:
- **Flow Complexity** (1-5): From simple linear to advanced workflow patterns
- **Integration Complexity** (1-5): From single service to complex orchestration
- **Data Transformation Complexity** (1-5): From pass-through to custom logic

Migration approach is automatically selected based on total complexity score:
- Score 3-6: Direct Spring Boot controllers
- Score 7-10: Spring Boot + Basic Camel EIPs
- Score 11-13: Advanced Camel EIPs
- Score 14-15: Temporal Workflow + Spring Boot + Camel

### Temporal Workflow Integration

The tool conservatively identifies processes that benefit from Temporal:
- Human interaction requirements
- Long-running stateful behavior
- SLA-based timers and escalation logic

### Code Quality

Generated code follows best practices:
- Spring Boot conventions and annotations
- Proper dependency injection patterns
- Comprehensive error handling
- Input validation with Bean Validation
- Structured logging
- Monitoring and health checks

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

Key test scenarios:
- Complete workflow execution
- Individual agent functionality
- Error handling and edge cases
- Empty and invalid input handling

## Development

### Adding New Agents

1. Create agent in `agents/` directory
2. Implement agent function with signature: `(state: MigrationState) -> MigrationState`
3. Add agent to workflow in `workflow.py`
4. Add corresponding tests

### Extending Analysis

The tool is designed for extensibility:
- Add new TIBCO pattern recognition
- Extend complexity scoring criteria
- Add support for additional target platforms
- Implement custom code generation templates

## Configuration

Environment variables:
- `LOG_LEVEL`: Logging level (default: INFO)
- `OUTPUT_DIR`: Directory for generated files (default: current)

## Limitations

Current limitations:
- **TIBCO File Parsing**: Uses mock parsing for demonstration
- **LLM Integration**: Requires LLM configuration for full AI analysis
- **Code Generation**: Stubs for some generators (easily extensible)
- **Platform Support**: Focused on Spring Boot + Camel (extensible)

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions, issues, or contributions:
- Create GitHub issues for bugs and feature requests
- Check existing documentation and test cases
- Follow coding standards and add tests for new features