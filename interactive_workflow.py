"""
Interactive Workflow Manager
Provides user consent, progress visualization, and agent-by-agent execution
"""

import time
import logging
from typing import Dict, Any, List, Optional
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table
from rich.tree import Tree
from rich.text import Text
from rich import print as rprint
from yaspin import yaspin
import threading
import asyncio

from migration_state import MigrationState
from workflow import MigrationWorkflow

logger = logging.getLogger(__name__)


class InteractiveWorkflowManager:
    """Manages interactive migration workflow with user consent and progress tracking"""
    
    def __init__(self, config):
        self.config = config
        self.console = Console()
        self.workflow = MigrationWorkflow()
        
        # Agent definitions with descriptions
        self.agents = [
            {
                "name": "project_analyzer",
                "title": "📁 Project Analyzer",
                "description": "Analyzes TIBCO project structure and extracts component inventory",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "complexity_assessor",
                "title": "📊 Complexity Assessor", 
                "description": "Evaluates migration complexity and recommends technology stack",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "bpel_mapper",
                "title": "🔄 BPEL Mapper",
                "description": "Maps BPEL patterns to Apache Camel Enterprise Integration Patterns",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "temporal_identifier",
                "title": "⏰ Temporal Identifier",
                "description": "Identifies candidates for Temporal workflow implementation",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "architecture_designer",
                "title": "🏗️ Architecture Designer",
                "description": "Designs target Spring Boot architecture and technology choices",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "project_scaffolder",
                "title": "🚧 Project Scaffolder",
                "description": "Generates complete Spring Boot project structure with Maven configuration",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "data_model_generator",
                "title": "💾 Data Model Generator",
                "description": "Converts XSD schemas to Java POJOs and Records",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "controller_generator",
                "title": "🎮 Controller Generator",
                "description": "Generates Spring Boot REST controllers from TIBCO service endpoints",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "camel_route_generator",
                "title": "🐪 Camel Route Generator",
                "description": "Converts TIBCO processes to Apache Camel integration routes",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "service_generator",
                "title": "⚙️ Service Generator",
                "description": "Creates Spring Boot service layer with business logic orchestration",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "processor_generator",
                "title": "🔧 Processor Generator",
                "description": "Generates Apache Camel processors for data transformation",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "config_generator",
                "title": "⚙️ Configuration Generator",
                "description": "Creates application configuration and property files",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "test_generator",
                "title": "🧪 Test Generator",
                "description": "Generates comprehensive test suites with unit and integration tests",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "validation_agent",
                "title": "✅ Validation Agent",
                "description": "Validates generated code and performs compilation verification",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            },
            {
                "name": "debugging_agent",
                "title": "🐛 Debugging Agent",
                "description": "Automatically fixes compilation errors and code issues",
                "function": self.workflow._wrap_agent_with_monitoring,
                "status": "pending"
            }
        ]
    
    def run_interactive_migration(self, tibco_files: List[Dict[str, Any]], project_name: str) -> Dict[str, Any]:
        """Run migration with interactive user consent"""
        
        self.console.clear()
        self._display_welcome_banner(project_name, len(tibco_files))
        
        # Initialize state
        state = MigrationState({
            "project_name": project_name,
            "tibco_files": tibco_files,
            "current_step": "initialization",
            "errors": [],
            "warnings": []
        })
        
        # Run agents interactively
        for i, agent_info in enumerate(self.agents):
            try:
                # Display agent information
                self._display_agent_info(agent_info, i + 1, len(self.agents))
                
                # Get user consent
                if not self._get_user_consent(agent_info):
                    self.console.print("[yellow]Migration cancelled by user[/yellow]")
                    return state
                
                # Execute agent with progress tracking
                agent_info["status"] = "running"
                self._update_progress_display()
                
                state = self._execute_agent_with_progress(agent_info, state)
                
                agent_info["status"] = "completed"
                
                # Display results
                self._display_agent_results(agent_info, state)
                
                # Check for errors
                if state.get("errors"):
                    if not self._handle_errors(state):
                        break
                
                self.console.print()  # Add spacing
                
            except KeyboardInterrupt:
                self.console.print("\n[red]Migration interrupted by user[/red]")
                return state
            except Exception as e:
                logger.error(f"Error in agent {agent_info['name']}: {str(e)}")
                agent_info["status"] = "failed"
                state["errors"].append(f"Agent {agent_info['name']} failed: {str(e)}")
                
                if not self._handle_errors(state):
                    break
        
        # Display final summary
        self._display_final_summary(state)
        
        return state
    
    def _display_welcome_banner(self, project_name: str, file_count: int):
        """Display welcome banner with project information"""
        
        banner = f"""
🚀 TIBCO BusinessWorks to Spring Boot Migration Tool
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Project: {project_name}
Files: {file_count} TIBCO artifacts loaded
Model: GPT-4o-mini with LangSmith tracing

This interactive migration will process your TIBCO project step by step,
allowing you to review and approve each stage of the conversion.
        """
        
        self.console.print(Panel(banner, border_style="blue", padding=(1, 2)))
    
    def _display_agent_info(self, agent_info: Dict[str, Any], current: int, total: int):
        """Display information about the current agent"""
        
        progress_text = f"[{current}/{total}]"
        title = f"{progress_text} {agent_info['title']}"
        
        table = Table(show_header=False, box=None, padding=(0, 1))
        table.add_column("Field", style="bold cyan")
        table.add_column("Value")
        
        table.add_row("Agent", agent_info['name'])
        table.add_row("Description", agent_info['description'])
        table.add_row("Status", "[yellow]Ready to execute[/yellow]")
        
        self.console.print(Panel(table, title=title, border_style="green"))
    
    def _get_user_consent(self, agent_info: Dict[str, Any]) -> bool:
        """Get user consent to proceed with agent execution"""
        
        try:
            return Confirm.ask(
                f"🤔 Execute {agent_info['title']}?",
                default=True
            )
        except EOFError:
            # Handle non-interactive environments by auto-approving
            self.console.print(f"[yellow]Auto-approving {agent_info['title']} (non-interactive environment)[/yellow]")
            return True
        except KeyboardInterrupt:
            self.console.print("[red]Migration cancelled by user[/red]")
            return False
    
    def _execute_agent_with_progress(self, agent_info: Dict[str, Any], state: MigrationState) -> MigrationState:
        """Execute agent with animated progress display"""
        
        with yaspin(
            text=f"Executing {agent_info['title']}...",
            color="cyan",
            spinner="dots12"
        ) as spinner:
            
            # Import the actual agent function
            agent_name = agent_info["name"]
            
            if agent_name == "project_analyzer":
                from agents.project_analyzer import project_analyzer_agent
                agent_func = project_analyzer_agent
            elif agent_name == "complexity_assessor":
                from agents.complexity_assessor import complexity_assessor_agent
                agent_func = complexity_assessor_agent
            elif agent_name == "bpel_mapper":
                from agents.bpel_mapper import bpel_mapper_agent
                agent_func = bpel_mapper_agent
            elif agent_name == "temporal_identifier":
                from agents.temporal_identifier import temporal_usage_identifier_agent
                agent_func = temporal_usage_identifier_agent
            elif agent_name == "architecture_designer":
                from agents.architecture_designer import architecture_designer_agent
                agent_func = architecture_designer_agent
            elif agent_name == "project_scaffolder":
                from agents.project_scaffolder import project_scaffolder_agent
                agent_func = project_scaffolder_agent
            elif agent_name == "data_model_generator":
                from agents.data_model_generator import data_model_generator_agent
                agent_func = data_model_generator_agent
            elif agent_name == "controller_generator":
                from agents.controller_generator import controller_generator_agent
                agent_func = controller_generator_agent
            elif agent_name == "camel_route_generator":
                from agents.camel_route_generator import camel_route_generator_agent
                agent_func = camel_route_generator_agent
            elif agent_name == "service_generator":
                from agents.service_generator import service_generator_agent
                agent_func = service_generator_agent
            elif agent_name == "processor_generator":
                from agents.processor_generator import processor_generator_agent
                agent_func = processor_generator_agent
            elif agent_name == "config_generator":
                from agents.config_generator import config_generator_agent
                agent_func = config_generator_agent
            elif agent_name == "test_generator":
                from agents.test_generator import test_generator_agent
                agent_func = test_generator_agent
            elif agent_name == "validation_agent":
                from agents.validation_agent import validation_agent
                agent_func = validation_agent
            elif agent_name == "debugging_agent":
                from agents.debugging_agent import debugging_agent
                agent_func = debugging_agent
            else:
                raise ValueError(f"Unknown agent: {agent_name}")
            
            # Execute the agent
            start_time = time.time()
            result_state = agent_func(state)
            execution_time = time.time() - start_time
            
            spinner.text = f"✅ {agent_info['title']} completed in {execution_time:.2f}s"
            spinner.ok("✅")
            
            return result_state
    
    def _display_agent_results(self, agent_info: Dict[str, Any], state: MigrationState):
        """Display results after agent execution"""
        
        results_table = Table(show_header=False, box=None)
        results_table.add_column("Metric", style="bold")
        results_table.add_column("Value", style="green")
        
        # Extract relevant metrics based on agent type
        agent_name = agent_info["name"]
        
        if agent_name == "project_analyzer":
            inventory = state.get("component_inventory", {})
            results_table.add_row("Modules Found", str(len(inventory.get("modules", []))))
            results_table.add_row("Processes Found", str(len(inventory.get("processes", []))))
            results_table.add_row("Schemas Found", str(len(inventory.get("schemas", []))))
        
        elif agent_name == "complexity_assessor":
            assessment = state.get("complexity_assessment", {})
            overall = assessment.get("overall_assessment", {})
            results_table.add_row("Complexity Score", str(overall.get("total_complexity_score", 0)))
            results_table.add_row("Recommended Effort", overall.get("estimated_effort", "Unknown"))
        
        elif agent_name == "data_model_generator":
            models = state.get("data_models", [])
            results_table.add_row("Generated Models", str(len(models)))
        
        elif agent_name == "controller_generator":
            controllers = state.get("controllers", [])
            results_table.add_row("Generated Controllers", str(len(controllers)))
        
        elif agent_name == "camel_route_generator":
            routes = state.get("camel_routes", [])
            results_table.add_row("Generated Routes", str(len(routes)))
        
        elif agent_name == "validation_agent":
            validation = state.get("validation_results", {})
            results_table.add_row("Overall Status", validation.get("overall_status", "Unknown"))
            results_table.add_row("Critical Issues", str(validation.get("critical_issues", 0)))
        
        # Always show errors and warnings
        errors = state.get("errors", [])
        warnings = state.get("warnings", [])
        
        if errors:
            results_table.add_row("Errors", f"[red]{len(errors)}[/red]")
        if warnings:
            results_table.add_row("Warnings", f"[yellow]{len(warnings)}[/yellow]")
        
        if not errors and not warnings:
            results_table.add_row("Status", "[green]✅ Success[/green]")
        
        self.console.print(Panel(results_table, title="📊 Results", border_style="blue"))
    
    def _update_progress_display(self):
        """Update the overall progress display"""
        
        completed = sum(1 for agent in self.agents if agent["status"] == "completed")
        total = len(self.agents)
        
        progress_bar = "█" * completed + "░" * (total - completed)
        progress_text = f"Overall Progress: [{completed}/{total}] {progress_bar}"
        
        self.console.print(f"[cyan]{progress_text}[/cyan]")
    
    def _handle_errors(self, state: MigrationState) -> bool:
        """Handle errors and get user decision to continue"""
        
        errors = state.get("errors", [])
        if not errors:
            return True
        
        self.console.print(Panel(
            "\n".join([f"❌ {error}" for error in errors[-3:]]),  # Show last 3 errors
            title="⚠️ Errors Detected",
            border_style="red"
        ))
        
        try:
            return Confirm.ask(
                "🤔 Continue with migration despite errors?",
                default=True
            )
        except EOFError:
            # Auto-continue in non-interactive environments
            self.console.print("[yellow]Auto-continuing despite errors (non-interactive environment)[/yellow]")
            return True
        except KeyboardInterrupt:
            self.console.print("[red]Migration cancelled by user[/red]")
            return False
    
    def _display_final_summary(self, state: MigrationState):
        """Display final migration summary"""
        
        # Count completed agents
        completed_agents = [agent for agent in self.agents if agent["status"] == "completed"]
        failed_agents = [agent for agent in self.agents if agent["status"] == "failed"]
        
        # Create summary table
        summary_table = Table(title="🎯 Migration Summary")
        summary_table.add_column("Metric", style="bold")
        summary_table.add_column("Value")
        
        summary_table.add_row("Agents Completed", f"[green]{len(completed_agents)}/{len(self.agents)}[/green]")
        summary_table.add_row("Agents Failed", f"[red]{len(failed_agents)}[/red]" if failed_agents else "[green]0[/green]")
        
        # Add artifact counts
        data_models = state.get("data_models", [])
        controllers = state.get("controllers", [])
        routes = state.get("camel_routes", [])
        services = state.get("services", [])
        
        summary_table.add_row("Data Models", str(len(data_models)))
        summary_table.add_row("Controllers", str(len(controllers)))
        summary_table.add_row("Camel Routes", str(len(routes)))
        summary_table.add_row("Services", str(len(services)))
        
        # Overall status
        if failed_agents or state.get("errors"):
            summary_table.add_row("Status", "[yellow]⚠️ Completed with issues[/yellow]")
        else:
            summary_table.add_row("Status", "[green]✅ Successfully completed[/green]")
        
        self.console.print(summary_table)
        
        # Show final message
        if not failed_agents and not state.get("errors"):
            self.console.print(Panel(
                "🎉 Migration completed successfully!\nYour Spring Boot application is ready.",
                border_style="green",
                padding=(1, 2)
            ))
        else:
            self.console.print(Panel(
                "⚠️ Migration completed with some issues.\nPlease review the generated code before deployment.",
                border_style="yellow",
                padding=(1, 2)
            ))


def run_interactive_migration(tibco_files: List[Dict[str, Any]], project_name: str) -> Dict[str, Any]:
    """Main function to run interactive migration"""
    from config import CONFIG
    
    manager = InteractiveWorkflowManager(CONFIG)
    return manager.run_interactive_migration(tibco_files, project_name)