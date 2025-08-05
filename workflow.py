"""
LangGraph Workflow for TIBCO BW to Spring Boot Migration
Orchestrates all 13+ agents in the migration process with monitoring
"""

import logging
import traceback
from typing import Dict, Any, List
from langgraph.graph import StateGraph, END
from migration_state import MigrationState
from config import CONFIG, setup_langsmith, setup_langfuse

# Import all agents
from agents.project_analyzer import project_analyzer_agent
from agents.complexity_assessor import complexity_assessor_agent
from agents.bpel_mapper import bpel_mapper_agent
from agents.temporal_identifier import temporal_usage_identifier_agent
from agents.architecture_designer import architecture_designer_agent
from agents.project_scaffolder import project_scaffolder_agent
from agents.data_model_generator import data_model_generator_agent
from agents.controller_generator import controller_generator_agent
from agents.camel_route_generator import camel_route_generator_agent
from agents.service_generator import service_generator_agent
from agents.processor_generator import processor_generator_agent
from agents.config_generator import config_generator_agent
from agents.test_generator import test_generator_agent
from agents.validation_agent import validation_agent
from agents.debugging_agent import debugging_agent

logger = logging.getLogger(__name__)


class MigrationWorkflow:
    """Main workflow orchestrator for TIBCO BW migration with monitoring"""
    
    def __init__(self):
        # Setup monitoring
        self.langsmith_client = setup_langsmith(CONFIG)
        self.langfuse_client = setup_langfuse(CONFIG)
        self.workflow = self._create_workflow()
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow for TIBCO BW migration"""
        
        workflow = StateGraph(MigrationState)
        
        # Add all agent nodes with monitoring wrappers
        workflow.add_node("project_analyzer", self._wrap_agent_with_monitoring(project_analyzer_agent, "project_analyzer"))
        workflow.add_node("complexity_assessor", self._wrap_agent_with_monitoring(complexity_assessor_agent, "complexity_assessor"))
        workflow.add_node("bpel_mapper", self._wrap_agent_with_monitoring(bpel_mapper_agent, "bpel_mapper"))
        workflow.add_node("temporal_identifier", self._wrap_agent_with_monitoring(temporal_usage_identifier_agent, "temporal_identifier"))
        workflow.add_node("architecture_designer", self._wrap_agent_with_monitoring(architecture_designer_agent, "architecture_designer"))
        workflow.add_node("project_scaffolder", self._wrap_agent_with_monitoring(project_scaffolder_agent, "project_scaffolder"))
        workflow.add_node("data_model_generator", self._wrap_agent_with_monitoring(data_model_generator_agent, "data_model_generator"))
        workflow.add_node("controller_generator", self._wrap_agent_with_monitoring(controller_generator_agent, "controller_generator"))
        workflow.add_node("camel_route_generator", self._wrap_agent_with_monitoring(camel_route_generator_agent, "camel_route_generator"))
        workflow.add_node("service_generator", self._wrap_agent_with_monitoring(service_generator_agent, "service_generator"))
        workflow.add_node("processor_generator", self._wrap_agent_with_monitoring(processor_generator_agent, "processor_generator"))
        workflow.add_node("config_generator", self._wrap_agent_with_monitoring(config_generator_agent, "config_generator"))
        workflow.add_node("test_generator", self._wrap_agent_with_monitoring(test_generator_agent, "test_generator"))
        workflow.add_node("validation_agent", self._wrap_agent_with_monitoring(validation_agent, "validation_agent"))
        workflow.add_node("debugging_agent", self._wrap_agent_with_monitoring(debugging_agent, "debugging_agent"))
        
        # Define workflow edges
        workflow.set_entry_point("project_analyzer")
        
        workflow.add_edge("project_analyzer", "complexity_assessor")
        workflow.add_edge("complexity_assessor", "bpel_mapper")
        workflow.add_edge("bpel_mapper", "temporal_identifier")
        workflow.add_edge("temporal_identifier", "architecture_designer")
        workflow.add_edge("architecture_designer", "project_scaffolder")
        workflow.add_edge("project_scaffolder", "data_model_generator")
        workflow.add_edge("data_model_generator", "controller_generator")
        workflow.add_edge("controller_generator", "camel_route_generator")
        workflow.add_edge("camel_route_generator", "service_generator")
        workflow.add_edge("service_generator", "processor_generator")
        workflow.add_edge("processor_generator", "config_generator")
        workflow.add_edge("config_generator", "test_generator")
        workflow.add_edge("test_generator", "validation_agent")
        workflow.add_edge("validation_agent", "debugging_agent")
        workflow.add_edge("debugging_agent", END)
        
        return workflow.compile()
    
    def _wrap_agent_with_monitoring(self, agent_func, agent_name: str):
        """Wrap agent function with monitoring and observability"""
        
        def monitored_agent(state: MigrationState) -> MigrationState:
            # Start LangFuse trace if available
            trace = None
            if self.langfuse_client:
                try:
                    trace = self.langfuse_client.trace(
                        name=f"tibco_migration_{agent_name}",
                        metadata={
                            "agent": agent_name,
                            "project": state.get("project_name", "unknown"),
                            "step": state.get("current_step", "unknown")
                        }
                    )
                except Exception as e:
                    logger.warning(f"Failed to start LangFuse trace for {agent_name}: {e}")
            
            # Execute agent with monitoring
            start_time = None
            try:
                import time
                start_time = time.time()
                
                logger.info(f"Starting agent: {agent_name}")
                
                # Execute the agent
                result_state = agent_func(state)
                
                # Calculate execution time
                execution_time = time.time() - start_time if start_time else 0
                
                # Log success
                logger.info(f"Completed agent: {agent_name} in {execution_time:.2f}s")
                
                # Update LangFuse trace
                if trace:
                    try:
                        trace.update(
                            output={"status": "success", "execution_time": execution_time},
                            metadata={
                                "errors": len(result_state.get("errors", [])),
                                "warnings": len(result_state.get("warnings", []))
                            }
                        )
                    except Exception as e:
                        logger.warning(f"Failed to update LangFuse trace for {agent_name}: {e}")
                
                return result_state
                
            except Exception as e:
                execution_time = time.time() - start_time if start_time else 0
                error_msg = f"Agent {agent_name} failed: {str(e)}"
                logger.error(error_msg, exc_info=True)
                
                # Update state with error
                state["errors"].append(error_msg)
                state["current_step"] = f"{agent_name}_failed"
                
                # Update LangFuse trace with error
                if trace:
                    try:
                        trace.update(
                            output={"status": "error", "error": str(e), "execution_time": execution_time},
                            metadata={"traceback": traceback.format_exc()}
                        )
                    except Exception as trace_error:
                        logger.warning(f"Failed to update LangFuse trace with error for {agent_name}: {trace_error}")
                
                return state
        
        return monitored_agent
    
    def run_migration(self, tibco_files: List[Dict], project_name: str) -> MigrationState:
        """Run the complete migration workflow with monitoring"""
        
        # Start overall workflow trace
        workflow_trace = None
        if self.langfuse_client:
            try:
                workflow_trace = self.langfuse_client.trace(
                    name="tibco_migration_workflow",
                    metadata={
                        "project": project_name,
                        "files_count": len(tibco_files),
                        "config": {
                            "llm_provider": CONFIG.llm_provider,
                            "mock_mode": CONFIG.enable_mock_mode
                        }
                    }
                )
            except Exception as e:
                logger.warning(f"Failed to start workflow trace: {e}")
        
        logger.info(f"Starting migration workflow for project: {project_name}")
        
        initial_state = MigrationState(
            tibco_files=tibco_files,
            project_name=project_name,
            component_inventory={},
            complexity_assessment={},
            bpel_mapping={},
            integration_analysis={},
            target_architecture={},
            migration_strategy={},
            technology_stack={},
            project_structure={},
            data_models=[],
            controllers=[],
            camel_routes=[],
            services=[],
            configurations=[],
            test_suites=[],
            validation_results={},
            current_step="",
            errors=[],
            warnings=[]
        )
        
        try:
            import time
            start_time = time.time()
            
            # Execute workflow
            final_state = self.workflow.invoke(initial_state)
            
            execution_time = time.time() - start_time
            
            logger.info(f"Migration workflow completed in {execution_time:.2f}s. Current step: {final_state.get('current_step')}")
            
            if final_state.get("errors"):
                logger.warning(f"Workflow completed with {len(final_state['errors'])} errors")
                for error in final_state["errors"]:
                    logger.error(f"  - {error}")
            
            # Update workflow trace
            if workflow_trace:
                try:
                    workflow_trace.update(
                        output={
                            "status": "completed",
                            "execution_time": execution_time,
                            "final_step": final_state.get("current_step"),
                            "errors": len(final_state.get("errors", [])),
                            "warnings": len(final_state.get("warnings", []))
                        },
                        metadata={
                            "generated_artifacts": {
                                "data_models": len(final_state.get("data_models", [])),
                                "controllers": len(final_state.get("controllers", [])),
                                "services": len(final_state.get("services", [])),
                                "camel_routes": len(final_state.get("camel_routes", [])),
                                "test_suites": len(final_state.get("test_suites", []))
                            }
                        }
                    )
                except Exception as e:
                    logger.warning(f"Failed to update workflow trace: {e}")
            
            return final_state
            
        except Exception as e:
            logger.error(f"Migration workflow failed: {str(e)}")
            initial_state["errors"].append(f"Workflow execution failed: {str(e)}")
            
            # Update workflow trace with error
            if workflow_trace:
                try:
                    workflow_trace.update(
                        output={"status": "failed", "error": str(e)},
                        metadata={"traceback": traceback.format_exc()}
                    )
                except Exception as trace_error:
                    logger.warning(f"Failed to update workflow trace with error: {trace_error}")
            
            return initial_state


# Factory function for easy workflow creation
def create_migration_workflow() -> MigrationWorkflow:
    """Create and return a new migration workflow instance"""
    return MigrationWorkflow()


# Usage example function
def run_migration_workflow(tibco_files: List[Dict], project_name: str) -> MigrationState:
    """Run the complete migration workflow"""
    workflow = create_migration_workflow()
    return workflow.run_migration(tibco_files, project_name)