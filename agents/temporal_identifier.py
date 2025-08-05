"""
Temporal Usage Identifier Agent
Identifies TIBCO processes suitable for Temporal Workflow integration
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState, TemporalCandidate

logger = logging.getLogger(__name__)


class TemporalUsageIdentifierAgent:
    """Agent responsible for identifying Temporal workflow candidates"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def identify_temporal_candidates(self, state: MigrationState) -> MigrationState:
        """
        Identify processes that require Temporal Workflow integration using LLM
        """
        logger.info("Starting LLM-based Temporal candidate identification")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback identification")
                candidates = self._fallback_identification(state)
            else:
                candidates = self._llm_identify_temporal_candidates(state)
            
            # Add Temporal analysis to state
            state["temporal_candidates"] = candidates
            
            num_temporal = len(candidates.get("temporal_candidates", []))
            num_non_temporal = len(candidates.get("non_temporal_processes", []))
            logger.info(f"Identified {num_temporal} Temporal candidates, "
                       f"{num_non_temporal} non-Temporal processes")
            
        except Exception as e:
            logger.error(f"Error in Temporal identification: {str(e)}")
            state["errors"].append(f"Temporal identification failed: {str(e)}")
        
        return state
    
    def _llm_identify_temporal_candidates(self, state: MigrationState) -> Dict[str, Any]:
        """Identify Temporal candidates using LLM intelligence"""
        component_inventory = state["component_inventory"]
        complexity_assessment = state["complexity_assessment"]
        
        prompt = PromptTemplate(
            input_variables=["component_inventory", "complexity_assessment"],
            template="""
You are a Temporal Workflow expert analyzing TIBCO BusinessWorks processes to identify candidates for Temporal implementation.

Component Inventory:
{component_inventory}

Complexity Assessment:
{complexity_assessment}

Analyze each process to determine if it requires Temporal Workflow implementation based on these criteria:

1. **Long-Running State Management**
   - Processes with timers, delays, or scheduled activities
   - Processes that wait for external events or user input
   - Processes with state that persists beyond single request-response
   - Batch processing with checkpoints and restartability

2. **Human Interaction Requirements**
   - Approval workflows requiring human decisions
   - Document review and processing workflows
   - Manual validation or intervention steps
   - User task management and assignment

3. **SLA and Timer-Based Logic**
   - Processes with timeout handling and escalation
   - SLA monitoring and deadline management
   - Reminder and notification scheduling
   - Time-based business rule enforcement

4. **Complex Orchestration Patterns**
   - Multi-step workflows with compensation logic
   - Saga patterns with distributed transactions
   - Long-running business processes (hours/days/weeks)
   - Workflow versioning and migration requirements

5. **Error Handling and Retry Logic**
   - Complex retry strategies with exponential backoff
   - Circuit breaker patterns for external services
   - Dead letter queue management
   - Compensation and rollback scenarios

NOT suitable for Temporal (use Apache Camel instead):
- Simple request-response integrations
- Stateless data transformations
- Real-time message routing
- Pure integration patterns without state
- Short-lived synchronous processes

For each process, analyze:
- Process flow and activities
- State management requirements
- Timing and scheduling needs
- Human interaction points
- Error handling complexity
- SLA requirements

Return a JSON object with this structure:
{{
  "temporal_candidates": [
    {{
      "process_name": "ProcessName",
      "reason": "specific reason why Temporal is needed",
      "temporal_patterns": ["long_running_state", "human_interaction", "sla_timers"],
      "sla": "24h",
      "requires_human_interaction": true,
      "has_long_running_state": true,
      "has_sla_timers": false,
      "complexity_score": 12,
      "workflow_type": "approval|batch|orchestration|saga",
      "estimated_duration": "hours|days|weeks",
      "state_persistence_needs": "intermediate checkpoints and rollback"
    }}
  ],
  "non_temporal_processes": [
    {{
      "process_name": "ProcessName",
      "reason": "stateless integration suitable for Camel",
      "recommended_approach": "Apache Camel routes"
    }}
  ],
  "temporal_requirements": {{
    "total_temporal_processes": 0,
    "temporal_complexity": "low|medium|high",
    "requires_temporal_cluster": false,
    "estimated_workflow_volume": "daily workflow execution estimate"
  }}
}}

Provide detailed analysis based on actual process characteristics and business requirements.
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "component_inventory": json.dumps(component_inventory, indent=2),
                "complexity_assessment": json.dumps(complexity_assessment, indent=2)
            })
            
            if isinstance(response, dict):
                return response
            else:
                logger.warning("LLM returned non-dict response, using fallback")
                return self._fallback_identification(state)
                
        except Exception as e:
            logger.error(f"LLM temporal identification failed: {str(e)}")
            return self._fallback_identification(state)
    
    def _fallback_identification(self, state: MigrationState) -> Dict[str, Any]:
        """Fallback identification when LLM is not available"""
        component_inventory = state["component_inventory"]
        complexity_assessment = state["complexity_assessment"]
        return self._analyze_temporal_requirements(component_inventory, complexity_assessment)
    
    def _analyze_temporal_requirements(self, component_inventory: Dict[str, Any],
                                     complexity_assessment: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze processes for Temporal workflow requirements"""
        processes = component_inventory.get("processes", [])
        temporal_candidates = []
        non_temporal_processes = []
        
        for process in processes:
            process_name = process.get("name", "unknown")
            
            # Check for Temporal indicators
            temporal_indicators = self._check_temporal_indicators(process)
            
            if temporal_indicators["requires_temporal"]:
                temporal_candidates.append({
                    "process_name": process_name,
                    "reason": temporal_indicators["reason"],
                    "sla": temporal_indicators.get("sla", "24h"),
                    "requires_human_interaction": temporal_indicators["human_interaction"],
                    "has_long_running_state": temporal_indicators["long_running"],
                    "has_sla_timers": temporal_indicators["sla_timers"]
                })
            else:
                non_temporal_processes.append(process_name)
        
        return {
            "temporal_candidates": temporal_candidates,
            "non_temporal_processes": non_temporal_processes
        }
    
    def _check_temporal_indicators(self, process: Dict[str, Any]) -> Dict[str, Any]:
        """Check if process requires Temporal workflow"""
        indicators = {
            "requires_temporal": False,
            "reason": "",
            "human_interaction": False,
            "long_running": False,
            "sla_timers": False,
            "sla": "24h"
        }
        
        process_name = process.get("name", "unknown").lower()
        process_type = process.get("type", "")
        
        # Check for human interaction keywords
        human_keywords = ["approval", "review", "manual", "user", "document", "upload"]
        if any(keyword in process_name for keyword in human_keywords):
            indicators["requires_temporal"] = True
            indicators["human_interaction"] = True
            indicators["reason"] = f"Requires human interaction based on process name: {process.get('name')}"
            indicators["sla"] = "48h"  # Longer SLA for human processes
        
        # Check for long-running state keywords
        long_running_keywords = ["wait", "delay", "timer", "schedule", "batch"]
        if any(keyword in process_name for keyword in long_running_keywords):
            indicators["requires_temporal"] = True
            indicators["long_running"] = True
            indicators["reason"] = f"Long-running stateful process: {process.get('name')}"
            indicators["sla"] = "24h"
        
        # Check for SLA/timer keywords
        sla_keywords = ["sla", "timeout", "escalate", "reminder", "deadline"]
        if any(keyword in process_name for keyword in sla_keywords):
            indicators["requires_temporal"] = True
            indicators["sla_timers"] = True
            indicators["reason"] = f"SLA-based timer logic: {process.get('name')}"
            indicators["sla"] = "4h"  # Shorter SLA for timeout processes
        
        # Conservative approach - only include clear cases
        # Pure integration workflows, stateless orchestration, and data transformation 
        # should use Camel routes instead
        integration_keywords = ["aggregat", "transform", "route", "fetch", "score", "validat"]
        if any(keyword in process_name for keyword in integration_keywords) and not indicators["requires_temporal"]:
            # This is likely a pure integration process - keep non-Temporal
            pass
        
        return indicators


def temporal_usage_identifier_agent(state: MigrationState) -> MigrationState:
    """Agent function for identifying Temporal candidates"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    identifier = TemporalUsageIdentifierAgent(llm)
    return identifier.identify_temporal_candidates(state)