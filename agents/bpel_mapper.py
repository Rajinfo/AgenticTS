"""
Agent 3: BPEL Pattern Mapper
Pure LLM-based mapping of TIBCO BPEL patterns to Spring Boot + Apache Camel equivalents
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

BPEL_MAPPER_PROMPT = """
You are an expert in BPEL patterns and Enterprise Integration Patterns (EIP).

**CONTEXT FROM PREVIOUS STEPS:**
Component Inventory: {component_inventory}
Complexity Assessment: {complexity_assessment}

**TASK:**
Create detailed mapping from TIBCO BPEL activities to Spring Boot + Apache Camel equivalents.

**BPEL ACTIVITY ANALYSIS:**
For each .bwp file, identify and map:

1. **Entry Points:**
   - `<bpws:pick>` → REST endpoint mapping
   - `<bpws:onMessage>` → Message listener mapping
   - `<tibex:receiveEvent>` → Event listener mapping

2. **Orchestration Patterns:**
   - `<bpws:flow>` + `<bpws:links>` → Camel multicast patterns
   - `<bpws:sequence>` → Camel pipeline patterns
   - `<bpws:if>` conditions → Camel choice/when patterns

3. **External Integrations:**
   - `<bpws:invoke>` → Camel HTTP/REST components
   - Partner links → External service configurations
   - Timeout configurations → Camel error handling

4. **Data Transformations:**
   - XSLT transformations → Java transformation logic
   - JSON render/parse → Jackson processors
   - Schema validations → Bean validation

5. **Error Handling:**
   - `<bpws:faultHandlers>` → Camel exception handling
   - Compensation logic → Camel compensation patterns
   - Timeout handling → Circuit breaker patterns

**ENTERPRISE INTEGRATION PATTERNS IDENTIFICATION:**
Identify these EIP patterns in the TIBCO processes:
- Scatter-Gather (parallel calls + aggregation)
- Content-Based Router (conditional routing)
- Message Translator (data transformation)
- Service Adapter (external service integration)
- Aggregator (response combination)
- Splitter (message splitting)
- Filter (message filtering)

**CRITICAL REQUIREMENTS:**
- Analyze ACTUAL process structures from the component inventory
- Look for real BPEL patterns in process definitions
- Consider actual integration complexity from service calls
- Base mappings on concrete evidence from TIBCO files
- Provide specific justifications for each mapping
- Generate accurate Camel component requirements
- Create meaningful EIP pattern identifications

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "process_mappings": [
    {{
      "process_name": "ProcessName",
      "tibco_patterns": [
        {{
          "bpel_element": "<bpws:pick>",
          "purpose": "REST service endpoint",
          "camel_equivalent": "@RestController + @PostMapping",
          "implementation_notes": "Convert to Spring Boot REST endpoint"
        }},
        {{
          "bpel_element": "<bpws:flow> + <bpws:links>",
          "purpose": "Parallel execution",
          "camel_equivalent": "multicast().parallelProcessing()",
          "implementation_notes": "Use Camel multicast with aggregation strategy"
        }}
      ],
      "eip_patterns": [
        {{
          "pattern_name": "Scatter-Gather",
          "tibco_implementation": "BPEL links with parallel execution",
          "camel_implementation": "multicast().parallelProcessing().aggregationStrategy()",
          "complexity": "medium"
        }}
      ],
      "data_transformations": [
        {{
          "type": "XSLT",
          "purpose": "Response aggregation",
          "input_schema": "Individual service responses",
          "output_schema": "Aggregated response",
          "camel_equivalent": "AggregationStrategy implementation"
        }}
      ],
      "external_integrations": [
        {{
          "partner_link": "service_name",
          "protocol": "REST",
          "endpoint": "http://host:port/path",
          "camel_equivalent": "to('http://host:port/path')",
          "authentication": "none"
        }}
      ]
    }}
  ],
  "global_patterns": {{
    "identified_eips": ["Scatter-Gather", "Service Adapter", "Message Translator"],
    "complexity_drivers": ["Parallel processing", "Multiple external services"],
    "camel_components_needed": ["camel-http", "camel-jackson", "camel-direct"],
    "spring_boot_features": ["Web", "Actuator", "Validation"]
  }}
}}

