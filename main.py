"""
Main Application Entry Point
TIBCO BusinessWorks to Spring Boot Migration Tool
"""

import logging
import sys
import json
import argparse
from typing import List, Dict, Any
from pathlib import Path
from workflow import run_migration_workflow
from input_loader import load_tibco_project

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('migration.log')
    ]
)

logger = logging.getLogger(__name__)


def load_sample_tibco_files() -> List[Dict[str, Any]]:
    """Load sample TIBCO files for demonstration"""
    return [
        {
            "name": "CreditAggregation.bwp",
            "type": "process",
            "path": "CreditScoring/CreditAggregation.bwp",
            "size": 15420,
            "content": "<?xml version='1.0' encoding='UTF-8'?><bpws:process>..."
        },
        {
            "name": "ScoreValidation.bwp", 
            "type": "process",
            "path": "CreditScoring/ScoreValidation.bwp",
            "size": 8750,
            "content": "<?xml version='1.0' encoding='UTF-8'?><bpws:process>..."
        },
        {
            "name": "CreditRequest.xsd",
            "type": "schema",
            "path": "schemas/CreditRequest.xsd",
            "size": 2100,
            "content": "<?xml version='1.0' encoding='UTF-8'?><xs:schema>..."
        },
        {
            "name": "CreditResponse.xsd",
            "type": "schema", 
            "path": "schemas/CreditResponse.xsd",
            "size": 3200,
            "content": "<?xml version='1.0' encoding='UTF-8'?><xs:schema>..."
        },
        {
            "name": "equifax.httpConnResource",
            "type": "connection",
            "path": "resources/equifax.httpConnResource",
            "size": 856,
            "content": "<?xml version='1.0' encoding='UTF-8'?><httpConnResource>..."
        },
        {
            "name": "experian.httpConnResource",
            "type": "connection",
            "path": "resources/experian.httpConnResource", 
            "size": 892,
            "content": "<?xml version='1.0' encoding='UTF-8'?><httpConnResource>..."
        },
        {
            "name": "global.substvar",
            "type": "substitution_variables",
            "path": "global.substvar",
            "size": 450,
            "content": "<?xml version='1.0' encoding='UTF-8'?><repository>..."
        }
    ]


