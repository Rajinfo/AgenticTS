"""
Agent 1: Project Structure Analyzer
Pure LLM-based analysis of TIBCO BusinessWorks project files
"""

import json
import logging
from typing import Dict, Any, List
from migration_state import MigrationState
from config import get_llm_instance, CONFIG
import re

logger = logging.getLogger(__name__)

PROJECT_ANALYZER_PROMPT = """
You are an expert TIBCO BusinessWorks project analyzer. Your task is to analyze the provided TIBCO BW project files and create a comprehensive inventory.

**CONTEXT:**
Project Name: {project_name}
Files Provided: {file_list}

**ANALYSIS TASKS:**

1. **Module Structure Analysis:**
   - Identify all .module directories and their relationships
   - Map parent/child module dependencies
   - Document module purposes and boundaries

2. **Process Discovery:**
   - Catalog all .bwp files with their purposes
   - Identify main orchestration processes vs sub-processes
   - Map process call hierarchies and dependencies

3. **Data Schema Analysis:**
   - List all .xsd files and their purposes
   - Identify input/output schemas for each process
   - Document schema relationships and imports

4. **Integration Points:**
   - Catalog .json service descriptors
   - Identify .httpClientResource and .httpConnResource files
   - Map external service endpoints and protocols

5. **Configuration Analysis:**
   - Extract global variables from .substvar files
   - Document resource configurations
   - Identify environment-specific settings

**ACTUAL FILE CONTENTS:**
{file_contents}

**OUTPUT FORMAT:**
Return ONLY a valid JSON object with the following structure (no markdown, no explanation):
{{
  "modules": [
    {{
      "name": "module_name",
      "type": "business_logic|application|parent",
      "dependencies": ["dep1", "dep2"],
      "processes": ["process1.bwp", "process2.bwp"],
      "schemas": ["schema1.xsd", "schema2.xsd"]
    }}
  ],
  "processes": [
    {{
      "name": "process_name",
      "file": "path/to/process.bwp",
      "type": "main|sub|utility",
      "entry_points": ["REST", "message", "timer"],
      "external_calls": ["service1", "service2"],
      "called_by": ["parent_process"],
      "calls": ["sub_process1", "sub_process2"]
    }}
  ],
  "schemas": [
    {{
      "name": "schema_name",
      "file": "path/to/schema.xsd",
      "purpose": "input|output|transformation",
      "used_by": ["process1", "process2"],
      "elements": ["element1", "element2"]
    }}
  ],
  "integrations": [
    {{
      "name": "integration_name",
      "type": "REST|HTTP|SOAP",
      "endpoint": "http://example.com/api",
      "used_by": ["process1"],
      "authentication": "none|basic|oauth"
    }}
  ],
  "configurations": [
    {{
      "name": "config_name",
      "type": "global_variable|resource|environment",
      "value": "default_value",
      "environment_specific": true
    }}
  ]
}}

**CRITICAL REQUIREMENTS:**
- Analyze the ACTUAL file contents, not just file names
- Be thorough in identifying dependencies and relationships
- Extract real configuration values from substvar files
- Identify actual endpoints from connection resources
- Map real process flows from BWP content
- Return ONLY valid JSON - no explanations or markdown formatting

Analyze the provided files and return the complete inventory as valid JSON:
"""


