"""
Agent 7: Controller Generator
Pure LLM-based generation of Spring Boot REST controllers from TIBCO service endpoints
"""

import json
import logging
from typing import Dict, Any, List
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

CONTROLLER_GENERATOR_PROMPT = """
You are an expert Spring Boot REST controller developer.

**CONTEXT FROM PREVIOUS STEPS:**
Component Inventory: {component_inventory}
BPEL Mapping: {bpel_mapping}
Data Models: {data_models}
Target Architecture: {target_architecture}

**TASK:**
Generate Spring Boot REST controllers based on TIBCO service endpoints.

**CONTROLLER GENERATION RULES:**

1. **Endpoint Mapping:**
   - TIBCO service descriptors → @RestController + @RequestMapping
   - HTTP methods and paths preserved exactly
   - Request/response models from generated data models

2. **Validation:**
   - Use @Valid for request body validation
   - Handle validation errors properly
   - Return appropriate HTTP status codes

3. **Error Handling:**
   - @ExceptionHandler for service exceptions
   - Consistent error response format
   - Proper HTTP status codes

4. **Service Integration:**
   - Inject service layer for business logic
   - Delegate processing to service layer
   - Handle service exceptions

5. **Documentation:**
   - OpenAPI annotations
   - JavaDoc for methods
   - Example requests/responses

**CRITICAL REQUIREMENTS:**
- Analyze actual component inventory for real service endpoints
- Use generated data models for request/response types
- Create appropriate REST endpoint mappings
- Generate complete, compilable controller classes
- Include proper error handling and validation
- Use best practices for Spring Boot controllers
- Include comprehensive documentation

**IDENTIFIED ENDPOINTS:**
{service_endpoints}

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "controllers": [
    {{
      "service_name": "ServiceName",
      "class_name": "ServiceNameController",
      "package": "com.projectname.controller",
      "file_path": "src/main/java/com/projectname/controller/ServiceNameController.java",
      "content": "complete controller implementation with all imports, annotations, and methods",
      "endpoints": [
        {{
          "path": "/api/v1/service",
          "method": "POST",
          "request_model": "RequestDTO",
          "response_model": "ResponseDTO"
        }}
      ],
      "dependencies": [
        "org.springframework.web.bind.annotation",
        "jakarta.validation",
        "com.projectname.service.ServiceNameService",
        "com.projectname.model"
      ]
    }}
  ]
}}

Generate complete REST controllers based on the TIBCO service endpoints:
"""