def display_migration_results(final_state: Dict[str, Any]) -> None:
    """Display migration results in a readable format"""
    
    print("\n" + "="*80)
    print("TIBCO BW TO SPRING BOOT MIGRATION RESULTS")
    print("="*80)
    
    # Project info
    project_name = final_state.get("project_name", "Unknown")
    current_step = final_state.get("current_step", "Unknown")
    
    print(f"\nProject Name: {project_name}")
    print(f"Final Step: {current_step}")
    
    # Component inventory
    inventory = final_state.get("component_inventory", {})
    if inventory:
        print(f"\nComponent Inventory:")
        print(f"  - Modules: {len(inventory.get('modules', []))}")
        print(f"  - Processes: {len(inventory.get('processes', []))}")
        print(f"  - Schemas: {len(inventory.get('schemas', []))}")
        print(f"  - Integrations: {len(inventory.get('integrations', []))}")
        print(f"  - Configurations: {len(inventory.get('configurations', []))}")
    
    # Complexity assessment
    complexity = final_state.get("complexity_assessment", {})
    if complexity:
        overall = complexity.get("overall_assessment", {})
        print(f"\nComplexity Assessment:")
        print(f"  - Total Processes: {overall.get('total_processes', 0)}")
        print(f"  - Recommended Stack: {', '.join(overall.get('recommended_stack', []))}")
        print(f"  - Temporal Required: {overall.get('temporal_required', False)}")
        print(f"  - Estimated Effort: {overall.get('estimated_effort_weeks', 0)} weeks")
        
        dist = overall.get("complexity_distribution", {})
        if dist:
            print(f"  - Complexity Distribution:")
            print(f"    - Simple: {dist.get('simple', 0)}")
            print(f"    - Medium: {dist.get('medium', 0)}")
            print(f"    - Complex: {dist.get('complex', 0)}")
    
    # BPEL mapping
    bpel_mapping = final_state.get("bpel_mapping", {})
    if bpel_mapping:
        global_patterns = bpel_mapping.get("global_patterns", {})
        print(f"\nBPEL Mapping:")
        print(f"  - Process Mappings: {len(bpel_mapping.get('process_mappings', []))}")
        print(f"  - Identified EIPs: {', '.join(global_patterns.get('identified_eips', []))}")
        print(f"  - Camel Components: {', '.join(global_patterns.get('camel_components_needed', []))}")
    
    # Temporal candidates
    temporal = final_state.get("temporal_candidates", {})
    if temporal:
        candidates = temporal.get("temporal_candidates", [])
        non_temporal = temporal.get("non_temporal_processes", [])
        print(f"\nTemporal Analysis:")
        print(f"  - Temporal Candidates: {len(candidates)}")
        for candidate in candidates:
            print(f"    - {candidate.get('process_name')}: {candidate.get('reason')}")
        print(f"  - Non-Temporal Processes: {len(non_temporal)}")
    
    # Generated artifacts
    data_models = final_state.get("data_models", [])
    controllers = final_state.get("controllers", [])
    camel_routes = final_state.get("camel_routes", [])
    services = final_state.get("services", [])
    
    print(f"\nGenerated Artifacts:")
    print(f"  - Data Models: {len(data_models)}")
    print(f"  - Controllers: {len(controllers)}")
    print(f"  - Camel Routes: {len(camel_routes)}")
    print(f"  - Services: {len(services)}")
    
    # Errors and warnings
    errors = final_state.get("errors", [])
    warnings = final_state.get("warnings", [])
    
    if errors:
        print(f"\nErrors ({len(errors)}):")
        for error in errors:
            print(f"  - {error}")
    
    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for warning in warnings:
            print(f"  - {warning}")
    
    # Validation results
    validation = final_state.get("validation_results", {})
    if validation:
        print(f"\nValidation Results:")
        print(f"  - Overall Status: {validation.get('overall_status', 'Unknown')}")
        print(f"  - Critical Issues: {validation.get('critical_issues', 0)}")
        print(f"  - Warnings: {validation.get('warnings', 0)}")
        
        recommendations = validation.get("recommendations", [])
        if recommendations:
            print(f"  - Recommendations:")
            for rec in recommendations:
                print(f"    - {rec}")
    
    print("\n" + "="*80)


