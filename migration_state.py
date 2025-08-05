"""
TIBCO BusinessWorks Migration State Management
Defines the shared state structure for the multi-agent migration workflow
"""

from typing import TypedDict, List, Dict, Any, Optional


class MigrationState(TypedDict):
    """Shared state across all migration agents"""
    
    # Input files and analysis
    tibco_files: List[Dict[str, Any]]
    project_name: str
    
    # Analysis results
    component_inventory: Dict[str, Any]
    complexity_assessment: Dict[str, Any]
    bpel_mapping: Dict[str, Any]
    integration_analysis: Dict[str, Any]
    
    # Architecture decisions
    target_architecture: Dict[str, Any]
    migration_strategy: Dict[str, Any]
    technology_stack: Dict[str, Any]
    
    # Code generation results
    project_structure: Dict[str, Any]
    data_models: List[Dict[str, Any]]
    controllers: List[Dict[str, Any]]
    camel_routes: List[Dict[str, Any]]
    services: List[Dict[str, Any]]
    configurations: List[Dict[str, Any]]
    
    # Testing and validation
    test_suites: List[Dict[str, Any]]
    validation_results: Dict[str, Any]
    
    # Meta information
    current_step: str
    errors: List[str]
    warnings: List[str]


class TemporalCandidate(TypedDict):
    """Structure for Temporal workflow candidates"""
    process_name: str
    reason: str
    sla: str
    requires_human_interaction: bool
    has_long_running_state: bool
    has_sla_timers: bool


class GeneratedFile(TypedDict):
    """Structure for generated code files"""
    path: str
    content: str
    file_type: str
    purpose: str
    dependencies: List[str]