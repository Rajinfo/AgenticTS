"""
Agent 2: Complexity Assessor  
Pure LLM-based analysis of TIBCO processes and complexity scoring
"""

import json
import logging
from typing import Dict, Any
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

COMPLEXITY_ASSESSOR_PROMPT = """
You are an expert in assessing TIBCO BusinessWorks complexity for migration planning.

**CONTEXT FROM PREVIOUS ANALYSIS:**
{component_inventory}

**TASK:**
Analyze each business process and assign complexity scores to determine the appropriate migration strategy.

**COMPLEXITY SCORING CRITERIA (1-5 scale):**

1. **Flow Complexity:**
   - 1: Simple linear flow (Start → Activity → End)
   - 2: Basic branching with if/else conditions
   - 3: Parallel processing with BPEL links
   - 4: Complex orchestration with multiple parallel paths
   - 5: Advanced workflow patterns with compensation logic

2. **Integration Complexity:**
   - 1: Single external service call
   - 2: Multiple sequential service calls
   - 3: Parallel external service calls
   - 4: Complex service orchestration with error handling
   - 5: Advanced integration patterns with circuit breakers

3. **Data Transformation Complexity:**
   - 1: Simple pass-through or basic field mapping
   - 2: Basic XSLT transformations
   - 3: Complex data aggregation and mapping
   - 4: Multiple transformation stages with validation
   - 5: Advanced transformation with custom logic

**ANALYSIS PROCESS:**
For each process identified in the inventory:

1. Examine the process structure and activities from file contents
2. Count external service calls and their patterns
3. Analyze data transformation requirements
4. Look for BPEL patterns like parallel flows, fault handlers, compensation
5. Assign scores for each complexity dimension based on actual TIBCO code
6. Calculate total complexity score
7. Recommend migration approach

**MIGRATION APPROACH MATRIX:**
- Score 3-6: Direct port to Spring Boot REST controllers
- Score 7-10: Spring Boot + Apache Camel with basic EIPs
- Score 11-13: Advanced Camel EIPs with complex patterns
- Score 14-15: Consider Temporal Workflow + Spring Boot + Camel

**CRITICAL REQUIREMENTS:**
- Analyze ACTUAL process structures, not just file names
- Look for real BPEL patterns in file contents
- Consider actual integration complexity from service calls
- Base scores on concrete evidence from TIBCO files
- Provide specific justifications for each score

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "process_assessments": [
    {{
      "process_name": "process_name",
      "complexity_scores": {{
        "flow_complexity": 3,
        "integration_complexity": 2,
        "transformation_complexity": 4,
        "total_score": 9
      }},
      "migration_approach": "spring_boot_camel_basic",
      "recommended_technology": ["Spring Boot", "Apache Camel", "Jackson"],
      "complexity_justification": "Process has parallel flows but simple integrations",
      "migration_effort": "medium",
      "risk_factors": ["Complex data transformation", "Multiple external services"]
    }}
  ],
  "overall_assessment": {{
    "total_processes": 5,
    "complexity_distribution": {{
      "simple": 2,
      "medium": 2,
      "complex": 1
    }},
    "recommended_stack": ["Spring Boot", "Apache Camel"],
    "temporal_required": false,
    "estimated_effort_weeks": 8,
    "total_complexity_score": 45
  }}
}}

Analyze the complexity of each process based on actual TIBCO content:
"""