class ProjectAnalyzerAgent:
    """Agent responsible for pure LLM-based TIBCO project structure analysis"""
    
    def __init__(self):
        self.llm = get_llm_instance(CONFIG)
    
    def analyze_project_structure(self, state: MigrationState) -> MigrationState:
        """
        Analyze TIBCO project files using LLM intelligence
        """
        logger.info("Starting pure LLM-based project structure analysis")
        
        try:
            tibco_files = state.get("tibco_files", [])
            project_name = state.get("project_name", "unknown")
            
            if not self.llm:
                logger.warning("No LLM available, using fallback analysis")
                return self._fallback_analysis(state)
            
            # Prepare comprehensive file information for LLM
            file_list = []
            file_contents = {}
            
            for file_info in tibco_files:
                file_entry = {
                    "name": file_info.get("name", ""),
                    "type": file_info.get("type", ""),
                    "path": file_info.get("path", ""),
                    "size": file_info.get("size", 0)
                }
                file_list.append(file_entry)
                
                # Include actual content for deep analysis
                content = file_info.get("content", "")
                if content and len(content.strip()) > 0:
                    # Truncate very long content but preserve structure
                    if len(content) > 8000:
                        content = content[:8000] + "\n... (content truncated for analysis)"
                    file_contents[file_info.get("name", "")] = content
            
            # Format prompt with actual project data
            prompt = PROJECT_ANALYZER_PROMPT.format(
                project_name=project_name,
                file_list=json.dumps(file_list, indent=2),
                file_contents=json.dumps(file_contents, indent=2, ensure_ascii=False)
            )
            
            # Get LLM analysis
            logger.info(f"Sending {len(tibco_files)} files to LLM for comprehensive analysis...")
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            component_inventory = self._parse_llm_response(response.content)
            
            # Validate and enhance inventory
            component_inventory = self._validate_inventory(component_inventory)
            
            # Update state with inventory
            state["component_inventory"] = component_inventory
            state["current_step"] = "project_analysis"
            
            modules_count = len(component_inventory.get("modules", []))
            processes_count = len(component_inventory.get("processes", []))
            schemas_count = len(component_inventory.get("schemas", []))
            integrations_count = len(component_inventory.get("integrations", []))
            
            logger.info(f"LLM analysis completed: {modules_count} modules, {processes_count} processes, "
                       f"{schemas_count} schemas, {integrations_count} integrations")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM project analysis: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Project analysis failed: {str(e)}"]
            return self._fallback_analysis(state)
    
    def _parse_llm_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response and extract JSON inventory"""
        try:
            # Remove code block markers if present
            response_content = response_content.strip()
            response_content = re.sub(r"^```[a-zA-Z]*\\n?|```$", "", response_content, flags=re.MULTILINE).strip()

            # Try to extract the first JSON object
            match = re.search(r'({[\s\S]*})', response_content)
            if match:
                json_str = match.group(1)
                try:
                    inventory = json.loads(json_str)
                    logger.info("Successfully parsed LLM response as JSON (regex extract)")
                    return inventory
                except Exception as e:
                    print(f"JSON failed to parse: {json_str}")
                    logger.warning(f"Regex-extracted JSON failed to parse: {e}")
            # Fallback: try to parse the whole response
            try:
                inventory = json.loads(response_content)
                logger.info("Successfully parsed LLM response as JSON (full parse)")
                return inventory
            except Exception as e:
                logger.warning(f"Full response JSON parse failed: {e}")

            logger.warning("No valid JSON found in LLM response")
            return self._create_empty_inventory()
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return self._create_empty_inventory()
    
    def _validate_inventory(self, inventory: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and ensure inventory has required structure"""
        required_keys = ["modules", "processes", "schemas", "integrations", "configurations"]
        
        for key in required_keys:
            if key not in inventory:
                inventory[key] = []
                logger.warning(f"Missing '{key}' in inventory, adding empty list")
        
        # Ensure each list contains valid dictionaries
        for key in required_keys:
            if not isinstance(inventory[key], list):
                logger.warning(f"Invalid type for '{key}', converting to list")
                inventory[key] = []
        
        return inventory
    
    def _create_empty_inventory(self) -> Dict[str, Any]:
        """Create empty inventory structure"""
        return {
            "modules": [],
            "processes": [],
            "schemas": [],
            "integrations": [],
            "configurations": []
        }
    
    def _fallback_analysis(self, state: MigrationState) -> MigrationState:
        """Fallback analysis when LLM is not available"""
        logger.info("Using fallback analysis method")
        
        tibco_files = state.get("tibco_files", [])
        inventory = self._create_empty_inventory()
        
        # Simple file-based analysis
        processes = []
        schemas = []
        integrations = []
        configurations = []
        
        for file_info in tibco_files:
            file_type = file_info.get("type", "")
            file_name = file_info.get("name", "")
            file_path = file_info.get("path", "")
            
            if file_type == "process":
                processes.append({
                    "name": file_name.replace(".bwp", ""),
                    "file": file_path,
                    "type": "main",
                    "entry_points": ["REST"],
                    "external_calls": [],
                    "called_by": [],
                    "calls": []
                })
            elif file_type == "schema":
                schemas.append({
                    "name": file_name.replace(".xsd", ""),
                    "file": file_path,
                    "purpose": "data_model",
                    "used_by": [],
                    "elements": []
                })
            elif file_type in ["connection", "resource"]:
                integrations.append({
                    "name": file_name.split(".")[0],
                    "type": "HTTP",
                    "endpoint": "http://external-service",
                    "used_by": [],
                    "authentication": "none"
                })
            elif file_type == "substitution_variables":
                configurations.append({
                    "name": file_name.replace(".substvar", ""),
                    "type": "global_variable",
                    "value": "default_value",
                    "environment_specific": True
                })
        
        inventory["processes"] = processes
        inventory["schemas"] = schemas
        inventory["integrations"] = integrations
        inventory["configurations"] = configurations
        
        # Add a default module if processes exist
        if processes:
            inventory["modules"] = [{
                "name": "MainModule",
                "type": "business_logic",
                "dependencies": [],
                "processes": [p["name"] for p in processes],
                "schemas": [s["name"] for s in schemas]
            }]
        
        state["component_inventory"] = inventory
        state["current_step"] = "project_analysis"
        
        return state


def project_analyzer_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based project analysis
    """
    analyzer = ProjectAnalyzerAgent()
    return analyzer.analyze_project_structure(state)