"""
Agent 8: Camel Route Generator
Generates Apache Camel routes based on TIBCO business processes
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from migration_state import MigrationState

logger = logging.getLogger(__name__)

CAMEL_ROUTE_GENERATOR_PROMPT = """
You are an expert Apache Camel route developer specializing in Enterprise Integration Patterns.

**CONTEXT FROM PREVIOUS STEPS:**
Component Inventory: {component_inventory}
BPEL Mapping: {bpel_mapping}
Complexity Assessment: {complexity_assessment}
Controllers: {controllers}

**TASK:**
Generate Apache Camel routes based on TIBCO business processes.

**ROUTE GENERATION RULES:**

1. **Process Mapping:**
   - Each TIBCO .bwp file → Camel RouteBuilder class
   - BPEL flows → Camel route definitions
   - Parallel links → multicast().parallelProcessing()
   - Sequential flows → pipeline patterns

2. **Integration Patterns:**
   - Scatter-Gather → multicast + aggregationStrategy
   - Content Router → choice().when().otherwise()
   - Message Translator → processor or transform
   - Service Adapter → HTTP/REST components

3. **Error Handling:**
   - TIBCO fault handlers → onException handlers
   - Timeouts → Camel timeout configurations
   - Retry logic → redelivery policies

4. **External Integrations:**
   - Partner links → HTTP component configurations
   - Service calls → proper error handling
   - Authentication → header manipulation