class ComplexityAssessorAgent:
    """Agent responsible for pure LLM-based complexity assessment"""
    
    def __init__(self, llm=None):
        self.llm = llm or get_llm_instance(CONFIG)
        self.parser = JsonOutputParser()
    
    def assess_complexity(self, state: MigrationState) -> MigrationState:
        """
        Analyze complexity of each TIBCO process using LLM intelligence
        """
        logger.info("Starting pure LLM-based complexity assessment")
        
        try:
            component_inventory = state.get("component_inventory", {})
            
            if not self.llm:
                logger.warning("No LLM available, using fallback assessment")
                return self._fallback_assessment(state)
            
            # Create prompt template
            prompt = PromptTemplate(
                input_variables=["component_inventory"],
                template=COMPLEXITY_ASSESSOR_PROMPT
            )
            
            # Get LLM analysis
            logger.info("Sending component inventory to LLM for complexity analysis...")
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "component_inventory": json.dumps(component_inventory, indent=2, ensure_ascii=False)
            })
            
            # Use parsed response from LLM
            if isinstance(response, dict):
                complexity_assessment = response
            else:
                logger.warning("LLM returned non-dict response, parsing as text")
                complexity_assessment = self._parse_assessment_response(str(response))
            
            # Validate assessment
            complexity_assessment = self._validate_assessment(complexity_assessment)
            
            # Update state with assessment
            state["complexity_assessment"] = complexity_assessment
            state["current_step"] = "complexity_assessment"
            
            total_processes = complexity_assessment.get("overall_assessment", {}).get("total_processes", 0)
            total_score = complexity_assessment.get("overall_assessment", {}).get("total_complexity_score", 0)
            
            logger.info(f"LLM assessed complexity for {total_processes} processes with total score {total_score}")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM complexity assessment: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Complexity assessment failed: {str(e)}"]
            return self._fallback_assessment(state)
    
    def _parse_assessment_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response and extract complexity assessment"""
        try:
            # Clean response - remove markdown formatting if present
            response_content = response_content.strip()
            
            # Remove markdown code blocks if present
            if response_content.startswith("```json"):
                response_content = response_content[7:]
            if response_content.startswith("```"):
                response_content = response_content[3:]
            if response_content.endswith("```"):
                response_content = response_content[:-3]
            
            # Find JSON boundaries
            json_start = response_content.find('{')
            json_end = response_content.rfind('}') + 1
            
            if json_start >= 0 and json_end > json_start:
                json_str = response_content[json_start:json_end].strip()
                assessment = json.loads(json_str)
                
                logger.info("Successfully parsed LLM complexity assessment")
                return assessment
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return self._create_empty_assessment()
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return self._create_empty_assessment()
    
    def _validate_assessment(self, assessment: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and ensure assessment has required structure"""
        if not isinstance(assessment, dict):
            logger.warning("Invalid assessment format, creating empty assessment")
            return self._create_empty_assessment()
        
        # Ensure required keys exist
        if "process_assessments" not in assessment:
            assessment["process_assessments"] = []
        if "overall_assessment" not in assessment:
            assessment["overall_assessment"] = {}
        
        # Validate process assessments
        if not isinstance(assessment["process_assessments"], list):
            assessment["process_assessments"] = []
        
        # Ensure overall assessment has required fields
        overall = assessment["overall_assessment"]
        if "total_processes" not in overall:
            overall["total_processes"] = len(assessment["process_assessments"])
        if "complexity_distribution" not in overall:
            overall["complexity_distribution"] = {"simple": 0, "medium": 0, "complex": 0}
        if "recommended_stack" not in overall:
            overall["recommended_stack"] = ["Spring Boot", "Apache Camel"]
        if "temporal_required" not in overall:
            overall["temporal_required"] = False
        if "estimated_effort_weeks" not in overall:
            overall["estimated_effort_weeks"] = 2
        
        return assessment
    
    def _create_empty_assessment(self) -> Dict[str, Any]:
        """Create empty assessment structure"""
        return {
            "process_assessments": [],
            "overall_assessment": {
                "total_processes": 0,
                "complexity_distribution": {"simple": 0, "medium": 0, "complex": 0},
                "recommended_stack": ["Spring Boot", "Apache Camel"],
                "temporal_required": False,
                "estimated_effort_weeks": 2,
                "total_complexity_score": 0
            }
        }
    
    def _fallback_assessment(self, state: MigrationState) -> MigrationState:
        """Fallback assessment when LLM is not available"""
        logger.info("Using fallback complexity assessment")
        
        component_inventory = state.get("component_inventory", {})
        processes = component_inventory.get("processes", [])
        
        assessments = []
        for process in processes:
            # Simple scoring based on basic characteristics
            flow_complexity = 2 if process.get("type") == "main" else 1
            integration_complexity = min(len(process.get("external_calls", [])), 3)
            transformation_complexity = 2
            total_score = flow_complexity + integration_complexity + transformation_complexity
            
            # Determine migration approach
            if total_score >= 7:
                migration_approach = "spring_boot_camel_basic"
                recommended_tech = ["Spring Boot", "Apache Camel", "Jackson"]
            else:
                migration_approach = "spring_boot_direct"
                recommended_tech = ["Spring Boot", "Jackson"]
            
            assessments.append({
                "process_name": process.get("name", "unknown"),
                "complexity_scores": {
                    "flow_complexity": flow_complexity,
                    "integration_complexity": integration_complexity,
                    "transformation_complexity": transformation_complexity,
                    "total_score": total_score
                },
                "migration_approach": migration_approach,
                "recommended_technology": recommended_tech,
                "complexity_justification": f"Basic assessment - score: {total_score}",
                "migration_effort": "medium",
                "risk_factors": ["Standard migration risks"]
            })
        
        # Calculate distribution
        simple = sum(1 for a in assessments if a["complexity_scores"]["total_score"] < 7)
        medium = sum(1 for a in assessments if 7 <= a["complexity_scores"]["total_score"] < 11)
        complex = sum(1 for a in assessments if a["complexity_scores"]["total_score"] >= 11)
        
        complexity_assessment = {
            "process_assessments": assessments,
            "overall_assessment": {
                "total_processes": len(processes),
                "complexity_distribution": {"simple": simple, "medium": medium, "complex": complex},
                "recommended_stack": ["Spring Boot", "Apache Camel"],
                "temporal_required": any(a["complexity_scores"]["total_score"] >= 14 for a in assessments),
                "estimated_effort_weeks": max(len(processes) * 2, 2),
                "total_complexity_score": sum(a["complexity_scores"]["total_score"] for a in assessments)
            }
        }
        
        state["complexity_assessment"] = complexity_assessment
        state["current_step"] = "complexity_assessment"
        
        return state


def complexity_assessor_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based complexity assessment
    """
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    assessor = ComplexityAssessorAgent(llm)
    return assessor.assess_complexity(state)