Analyze the BPEL patterns and create the mapping:
"""


class BPELMapperAgent:
    """Agent responsible for pure LLM-based mapping of BPEL patterns to Camel/Spring Boot"""
    
    def __init__(self, llm=None):
        self.llm = llm or get_llm_instance(CONFIG)
        self.parser = JsonOutputParser()
    
    def map_bpel_patterns(self, state: MigrationState) -> MigrationState:
        """
        Map TIBCO BPEL patterns to Spring Boot + Camel equivalents using LLM intelligence
        """
        logger.info("Starting pure LLM-based BPEL pattern mapping")
        
        try:
            # Get context from previous agents
            component_inventory = state.get("component_inventory", {})
            complexity_assessment = state.get("complexity_assessment", {})
            
            if not self.llm:
                logger.warning("No LLM available, using fallback mapping")
                return self._fallback_mapping(state)
            
            # Create prompt template
            prompt = PromptTemplate(
                input_variables=["component_inventory", "complexity_assessment"],
                template=BPEL_MAPPER_PROMPT
            )
            
            # Get LLM analysis
            logger.info("Sending component inventory to LLM for BPEL pattern mapping...")
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "component_inventory": json.dumps(component_inventory, indent=2, ensure_ascii=False),
                "complexity_assessment": json.dumps(complexity_assessment, indent=2, ensure_ascii=False)
            })
            
            # Use parsed response from LLM
            if isinstance(response, dict):
                bpel_mapping = response
            else:
                logger.warning("LLM returned non-dict response, parsing as text")
                bpel_mapping = self._parse_mapping_response(str(response))
            
            # Validate mapping
            bpel_mapping = self._validate_mapping(bpel_mapping)
            
            # Update state
            state["bpel_mapping"] = bpel_mapping
            state["current_step"] = "bpel_mapping"
            
            num_processes = len(bpel_mapping.get("process_mappings", []))
            num_patterns = len(bpel_mapping.get("global_patterns", {}).get("identified_eips", []))
            logger.info(f"LLM mapped {num_processes} processes with {num_patterns} EIP patterns")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM BPEL mapping: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"BPEL mapping failed: {str(e)}"]
            return self._fallback_mapping(state)
    
    def _parse_mapping_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response and extract BPEL mapping"""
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
                mapping = json.loads(json_str)
                
                logger.info("Successfully parsed LLM BPEL mapping")
                return mapping
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return self._create_empty_mapping()
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return self._create_empty_mapping()
    
    def _validate_mapping(self, mapping: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and ensure mapping has required structure"""
        if not isinstance(mapping, dict):
            logger.warning("Invalid mapping format, creating empty mapping")
            return self._create_empty_mapping()
        
        # Ensure required keys exist
        if "process_mappings" not in mapping:
            mapping["process_mappings"] = []
        if "global_patterns" not in mapping:
            mapping["global_patterns"] = {}
        
        # Validate process mappings
        if not isinstance(mapping["process_mappings"], list):
            mapping["process_mappings"] = []
        
        # Ensure global patterns has required fields
        global_patterns = mapping["global_patterns"]
        if "identified_eips" not in global_patterns:
            global_patterns["identified_eips"] = []
        if "complexity_drivers" not in global_patterns:
            global_patterns["complexity_drivers"] = []
        if "camel_components_needed" not in global_patterns:
            global_patterns["camel_components_needed"] = ["camel-spring-boot-starter"]
        if "spring_boot_features" not in global_patterns:
            global_patterns["spring_boot_features"] = ["Web"]
        
        return mapping
    
    def _create_empty_mapping(self) -> Dict[str, Any]:
        """Create empty mapping structure"""
        return {
            "process_mappings": [],
            "global_patterns": {
                "identified_eips": [],
                "complexity_drivers": [],
                "camel_components_needed": ["camel-spring-boot-starter"],
                "spring_boot_features": ["Web"]
            }
        }
    
    def _fallback_mapping(self, state: MigrationState) -> MigrationState:
        """Fallback mapping when LLM is not available"""
        logger.info("Using fallback BPEL pattern mapping")
        
        component_inventory = state.get("component_inventory", {})
        complexity_assessment = state.get("complexity_assessment", {})
        processes = component_inventory.get("processes", [])
        process_mappings = []
        
        for process in processes:
            mapping = self._create_process_mapping(process, component_inventory)
            process_mappings.append(mapping)
        
        # Identify global patterns
        global_patterns = self._identify_global_patterns(processes, component_inventory)
        
        mapping = {
            "process_mappings": process_mappings,
            "global_patterns": global_patterns
        }
        
        state["bpel_mapping"] = mapping
        state["current_step"] = "bpel_mapping"
        
        return state
    
    def _create_process_mapping(self, process: Dict[str, Any], 
                              component_inventory: Dict[str, Any]) -> Dict[str, Any]:
        """Create mapping for a single process"""
        process_name = process.get("name", "unknown")
        
        # Determine TIBCO patterns based on process characteristics
        tibco_patterns = self._identify_tibco_patterns(process)
        
        # Identify EIP patterns
        eip_patterns = self._identify_eip_patterns(process)
        
        # Identify data transformations
        data_transformations = self._identify_data_transformations(process, component_inventory)
        
        # Identify external integrations
        external_integrations = self._identify_external_integrations(process, component_inventory)
        
        return {
            "process_name": process_name,
            "tibco_patterns": tibco_patterns,
            "eip_patterns": eip_patterns,
            "data_transformations": data_transformations,
            "external_integrations": external_integrations
        }
    
    def _identify_tibco_patterns(self, process: Dict[str, Any]) -> list:
        """Identify TIBCO BPEL patterns in process"""
        patterns = []
        
        # Entry point pattern
        if "REST" in process.get("entry_points", []):
            patterns.append({
                "bpel_element": "<bpws:pick>",
                "purpose": "REST service endpoint",
                "camel_equivalent": "@RestController + @PostMapping",
                "implementation_notes": "Convert to Spring Boot REST endpoint"
            })
        
        # Parallel execution pattern
        if len(process.get("external_calls", [])) > 1:
            patterns.append({
                "bpel_element": "<bpws:flow> + <bpws:links>",
                "purpose": "Parallel execution",
                "camel_equivalent": "multicast().parallelProcessing()",
                "implementation_notes": "Use Camel multicast with aggregation strategy"
            })
        
        # Sequential pattern
        if len(process.get("calls", [])) > 0:
            patterns.append({
                "bpel_element": "<bpws:sequence>",
                "purpose": "Sequential sub-process calls",
                "camel_equivalent": "pipeline pattern",
                "implementation_notes": "Chain Camel routes sequentially"
            })
        
        # External service invocation
        if process.get("external_calls"):
            patterns.append({
                "bpel_element": "<bpws:invoke>",
                "purpose": "External service integration",
                "camel_equivalent": "HTTP/REST components",
                "implementation_notes": "Use Camel HTTP component with error handling"
            })
        
        return patterns
    
    def _identify_eip_patterns(self, process: Dict[str, Any]) -> list:
        """Identify Enterprise Integration Patterns"""
        patterns = []
        
        # Scatter-Gather pattern
        if len(process.get("external_calls", [])) > 1:
            patterns.append({
                "pattern_name": "Scatter-Gather",
                "tibco_implementation": "BPEL links with parallel execution",
                "camel_implementation": "multicast().parallelProcessing().aggregationStrategy()",
                "complexity": "medium"
            })
        
        # Service Adapter pattern
        if process.get("external_calls"):
            patterns.append({
                "pattern_name": "Service Adapter",
                "tibco_implementation": "Partner link invocation",
                "camel_implementation": "HTTP component with service configuration",
                "complexity": "low"
            })
        
        # Message Translator pattern (always present for data transformation)
        patterns.append({
            "pattern_name": "Message Translator",
            "tibco_implementation": "XSLT transformation",
            "camel_implementation": "Processor or Jackson transformation",
            "complexity": "low"
        })
        
        return patterns
    
    def _identify_data_transformations(self, process: Dict[str, Any], 
                                     component_inventory: Dict[str, Any]) -> list:
        """Identify data transformation requirements"""
        transformations = []
        
        # Get schemas used by this process
        schemas = component_inventory.get("schemas", [])
        process_schemas = [s for s in schemas if process.get("name") in s.get("used_by", [])]
        
        if len(process_schemas) > 1:
            transformations.append({
                "type": "XSLT",
                "purpose": "Data format transformation",
                "input_schema": "Multiple input formats",
                "output_schema": "Unified output format",
                "camel_equivalent": "Jackson processor with custom serialization"
            })
        
        # Response aggregation for processes with multiple external calls
        if len(process.get("external_calls", [])) > 1:
            transformations.append({
                "type": "XSLT",
                "purpose": "Response aggregation",
                "input_schema": "Individual service responses",
                "output_schema": "Aggregated response",
                "camel_equivalent": "AggregationStrategy implementation"
            })
        
        return transformations
    
    def _identify_external_integrations(self, process: Dict[str, Any], 
                                       component_inventory: Dict[str, Any]) -> list:
        """Identify external service integrations"""
        integrations = []
        
        # Get integration details
        all_integrations = component_inventory.get("integrations", [])
        
        for service_name in process.get("external_calls", []):
            # Find matching integration
            integration = next((i for i in all_integrations if i.get("name") == service_name), None)
            
            if integration:
                integrations.append({
                    "partner_link": service_name,
                    "protocol": integration.get("type", "REST"),
                    "endpoint": integration.get("endpoint", "http://host:port/path"),
                    "camel_equivalent": f"to('{integration.get('endpoint', 'http://host:port/path')}')",
                    "authentication": integration.get("authentication", "none")
                })
        
        return integrations
    
    def _identify_global_patterns(self, processes: list, 
                                 component_inventory: Dict[str, Any]) -> Dict[str, Any]:
        """Identify global patterns across all processes"""
        identified_eips = set()
        complexity_drivers = set()
        camel_components = set(["camel-spring-boot-starter"])
        spring_features = set(["Web"])
        
        for process in processes:
            # Collect EIP patterns
            if len(process.get("external_calls", [])) > 1:
                identified_eips.add("Scatter-Gather")
                complexity_drivers.add("Parallel processing")
                camel_components.add("camel-http")
            
            if process.get("external_calls"):
                identified_eips.add("Service Adapter")
                complexity_drivers.add("External service integration")
                camel_components.add("camel-http")
            
            identified_eips.add("Message Translator")
            camel_components.add("camel-jackson")
            
            # Add direct component for internal routing
            camel_components.add("camel-direct")
            
            # Spring Boot features
            if "REST" in process.get("entry_points", []):
                spring_features.add("Web")
                spring_features.add("Validation")
        
        # Always add actuator for monitoring
        spring_features.add("Actuator")
        
        return {
            "identified_eips": list(identified_eips),
            "complexity_drivers": list(complexity_drivers),
            "camel_components_needed": list(camel_components),
            "spring_boot_features": list(spring_features)
        }


def bpel_mapper_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based BPEL pattern mapping
    """
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    mapper = BPELMapperAgent(llm)
    return mapper.map_bpel_patterns(state)