class ControllerGeneratorAgent:
    """Agent responsible for pure LLM-based REST controller generation"""
    
    def __init__(self, llm=None):
        self.llm = llm or get_llm_instance(CONFIG)
    
    def generate_controllers(self, state: MigrationState) -> MigrationState:
        """
        Generate Spring Boot REST controllers using LLM intelligence
        """
        logger.info("Starting pure LLM-based controller generation")
        
        try:
            # Get context from previous agents
            component_inventory = state.get("component_inventory", {})
            bpel_mapping = state.get("bpel_mapping", {})
            data_models = state.get("data_models", [])
            target_architecture = state.get("target_architecture", {})
            
            # Identify service endpoints from inventory
            service_endpoints = self._identify_service_endpoints(component_inventory)
            
            if not self.llm:
                logger.warning("No LLM available, using fallback controller generation")
                return self._fallback_controllers(state)
            
            # Format prompt with all context
            prompt = CONTROLLER_GENERATOR_PROMPT.format(
                component_inventory=json.dumps(component_inventory, indent=2, ensure_ascii=False),
                bpel_mapping=json.dumps(bpel_mapping, indent=2, ensure_ascii=False),
                data_models=json.dumps(data_models, indent=2, ensure_ascii=False),
                target_architecture=json.dumps(target_architecture, indent=2, ensure_ascii=False),
                service_endpoints=json.dumps(service_endpoints, indent=2, ensure_ascii=False)
            )
            
            # Get LLM analysis
            logger.info("Sending context to LLM for controller generation...")
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            controllers = self._parse_controllers_response(response.content)
            
            # Validate controllers
            controllers = self._validate_controllers(controllers, state.get("project_name", "unknown"))
            
            # Update state
            state["controllers"] = controllers
            state["current_step"] = "controller_generation"
            
            logger.info(f"LLM generated {len(controllers)} controllers")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM controller generation: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Controller generation failed: {str(e)}"]
            return self._fallback_controllers(state)
    
    def _identify_service_endpoints(self, component_inventory: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify service endpoints from component inventory"""
        endpoints = []
        processes = component_inventory.get("processes", [])
        
        for process in processes:
            if "REST" in process.get("entry_points", []):
                endpoints.append({
                    "service_name": process.get("name", "unknown"),
                    "process_type": process.get("type", "main"),
                    "entry_points": process.get("entry_points", []),
                    "external_calls": process.get("external_calls", [])
                })
        
        return endpoints
    
    def _parse_controllers_response(self, response_content: str) -> List[Dict[str, Any]]:
        """Parse LLM response and extract controllers"""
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
                parsed = json.loads(json_str)
                
                controllers = parsed.get("controllers", [])
                logger.info(f"Successfully parsed {len(controllers)} controllers from LLM response")
                return controllers
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return []
    
    def _validate_controllers(self, controllers: List[Dict[str, Any]], project_name: str) -> List[Dict[str, Any]]:
        """Validate and ensure controllers have required structure"""
        validated_controllers = []
        
        for controller in controllers:
            if not isinstance(controller, dict):
                logger.warning("Invalid controller format, skipping")
                continue
            
            # Ensure required fields
            if "service_name" not in controller:
                controller["service_name"] = "UnknownService"
            if "class_name" not in controller:
                controller["class_name"] = f"{controller['service_name']}Controller"
            if "package" not in controller:
                base_package = f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}"
                controller["package"] = f"{base_package}.controller"
            if "file_path" not in controller:
                package_path = controller["package"].replace(".", "/")
                controller["file_path"] = f"src/main/java/{package_path}/{controller['class_name']}.java"
            if "content" not in controller or not controller["content"]:
                controller["content"] = self._generate_fallback_controller(controller)
            if "endpoints" not in controller:
                controller["endpoints"] = []
            if "dependencies" not in controller:
                controller["dependencies"] = ["org.springframework.web.bind.annotation", "jakarta.validation"]
            
            validated_controllers.append(controller)
        
        return validated_controllers
    
    def _generate_fallback_controller(self, controller: Dict[str, Any]) -> str:
        """Generate fallback controller content if LLM didn't provide complete content"""
        class_name = controller.get("class_name", "GeneratedController")
        package = controller.get("package", "com.example.controller")
        service_name = controller.get("service_name", "Unknown")
        
        return f'''package {package};

import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;
import jakarta.validation.Valid;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * REST controller for {service_name}.
 * Generated by automated migration tool.
 */
@RestController
@RequestMapping("/api/v1")
public class {class_name} {{

    private static final Logger logger = LoggerFactory.getLogger({class_name}.class);

    /**
     * Main endpoint for {service_name}.
     */
    @PostMapping("/{service_name.lower()}")
    public ResponseEntity<String> process{service_name}(@Valid @RequestBody String request) {{
        logger.info("Processing {service_name} request");
        
        // TODO: Implement service logic
        return ResponseEntity.ok("Service processed successfully");
    }}
}}'''
    
    def _fallback_controllers(self, state: MigrationState) -> MigrationState:
        """Fallback controller generation when LLM is not available"""
        logger.info("Using fallback controller generation")
        
        component_inventory = state.get("component_inventory", {})
        project_name = state.get("project_name", "unknown")
        
        controllers = []
        service_endpoints = self._identify_service_endpoints(component_inventory)
        
        for endpoint in service_endpoints:
            service_name = endpoint.get("service_name", "UnknownService")
            class_name = f"{service_name}Controller"
            base_package = f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}"
            
            controllers.append({
                "service_name": service_name,
                "class_name": class_name,
                "package": f"{base_package}.controller",
                "file_path": f"src/main/java/{base_package.replace('.', '/')}/controller/{class_name}.java",
                "content": self._generate_fallback_controller({
                    "class_name": class_name,
                    "package": f"{base_package}.controller",
                    "service_name": service_name
                }),
                "endpoints": [{
                    "path": f"/api/v1/{service_name.lower()}",
                    "method": "POST",
                    "request_model": "String",
                    "response_model": "String"
                }],
                "dependencies": ["org.springframework.web.bind.annotation", "jakarta.validation"]
            })
        
        state["controllers"] = controllers
        state["current_step"] = "controller_generation"
        
        return state


def controller_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow - Pure LLM-based controller generation"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = ControllerGeneratorAgent(llm)
    return generator.generate_controllers(state)