Generate Camel routes for each identified TIBCO process:
"""


class CamelRouteGeneratorAgent:
    """Agent responsible for generating Apache Camel routes"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.prompt_template = PromptTemplate(
            input_variables=["component_inventory", "bpel_mapping", "complexity_assessment", "controllers"],
            template=CAMEL_ROUTE_GENERATOR_PROMPT
        )
    
    def generate_routes(self, state: MigrationState) -> MigrationState:
        """Generate Apache Camel routes"""
        logger.info("Starting Camel route generation")
        
        try:
            component_inventory = state["component_inventory"]
            bpel_mapping = state["bpel_mapping"]
            complexity_assessment = state["complexity_assessment"]
            controllers = state.get("controllers", [])  # Use empty list if controllers failed
            target_architecture = state["target_architecture"]
            
            if self.llm:
                prompt = self.prompt_template.format(
                    component_inventory=json.dumps(component_inventory, indent=2),
                    bpel_mapping=json.dumps(bpel_mapping, indent=2),
                    complexity_assessment=json.dumps(complexity_assessment, indent=2),
                    controllers=json.dumps(controllers, indent=2)
                )
                
                response = self.llm.invoke([{"role": "user", "content": prompt}])
                camel_routes = self._parse_routes_response(response.content)
                
                # If LLM parsing failed, fall back to template generation
                if not camel_routes:
                    logger.warning("LLM route generation failed or returned empty, using fallback")
                    camel_routes = self._generate_routes_from_analysis(
                        component_inventory, bpel_mapping, target_architecture, state["project_name"]
                    )
            else:
                camel_routes = self._generate_routes_from_analysis(
                    component_inventory, bpel_mapping, target_architecture, state["project_name"]
                )
            
            state["camel_routes"] = camel_routes
            state["current_step"] = "route_generation"
            
            logger.info(f"Generated {len(camel_routes)} Camel routes")
            
        except Exception as e:
            logger.error(f"Error in Camel route generation: {str(e)}")
            state["errors"].append(f"Camel route generation failed: {str(e)}")
        
        return state
    
    def _parse_routes_response(self, response: str) -> List[Dict[str, Any]]:
        """Parse LLM response to extract Camel routes"""
        try:
            # Try to extract JSON from response
            start = response.find('[')
            end = response.rfind(']') + 1
            if start != -1 and end != -1:
                json_str = response[start:end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            logger.warning("Failed to parse LLM response as JSON, using generated routes")
        
        return []
    
    def _generate_routes_from_analysis(self, component_inventory: Dict[str, Any],
                                     bpel_mapping: Dict[str, Any],
                                     target_architecture: Dict[str, Any],
                                     project_name: str) -> List[Dict[str, Any]]:
        """Generate Camel routes based on analysis"""
        
        base_package = target_architecture.get("package_structure", {}).get("base_package", f"com.{project_name.replace('-', '_')}")
        processes = component_inventory.get("processes", [])
        process_mappings = bpel_mapping.get("process_mappings", [])
        
        routes = []
        
        for process in processes:
            # Generate routes for main processes or any process with entry points
            if (process.get("type") == "main" or 
                process.get("entry_points") or 
                not process.get("called_by")):  # Process is main if not called by others
                route = self._generate_route_for_process(process, process_mappings, base_package)
                routes.append(route)
        
        # Generate integration routes for external services
        integrations = component_inventory.get("integrations", [])
        for integration in integrations:
            route = self._generate_integration_route(integration, base_package)
            routes.append(route)
        
        return routes
    
    def _generate_route_for_process(self, process: Dict[str, Any], 
                                  process_mappings: List[Dict[str, Any]],
                                  base_package: str) -> Dict[str, Any]:
        """Generate a Camel route for a specific process"""
        
        process_name = process.get("name", "Unknown")
        class_name = f"{self._to_class_name(process_name)}Route"
        route_id = f"{process_name.lower()}-route"
        
        # Find corresponding mapping
        mapping = next((m for m in process_mappings if m.get("process_name") == process_name), {})
        
        # Generate route content
        content = self._generate_route_content(process, mapping, base_package, class_name, route_id)
        
        return {
            "process_name": process_name,
            "class_name": class_name,
            "package": f"{base_package}.route",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/route/{class_name}.java",
            "content": content,
            "route_id": route_id,
            "entry_point": f"direct:{process_name.lower()}",
            "integration_patterns": mapping.get("eip_patterns", []),
            "external_calls": process.get("external_calls", []),
            "dependencies": [
                "org.apache.camel.builder.RouteBuilder",
                f"{base_package}.processor"
            ]
        }
    
    def _generate_route_content(self, process: Dict[str, Any], mapping: Dict[str, Any],
                              base_package: str, class_name: str, route_id: str) -> str:
        """Generate the Java content for a Camel route"""
        
        process_name = process.get("name", "Unknown")
        external_calls = process.get("external_calls", [])
        sub_calls = process.get("calls", [])
        
        # Generate imports
        imports = [
            f"{base_package}.model.*",
            f"{base_package}.processor.*",
            "org.apache.camel.builder.RouteBuilder",
            "org.apache.camel.model.dataformat.JsonLibrary",
            "org.springframework.stereotype.Component",
            "org.springframework.beans.factory.annotation.Value"
        ]
        
        import_statements = "\n".join(f"import {imp};" for imp in imports)
        
        # Generate configuration properties
        config_properties = self._generate_config_properties(external_calls)
        
        # Generate route configuration
        route_config = self._generate_route_configuration(process, external_calls, sub_calls)
        
        return f'''package {base_package}.route;

{import_statements}

/**
 * Camel route for {process_name} processing.
 * Converted from TIBCO BusinessWorks process: {process_name}
 * 
 * Implements enterprise integration patterns for business process orchestration.
 */
@Component
public class {class_name} extends RouteBuilder {{
    
{config_properties}
    
    @Override
    public void configure() throws Exception {{
        
        // Global exception handling (converted from TIBCO fault handlers)
        onException(Exception.class)
            .handled(true)
            .log("Error in {process_name}: ${{exception.message}}")
            .setHeader("CamelHttpResponseCode", constant(500))
            .setBody(simple("Error processing {process_name}: ${{exception.message}}"))
            .to("log:error");
        
        // Main route (converted from TIBCO main process flow)
        from("direct:{process_name.lower()}")
            .routeId("{route_id}")
            .log("Starting {process_name} processing for: ${{body}}")
            
            // Request validation (if needed)
            .process(new RequestValidationProcessor())
            
{route_config}
            
            .log("{process_name} processing completed: ${{body}}")
            .end();
            
{self._generate_sub_routes(external_calls, sub_calls)}
    }}
}}'''
    
    def _generate_config_properties(self, external_calls: List[str]) -> str:
        """Generate configuration properties for external services"""
        if not external_calls:
            return ""
        
        properties = []
        for service in external_calls:
            properties.extend([
                f'    @Value("${{integration.services.{service}.host:localhost}}")',
                f'    private String {service}Host;',
                f'    ',
                f'    @Value("${{integration.services.{service}.port:8080}}")',
                f'    private int {service}Port;',
                f'    ',
                f'    @Value("${{integration.services.{service}.path:/api}}")',
                f'    private String {service}Path;',
                f'    '
            ])
        
        return "\n".join(properties)
    
    def _generate_route_configuration(self, process: Dict[str, Any], 
                                    external_calls: List[str], 
                                    sub_calls: List[str]) -> str:
        """Generate the main route configuration logic"""
        
        config_lines = []
        
        if len(external_calls) > 1:
            # Parallel processing pattern (Scatter-Gather)
            config_lines.extend([
                "            // Parallel processing (converted from BPEL parallel links)",
                "            .multicast()",
                "            .parallelProcessing()",
                "            .aggregationStrategy(new ResponseAggregationProcessor())"
            ])
            
            # Add external service calls
            service_calls = [f'"direct:{service.lower()}"' for service in external_calls]
            config_lines.append(f"            .to({', '.join(service_calls)})")
            
        elif len(external_calls) == 1:
            # Single external call
            service = external_calls[0]
            config_lines.extend([
                f"            // External service call to {service}",
                f"            .to(\"direct:{service.lower()}\")"
            ])
        
        if sub_calls:
            # Sequential sub-process calls
            config_lines.extend([
                "            // Sequential sub-process calls",
                "            .pipeline()"
            ])
            for sub_call in sub_calls:
                config_lines.append(f"            .to(\"direct:{sub_call.lower()}\")")
        
        if not config_lines:
            config_lines = ["            // Simple pass-through processing"]
        
        return "\n".join(config_lines)
    
    def _generate_sub_routes(self, external_calls: List[str], sub_calls: List[str]) -> str:
        """Generate sub-routes for external calls and sub-processes"""
        
        sub_routes = []
        
        # Generate external service routes
        for service in external_calls:
            sub_route = f'''        
        // External service integration route for {service}
        from("direct:{service.lower()}")
            .routeId("{service.lower()}-integration-route")
            .log("Calling {service} service: ${{body}}")
            
            // Data transformation (converted from TIBCO JSON render)
            .marshal().json(JsonLibrary.Jackson)
            
            // HTTP headers
            .setHeader("Content-Type", constant("application/json"))
            .setHeader("Accept", constant("application/json"))
            
            // External service call with dynamic URL
            .toD("http://" + {service}Host + ":" + {service}Port + {service}Path + "?httpMethod=POST&connectTimeout=5000&socketTimeout=10000")
            
            // Response processing (converted from TIBCO JSON parse)
            .unmarshal().json(JsonLibrary.Jackson)
            
            .onException(Exception.class)
                .handled(true)
                .log("{service} service error: ${{exception.message}}")
                .setBody().constant("{{\\"error\\": \\"{service} service unavailable\\"}}")
            .end();'''
            
            sub_routes.append(sub_route)
        
        # Generate sub-process routes
        for sub_call in sub_calls:
            sub_route = f'''
        
        // Sub-process route for {sub_call}
        from("direct:{sub_call.lower()}")
            .routeId("{sub_call.lower()}-route")
            .log("Processing {sub_call}: ${{body}}")
            .process(new {self._to_class_name(sub_call)}Processor())
            .log("{sub_call} processing completed");'''
            
            sub_routes.append(sub_route)
        
        return "\n".join(sub_routes)
    
    def _generate_integration_route(self, integration: Dict[str, Any], base_package: str) -> Dict[str, Any]:
        """Generate a route for external service integration"""
        
        service_name = integration.get("name", "unknown")
        class_name = f"{self._to_class_name(service_name)}IntegrationRoute"
        
        content = f'''package {base_package}.route;

import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Integration route for {service_name} service.
 * Handles external service communication with error handling and timeouts.
 */
@Component
public class {class_name} extends RouteBuilder {{
    
    @Value("${{integration.services.{service_name}.host:localhost}}")
    private String serviceHost;
    
    @Value("${{integration.services.{service_name}.port:8080}}")
    private int servicePort;
    
    @Value("${{integration.services.{service_name}.path:/api}}")
    private String servicePath;
    
    @Override
    public void configure() throws Exception {{
        
        from("direct:{service_name}-client")
            .routeId("{service_name}-client-route")
            .log("Calling {service_name} service: ${{body}}")
            
            // Prepare request
            .marshal().json(JsonLibrary.Jackson)
            .setHeader("Content-Type", constant("application/json"))
            
            // Make HTTP call
            .toD("http://" + serviceHost + ":" + servicePort + servicePath + "?httpMethod=POST")
            
            // Process response
            .unmarshal().json(JsonLibrary.Jackson)
            .log("{service_name} service response received")
            
            .onException(Exception.class)
                .handled(true)
                .log("Error calling {service_name}: ${{exception.message}}")
                .setBody().constant("{{\\"error\\": \\"{service_name} service error\\"}}")
            .end();
    }}
}}'''
        
        return {
            "process_name": f"{service_name}Integration",
            "class_name": class_name,
            "package": f"{base_package}.route",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/route/{class_name}.java",
            "content": content,
            "route_id": f"{service_name}-client-route",
            "entry_point": f"direct:{service_name}-client",
            "integration_patterns": ["Service Adapter"],
            "external_calls": [service_name],
            "dependencies": ["org.apache.camel.builder.RouteBuilder"]
        }
    
    def _to_class_name(self, name: str) -> str:
        """Convert name to Java class name"""
        words = name.replace("_", " ").replace("-", " ").split()
        return "".join(word.capitalize() for word in words if word)


def camel_route_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = CamelRouteGeneratorAgent(llm)
    return generator.generate_routes(state)