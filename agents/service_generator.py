"""
Agent 9: Service Layer Generator
Generates Spring Boot service layer classes that bridge controllers and Camel routes
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class ServiceGeneratorAgent:
    """Agent responsible for generating service layer classes"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def generate_services(self, state: MigrationState) -> MigrationState:
        """Generate Spring Boot service layer classes using LLM"""
        logger.info("Starting LLM-based service layer generation")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback generation")
                services = self._fallback_generation(state)
            else:
                services = self._llm_generate_services(state)
            
            state["services"] = services
            state["current_step"] = "service_generation"
            
            logger.info(f"Generated {len(services)} service classes")
            
        except Exception as e:
            logger.error(f"Error in service generation: {str(e)}")
            state["errors"].append(f"Service generation failed: {str(e)}")
        
        return state
    
    def _llm_generate_services(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Generate services using LLM"""
        controllers = state.get("controllers", [])  # Use empty list if controllers failed
        camel_routes = state.get("camel_routes", [])  # Use empty list if camel_routes failed
        data_models = state["data_models"]
        target_architecture = state["target_architecture"]
        
        prompt = PromptTemplate(
            input_variables=["controllers", "camel_routes", "data_models", "target_architecture", "project_name"],
            template="""
You are a Spring Boot expert generating service layer classes for a TIBCO to Spring Boot migration.

Project Context:
- Project Name: {project_name}
- Target Architecture: {target_architecture}
- Controllers: {controllers}
- Camel Routes: {camel_routes}
- Data Models: {data_models}

Generate Spring Boot service layer classes that:
1. Bridge REST controllers with Apache Camel routes
2. Implement proper business logic layer patterns
3. Use dependency injection with ProducerTemplate for Camel integration
4. Include proper validation and error handling
5. Follow Spring Boot best practices

For each controller, generate:
- Service interface with business methods
- Service implementation with Camel integration
- Proper exception handling
- Input/output validation
- Comprehensive JavaDoc documentation

Return a JSON array of service objects with this structure:
{{
  "service_name": "string",
  "interface_class": "string", 
  "implementation_class": "string",
  "package": "string",
  "interface_path": "string",
  "implementation_path": "string", 
  "interface_content": "string",
  "implementation_content": "string",
  "methods": [
    {{
      "name": "string",
      "input": "string", 
      "output": "string",
      "camel_route": "string"
    }}
  ],
  "dependencies": ["string"]
}}

Generate production-ready, enterprise-quality Spring Boot service code.
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "controllers": json.dumps(controllers, indent=2),
                "camel_routes": json.dumps(camel_routes, indent=2),
                "data_models": json.dumps(data_models, indent=2),
                "target_architecture": json.dumps(target_architecture, indent=2),
                "project_name": state["project_name"]
            })
            
            if isinstance(response, list):
                return response
            else:
                logger.warning("LLM returned non-list response, using fallback")
                return self._fallback_generation(state)
                
        except Exception as e:
            logger.error(f"LLM service generation failed: {str(e)}")
            return self._fallback_generation(state)
    
    def _fallback_generation(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Fallback generation when LLM is not available"""
        controllers = state.get("controllers", [])  # Use empty list if controllers failed
        camel_routes = state.get("camel_routes", [])  # Use empty list if camel_routes failed
        target_architecture = state["target_architecture"]
        project_name = state["project_name"]
        
        base_package = target_architecture.get("package_structure", {}).get("base_package", f"com.{project_name.replace('-', '_')}")
        services = []
        
        # If no controllers are available, generate basic services from component inventory  
        if not controllers:
            # Generate basic services from component inventory
            component_inventory = state.get("component_inventory", {})
            processes = component_inventory.get("processes", [])
            for process in processes:
                service_name = process.get("name", "Unknown")
                service = self._generate_basic_service(service_name, base_package)
                services.append(service)
        else:
            for controller in controllers:
                service_name = controller.get("service_name", "Unknown")
                service = self._generate_service_for_controller(controller, base_package, camel_routes)
                services.append(service)
        
        return services
    
    def _generate_basic_service(self, service_name: str, base_package: str) -> Dict[str, Any]:
        """Generate a basic service when controllers are not available"""
        class_name = f"{self._to_class_name(service_name)}Service"
        impl_class_name = f"{class_name}Impl"
        
        # Generate basic interface content
        interface_content = f'''package {base_package}.service;

import {base_package}.model.*;

/**
 * Service interface for {service_name} operations.
 * Generated from TIBCO BusinessWorks process.
 */
public interface {class_name} {{
    
    /**
     * Process {service_name.lower()} request.
     * 
     * @param request The request data
     * @return Processing result
     */
    Object process{self._to_class_name(service_name)}(Object request);
}}'''
        
        # Generate basic implementation content  
        impl_content = f'''package {base_package}.service.impl;

import {base_package}.model.*;
import {base_package}.service.{class_name};
import org.springframework.stereotype.Service;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Implementation of {class_name}.
 * Generated from TIBCO BusinessWorks process.
 */
@Service
public class {impl_class_name} implements {class_name} {{
    
    private static final Logger logger = LoggerFactory.getLogger({impl_class_name}.class);
    
    @Override
    public Object process{self._to_class_name(service_name)}(Object request) {{
        logger.info("Processing {service_name} request: {{}}", request);
        
        // TODO: Implement business logic
        // This is a placeholder implementation
        
        return request; // Return input as output for now
    }}
}}'''
        
        return {
            "service_name": service_name,
            "interface_class": class_name,
            "implementation_class": impl_class_name,
            "package": f"{base_package}.service",
            "interface_path": f"src/main/java/{base_package.replace('.', '/')}/service/{class_name}.java",
            "implementation_path": f"src/main/java/{base_package.replace('.', '/')}/service/impl/{impl_class_name}.java",
            "interface_content": interface_content,
            "implementation_content": impl_content,
            "methods": [
                {
                    "name": f"process{self._to_class_name(service_name)}",
                    "input": "Object",
                    "output": "Object"
                }
            ],
            "dependencies": []
        }
    
    def _generate_service_for_controller(self, controller: Dict[str, Any], 
                                       base_package: str,
                                       camel_routes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate service interface and implementation for a controller"""
        
        service_name = controller.get("service_name", "Unknown")
        class_name = f"{self._to_class_name(service_name)}Service"
        impl_class_name = f"{class_name}Impl"
        
        # Find corresponding Camel route
        route = next((r for r in camel_routes if r.get("process_name") == service_name), {})
        camel_endpoint = route.get("entry_point", f"direct:{service_name.lower()}")
        
        # Generate interface content
        interface_content = self._generate_service_interface(service_name, class_name, base_package)
        
        # Generate implementation content
        impl_content = self._generate_service_implementation(
            service_name, class_name, impl_class_name, base_package, camel_endpoint
        )
        
        return {
            "service_name": service_name,
            "interface_class": class_name,
            "implementation_class": impl_class_name,
            "package": f"{base_package}.service",
            "interface_path": f"src/main/java/{base_package.replace('.', '/')}/service/{class_name}.java",
            "implementation_path": f"src/main/java/{base_package.replace('.', '/')}/service/impl/{impl_class_name}.java",
            "interface_content": interface_content,
            "implementation_content": impl_content,
            "methods": [
                {
                    "name": self._generate_method_name(service_name),
                    "input": f"{self._to_class_name(service_name)}Request",
                    "output": f"{self._to_class_name(service_name)}Response",
                    "camel_route": camel_endpoint
                }
            ],
            "dependencies": [
                "org.apache.camel.ProducerTemplate",
                f"{base_package}.model"
            ]
        }
    
    def _generate_service_interface(self, service_name: str, class_name: str, base_package: str) -> str:
        """Generate service interface"""
        
        method_name = self._generate_method_name(service_name)
        request_type = f"{self._to_class_name(service_name)}Request"
        response_type = f"{self._to_class_name(service_name)}Response"
        exception_type = f"{self._to_class_name(service_name)}Exception"
        
        return f'''package {base_package}.service;

import {base_package}.model.*;

/**
 * Service interface for {service_name} operations.
 * Provides business logic for {service_name.lower()} processing.
 * 
 * Converted from TIBCO BusinessWorks process to Spring Boot service layer.
 */
public interface {class_name} {{
    
    /**
     * Process {service_name.lower()} request with business logic.
     * 
     * @param request The {request_type} containing input data
     * @return {response_type} containing processing results
     * @throws {exception_type} if processing fails
     */
    {response_type} {method_name}({request_type} request) throws {exception_type};
}}'''
    
    def _generate_service_implementation(self, service_name: str, interface_class: str,
                                       impl_class: str, base_package: str,
                                       camel_endpoint: str) -> str:
        """Generate service implementation"""
        
        method_name = self._generate_method_name(service_name)
        request_type = f"{self._to_class_name(service_name)}Request"
        response_type = f"{self._to_class_name(service_name)}Response"
        exception_type = f"{self._to_class_name(service_name)}Exception"
        
        return f'''package {base_package}.service.impl;

import {base_package}.model.*;
import {base_package}.service.{interface_class};
import org.apache.camel.ProducerTemplate;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/**
 * Implementation of {interface_class}.
 * Orchestrates business logic using Apache Camel routes.
 * 
 * Provides {service_name.lower()} processing functionality by delegating
 * to Camel integration routes for business process execution.
 */
@Service
public class {impl_class} implements {interface_class} {{
    
    private static final Logger logger = LoggerFactory.getLogger({impl_class}.class);
    private final ProducerTemplate producerTemplate;
    
    /**
     * Constructor for dependency injection.
     * 
     * @param producerTemplate Camel producer template for route invocation
     */
    public {impl_class}(ProducerTemplate producerTemplate) {{
        this.producerTemplate = producerTemplate;
    }}
    
    @Override
    public {response_type} {method_name}({request_type} request) throws {exception_type} {{
        logger.debug("Processing {service_name.lower()} request: {{}}", request);
        
        try {{
            // Validate input
            validateRequest(request);
            
            // Invoke Camel route for business processing
            {response_type} response = producerTemplate.requestBody(
                "{camel_endpoint}", 
                request, 
                {response_type}.class
            );
            
            // Additional business validation if needed
            validateResponse(response);
            
            logger.debug("Successfully processed {service_name.lower()} request");
            return response;
            
        }} catch ({exception_type} e) {{
            logger.error("Business error processing {service_name.lower()} request", e);
            throw e;
            
        }} catch (Exception e) {{
            logger.error("Unexpected error processing {service_name.lower()} request", e);
            throw new {exception_type}("Failed to process {service_name.lower()} request: " + e.getMessage(), e);
        }}
    }}
    
    /**
     * Validate the incoming request.
     * 
     * @param request The request to validate
     * @throws {exception_type} if validation fails
     */
    private void validateRequest({request_type} request) throws {exception_type} {{
        if (request == null) {{
            throw new {exception_type}("Request cannot be null");
        }}
        
        // Add additional business validation rules here
        logger.debug("Request validation passed for {service_name.lower()}");
    }}
    
    /**
     * Validate the response from processing.
     * 
     * @param response The response to validate
     * @throws {exception_type} if validation fails
     */
    private void validateResponse({response_type} response) throws {exception_type} {{
        if (response == null) {{
            throw new {exception_type}("Received null response from {service_name.lower()} processing");
        }}
        
        // Add additional response validation rules here
        logger.debug("Response validation passed for {service_name.lower()}");
    }}
}}'''
    
    def _generate_method_name(self, service_name: str) -> str:
        """Generate method name from service name"""
        if "aggregat" in service_name.lower():
            return "aggregate"
        elif "validat" in service_name.lower():
            return "validate"
        elif "process" in service_name.lower():
            return "process"
        else:
            words = service_name.replace("_", " ").replace("-", " ").split()
            if words:
                return words[0].lower() + "".join(word.capitalize() for word in words[1:])
            return "process"
    
    def _to_class_name(self, name: str) -> str:
        """Convert name to Java class name"""
        words = name.replace("_", " ").replace("-", " ").split()
        return "".join(word.capitalize() for word in words if word)


def service_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = ServiceGeneratorAgent(llm)
    return generator.generate_services(state)