def write_generated_code_files(final_state: Dict[str, Any], output_dir: str = "./output") -> None:
    """Write all generated code files to disk"""
    try:
        from config import CONFIG
        output_path = Path(CONFIG.output_directory if hasattr(CONFIG, 'output_directory') else output_dir)
        output_path.mkdir(exist_ok=True)
        
        project_name = final_state.get("project_name", "generated_project")
        project_path = output_path / project_name
        project_path.mkdir(exist_ok=True)
        
        logger.info(f"Writing generated code to {project_path}")
        
        # Write project structure files
        project_structure = final_state.get("project_structure", {})
        
        # Write Maven files
        for file_info in project_structure.get("maven_files", []):
            file_path = project_path / file_info["path"]
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info["content"])
            logger.debug(f"Created Maven file: {file_path}")
        
        # Write source files
        for file_info in project_structure.get("source_files", []):
            file_path = project_path / file_info["path"]
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info["content"])
            logger.debug(f"Created source file: {file_path}")
            
        # Write config files
        for file_info in project_structure.get("config_files", []):
            file_path = project_path / file_info["path"]
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info["content"])
            logger.debug(f"Created config file: {file_path}")
            
        # Write Docker files
        for file_info in project_structure.get("docker_files", []):
            file_path = project_path / file_info["path"]
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info["content"])
            logger.debug(f"Created Docker file: {file_path}")
            
        # Write build files
        for file_info in project_structure.get("build_files", []):
            file_path = project_path / file_info["path"]
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(file_info["content"])
            logger.debug(f"Created build file: {file_path}")
        
        # Write data models
        data_models = final_state.get("data_models", [])
        for model in data_models:
            if model.get("file_path") and model.get("content"):
                file_path = project_path / model["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(model["content"])
                logger.debug(f"Created data model: {file_path}")
        
        # Write controllers
        controllers = final_state.get("controllers", [])
        for controller in controllers:
            if controller.get("file_path") and controller.get("content"):
                file_path = project_path / controller["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(controller["content"])
                logger.debug(f"Created controller: {file_path}")
        
        # Write services (interface and implementation files)
        services = final_state.get("services", [])
        for service in services:
            # Write service interface
            if service.get("interface_path") and service.get("interface_content"):
                file_path = project_path / service["interface_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(service["interface_content"])
                logger.debug(f"Created service interface: {file_path}")
            
            # Write service implementation
            if service.get("implementation_path") and service.get("implementation_content"):
                file_path = project_path / service["implementation_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(service["implementation_content"])
                logger.debug(f"Created service implementation: {file_path}")
            
            # Fallback for services with single content field
            elif service.get("file_path") and service.get("content"):
                file_path = project_path / service["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(service["content"])
                logger.debug(f"Created service: {file_path}")
        
        # Write Camel routes
        camel_routes = final_state.get("camel_routes", [])
        for route in camel_routes:
            if route.get("file_path") and route.get("content"):
                file_path = project_path / route["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(route["content"])
                logger.debug(f"Created Camel route: {file_path}")
        
        # Write processors
        processors = final_state.get("processors", [])
        for processor in processors:
            if processor.get("file_path") and processor.get("content"):
                file_path = project_path / processor["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(processor["content"])
                logger.debug(f"Created processor: {file_path}")
        
        # Write configuration files
        configurations = final_state.get("configurations", [])
        for config in configurations:
            if config.get("file_path") and config.get("content"):
                file_path = project_path / config["file_path"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(config["content"])
                logger.debug(f"Created config: {file_path}")
        
        # Write test files
        test_suites = final_state.get("test_suites", [])
        for test_suite in test_suites:
            test_classes = test_suite.get("test_classes", [])
            for test_class in test_classes:
                if test_class.get("file_path") and test_class.get("content"):
                    file_path = project_path / test_class["file_path"]
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(test_class["content"])
                    logger.debug(f"Created test: {file_path}")
        
        # Count files written
        total_files = sum(1 for f in project_path.rglob("*") if f.is_file())
        
        logger.info(f"Successfully wrote {total_files} files to {project_path}")
        print(f"\n📁 Generated code written to: {project_path.absolute()}")
        
    except Exception as e:
        logger.error(f"Failed to write generated code files: {str(e)}")


def save_migration_output(final_state: Dict[str, Any], output_file: str = "migration_output.json") -> None:
    """Save migration results to a JSON file"""
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(final_state, f, indent=2, ensure_ascii=False)
        logger.info(f"Migration results saved to {output_file}")
    except Exception as e:
        logger.error(f"Failed to save migration output: {str(e)}")


def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="TIBCO BusinessWorks to Spring Boot Migration Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Migrate from local directory (interactive CLI)
  python main.py /path/to/tibco/project --interactive
  
  # Migrate from GitHub repository (standard mode)
  python main.py https://github.com/user/tibco-project.git
  
  # Start web UI
  python main.py --web-ui
  
  # Use sample data (default)
  python main.py
  
  # Specify output directory
  python main.py /path/to/project --output ./my-spring-app
        """
    )
    
    parser.add_argument(
        'source',
        nargs='?',
        help='TIBCO project source: local directory path or GitHub URL'
    )
    
    parser.add_argument(
        '--output', '-o',
        default='./output',
        help='Output directory for generated Spring Boot application (default: ./output)'
    )
    
    parser.add_argument(
        '--project-name', '-n',
        help='Name for the generated Spring Boot project (auto-detected if not specified)'
    )
    
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    
    parser.add_argument(
        '--sample',
        action='store_true',
        help='Use sample TIBCO data instead of loading from source'
    )
    
    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Run in interactive CLI mode with progress animation and user consent'
    )
    
    parser.add_argument(
        '--web-ui', '-w',
        action='store_true',
        help='Start web UI server for migration monitoring'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=8090,
        help='Port for web UI server (default: 8090)'
    )
    
    return parser.parse_args()


def configure_logging(debug: bool):
    """Configure logging level based on arguments"""
    if debug:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("Debug logging enabled")


def extract_project_name_from_files(tibco_files: List[Dict[str, Any]], source: str) -> str:
    """Extract project name from loaded TIBCO files or source"""
    
    # Try to get from the first process file
    for file_info in tibco_files:
        if file_info.get("type") == "process":
            name = file_info.get("name", "")
            if name:
                # Remove file extension and clean up
                project_name = name.replace('.bwp', '').replace('.', '_').lower()
                if project_name:
                    return project_name
    
    # Try to get from service descriptor
    for file_info in tibco_files:
        if file_info.get("type") == "service_descriptor":
            title = file_info.get("title", "")
            if title:
                return title.replace(' ', '_').lower()
    
    # Fallback to source directory name
    if source:
        if source.startswith('http'):
            # Extract repo name from GitHub URL
            import re
            match = re.search(r'/([^/]+?)(?:\.git)?/?$', source)
            if match:
                return match.group(1).replace('-', '_').lower()
        else:
            # Use directory name
            return Path(source).name.replace('-', '_').lower()
    
    # Final fallback
    return "migrated_tibco_service"


def start_web_ui(port: int):
    """Start the web UI server"""
    try:
        import uvicorn
        from web_ui import app
        
        logger.info(f"Starting web UI server on http://localhost:{port}")
        print(f"\n🌐 Web UI available at: http://localhost:{port}")
        print("💡 Open this URL in your browser to start migration")
        print("🔧 Use Ctrl+C to stop the server\n")
        
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=port,
            log_level="info"
        )
        
    except ImportError:
        logger.error("Web UI dependencies not installed. Please install: pip install fastapi uvicorn websockets")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Failed to start web UI: {e}")
        sys.exit(1)


def run_interactive_migration(tibco_files: List[Dict[str, Any]], project_name: str) -> Dict[str, Any]:
    """Run migration in interactive CLI mode"""
    try:
        from interactive_workflow import run_interactive_migration
        return run_interactive_migration(tibco_files, project_name)
    except ImportError:
        logger.error("Interactive CLI dependencies not installed. Please install: pip install rich yaspin")
        sys.exit(1)


def main():
    """Main application entry point"""
    args = parse_arguments()
    configure_logging(args.debug)
    
    logger.info("Starting TIBCO BW to Spring Boot Migration Tool")
    
    # Handle web UI mode
    if args.web_ui:
        start_web_ui(args.port)
        return
    
    try:
        # Load TIBCO project files
        if args.sample or not args.source:
            logger.info("Loading sample TIBCO project files...")
            tibco_files = load_sample_tibco_files()
            project_name = "credit_scoring_service"
        else:
            logger.info(f"Loading TIBCO project from: {args.source}")
            tibco_files = load_tibco_project(args.source)
            
            # Extract project name
            if args.project_name:
                project_name = args.project_name
            else:
                # Try to extract from loaded project
                project_name = extract_project_name_from_files(tibco_files, args.source)
        
        logger.info(f"Loaded {len(tibco_files)} TIBCO files")
        logger.info(f"Project name: {project_name}")
        
        # Choose migration mode
        if args.interactive:
            logger.info("Starting interactive migration workflow...")
            final_state = run_interactive_migration(tibco_files, project_name)
        else:
            logger.info("Starting standard migration workflow...")
            final_state = run_migration_workflow(tibco_files, project_name)
        
        # Display results
        display_migration_results(final_state)
        
        # Write generated code files to disk
        write_generated_code_files(final_state, args.output)
        
        # Save output
        save_migration_output(final_state)
        
        # Check for success
        if final_state.get("errors"):
            logger.error("Migration completed with errors")
            sys.exit(1)
        else:
            logger.info("Migration completed successfully")
            sys.exit(0)
            
    except KeyboardInterrupt:
        logger.info("Migration interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Migration failed with unexpected error: {str(e)}")
        if args.debug if 'args' in locals() else False:
            import traceback
            logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()