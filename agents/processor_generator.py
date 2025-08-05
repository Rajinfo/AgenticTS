"""
Agent 10: Processor Generator
Generates Camel processors for data transformation and business logic
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class ProcessorGeneratorAgent:
    """Agent responsible for generating Camel processors"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def generate_processors(self, state: MigrationState) -> MigrationState:
        """Generate Camel processors using LLM"""
        logger.info("Starting LLM-based processor generation")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback generation")
                processors = self._fallback_generation(state)
            else:
                processors = self._llm_generate_processors(state)
            
            state["processors"] = processors
            state["current_step"] = "processor_generation"
            
            logger.info(f"Generated {len(processors)} processors")
            
        except Exception as e:
            logger.error(f"Error in processor generation: {str(e)}")
            state["errors"].append(f"Processor generation failed: {str(e)}")
        
        return state
    
    def _llm_generate_processors(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Generate processors using LLM"""
        bpel_mapping = state["bpel_mapping"]
        data_models = state["data_models"]
        camel_routes = state["camel_routes"]
        target_architecture = state["target_architecture"]
        
        prompt = PromptTemplate(
            input_variables=["bpel_mapping", "data_models", "camel_routes", "target_architecture", "project_name"],
            template="""
You are an Apache Camel expert generating processors for a TIBCO to Spring Boot migration.

Project Context:
- Project Name: {project_name}
- BPEL Mapping: {bpel_mapping}
- Data Models: {data_models}
- Camel Routes: {camel_routes}
- Target Architecture: {target_architecture}

Generate Apache Camel processors that:
1. Handle data transformation and business logic
2. Implement validation, aggregation, and error handling
3. Convert TIBCO XSLT/Java activities to Camel processors
4. Follow Spring Boot and Camel best practices
5. Include proper logging and exception handling

Generate processors for:
- Request validation
- Response aggregation
- Error handling
- Data transformations (from BPEL mapping)
- Custom business logic processors

Return a JSON array of processor objects with this structure:
{{
  "name": "string",
  "type": "string",
  "class_name": "string", 
  "package": "string",
  "file_path": "string",
  "content": "string",
  "purpose": "string",
  "dependencies": ["string"]
}}

Generate production-ready, enterprise-quality Camel processor code with:
- Proper Spring annotations (@Component)
- Comprehensive error handling
- Detailed logging
- JavaDoc documentation
- Type safety
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "bpel_mapping": json.dumps(bpel_mapping, indent=2),
                "data_models": json.dumps(data_models, indent=2),
                "camel_routes": json.dumps(camel_routes, indent=2),
                "target_architecture": json.dumps(target_architecture, indent=2),
                "project_name": state["project_name"]
            })
            
            if isinstance(response, list):
                return response
            else:
                logger.warning("LLM returned non-list response, using fallback")
                return self._fallback_generation(state)
                
        except Exception as e:
            logger.error(f"LLM processor generation failed: {str(e)}")
            return self._fallback_generation(state)
    
    def _fallback_generation(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Fallback generation when LLM is not available"""
        bpel_mapping = state["bpel_mapping"]
        data_models = state["data_models"]
        target_architecture = state["target_architecture"]
        project_name = state["project_name"]
        
        base_package = target_architecture.get("package_structure", {}).get("base_package", f"com.{project_name.replace('-', '_')}")
        processors = []
        
        # Generate standard processors
        processors.extend([
            self._generate_validation_processor(base_package),
            self._generate_response_aggregation_processor(base_package, data_models),
            self._generate_error_handler_processor(base_package)
        ])
        
        # Generate transformation processors for each data transformation
        process_mappings = bpel_mapping.get("process_mappings", [])
        for mapping in process_mappings:
            transformations = mapping.get("data_transformations", [])
            for transformation in transformations:
                processor = self._generate_transformation_processor(transformation, base_package)
                processors.append(processor)
        
        return processors
    
    def _generate_validation_processor(self, base_package: str) -> Dict[str, Any]:
        """Generate request validation processor"""
        
        content = f'''package {base_package}.processor;

import {base_package}.model.*;
import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.springframework.stereotype.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Processor for validating incoming requests.
 * Implements business validation rules converted from TIBCO logic.
 */
@Component
public class RequestValidationProcessor implements Processor {{
    
    private static final Logger logger = LoggerFactory.getLogger(RequestValidationProcessor.class);
    
    @Override
    public void process(Exchange exchange) throws Exception {{
        Object body = exchange.getIn().getBody();
        
        logger.debug("Validating request: {{}}", body);
        
        // Perform business validation
        validateRequest(body);
        
        // Set validated request back to exchange
        exchange.getIn().setBody(body);
        
        logger.debug("Request validation completed successfully");
    }}
    
    /**
     * Validate the request object.
     * 
     * @param request The request to validate
     * @throws IllegalArgumentException if validation fails
     */
    private void validateRequest(Object request) {{
        if (request == null) {{
            throw new IllegalArgumentException("Request cannot be null");
        }}
        
        // Add specific validation rules based on TIBCO business logic
        logger.debug("Basic validation passed for request type: {{}}", request.getClass().getSimpleName());
    }}
}}'''
        
        return {
            "name": "RequestValidationProcessor",
            "type": "validation",
            "class_name": "RequestValidationProcessor",
            "package": f"{base_package}.processor",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/processor/RequestValidationProcessor.java",
            "content": content,
            "purpose": "Validate incoming requests",
            "dependencies": ["org.apache.camel.Processor"]
        }
    
    def _generate_response_aggregation_processor(self, base_package: str, 
                                               data_models: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate response aggregation processor"""
        
        # Find response models for aggregation
        response_models = [m for m in data_models if "response" in m.get("usage", "").lower()]
        
        content = f'''package {base_package}.processor;

import {base_package}.model.*;
import org.apache.camel.AggregationStrategy;
import org.apache.camel.Exchange;
import org.springframework.stereotype.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import com.fasterxml.jackson.databind.ObjectMapper;

/**
 * Aggregation strategy for combining multiple service responses.
 * Converted from TIBCO XSLT aggregation logic.
 */
@Component
public class ResponseAggregationProcessor implements AggregationStrategy {{
    
    private static final Logger logger = LoggerFactory.getLogger(ResponseAggregationProcessor.class);
    private final ObjectMapper objectMapper = new ObjectMapper();
    
    @Override
    public Exchange aggregate(Exchange oldExchange, Exchange newExchange) {{
        
        if (oldExchange == null) {{
            logger.debug("Starting new aggregation");
            return newExchange;
        }}
        
        try {{
            // Get existing aggregated data
            Object oldBody = oldExchange.getIn().getBody();
            Object newBody = newExchange.getIn().getBody();
            
            logger.debug("Aggregating responses: {{}} + {{}}", oldBody, newBody);
            
            // Perform aggregation logic
            Object aggregatedResult = performAggregation(oldBody, newBody);
            
            // Set aggregated result
            oldExchange.getIn().setBody(aggregatedResult);
            
            logger.debug("Aggregation completed successfully");
            return oldExchange;
            
        }} catch (Exception e) {{
            logger.error("Error during response aggregation", e);
            throw new RuntimeException("Failed to aggregate responses", e);
        }}
    }}
    
    /**
     * Perform the actual aggregation logic.
     * 
     * @param oldBody Existing aggregated data
     * @param newBody New data to aggregate
     * @return Aggregated result
     */
    private Object performAggregation(Object oldBody, Object newBody) {{
        // Simple aggregation - combine into list or merge objects
        // This would be customized based on specific business requirements
        
        if (oldBody instanceof java.util.List) {{
            @SuppressWarnings("unchecked")
            java.util.List<Object> list = (java.util.List<Object>) oldBody;
            list.add(newBody);
            return list;
        }} else {{
            java.util.List<Object> list = new java.util.ArrayList<>();
            list.add(oldBody);
            list.add(newBody);
            return list;
        }}
    }}
}}'''
        
        return {
            "name": "ResponseAggregationProcessor",
            "type": "aggregation",
            "class_name": "ResponseAggregationProcessor",
            "package": f"{base_package}.processor",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/processor/ResponseAggregationProcessor.java",
            "content": content,
            "purpose": "Aggregate responses from parallel calls",
            "dependencies": ["org.apache.camel.AggregationStrategy"]
        }
    
    def _generate_error_handler_processor(self, base_package: str) -> Dict[str, Any]:
        """Generate error handling processor"""
        
        content = f'''package {base_package}.processor;

import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.springframework.stereotype.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Processor for handling errors and exceptions.
 * Converted from TIBCO fault handling logic.
 */
@Component
public class ErrorHandlerProcessor implements Processor {{
    
    private static final Logger logger = LoggerFactory.getLogger(ErrorHandlerProcessor.class);
    
    @Override
    public void process(Exchange exchange) throws Exception {{
        Exception exception = exchange.getProperty(Exchange.EXCEPTION_CAUGHT, Exception.class);
        
        if (exception != null) {{
            logger.error("Processing error: {{}}", exception.getMessage(), exception);
            
            // Create error response
            ErrorResponse errorResponse = createErrorResponse(exception);
            
            // Set error response
            exchange.getIn().setBody(errorResponse);
            exchange.setProperty(Exchange.HTTP_RESPONSE_CODE, 500);
            
        }} else {{
            logger.warn("ErrorHandlerProcessor called but no exception found");
        }}
    }}
    
    /**
     * Create standardized error response.
     * 
     * @param exception The exception that occurred
     * @return ErrorResponse object
     */
    private ErrorResponse createErrorResponse(Exception exception) {{
        return ErrorResponse.builder()
            .message(exception.getMessage())
            .errorCode("PROCESSING_ERROR")
            .timestamp(java.time.LocalDateTime.now())
            .build();
    }}
}}'''
        
        return {
            "name": "ErrorHandlerProcessor",
            "type": "error_handling",
            "class_name": "ErrorHandlerProcessor",
            "package": f"{base_package}.processor",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/processor/ErrorHandlerProcessor.java",
            "content": content,
            "purpose": "Handle errors and exceptions",
            "dependencies": ["org.apache.camel.Processor"]
        }
    
    def _generate_transformation_processor(self, transformation: Dict[str, Any], 
                                         base_package: str) -> Dict[str, Any]:
        """Generate transformation processor for specific data transformation"""
        
        transform_type = transformation.get("type", "XSLT")
        purpose = transformation.get("purpose", "data transformation")
        
        class_name = f"{self._to_class_name(purpose)}Processor"
        
        content = f'''package {base_package}.processor;

import {base_package}.model.*;
import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.springframework.stereotype.Component;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Processor for {purpose}.
 * Converted from TIBCO {transform_type} transformation.
 */
@Component
public class {class_name} implements Processor {{
    
    private static final Logger logger = LoggerFactory.getLogger({class_name}.class);
    
    @Override
    public void process(Exchange exchange) throws Exception {{
        Object input = exchange.getIn().getBody();
        
        logger.debug("Processing {purpose}: {{}}", input);
        
        // Perform transformation
        Object transformed = performTransformation(input);
        
        // Set transformed result
        exchange.getIn().setBody(transformed);
        
        logger.debug("{purpose} completed successfully");
    }}
    
    /**
     * Perform the actual data transformation.
     * 
     * @param input The input data to transform
     * @return Transformed data
     */
    private Object performTransformation(Object input) {{
        // Implementation would be based on specific {transform_type} transformation logic
        // This is a placeholder for the actual transformation logic
        
        logger.debug("Performing {purpose} on input type: {{}}", 
            input != null ? input.getClass().getSimpleName() : "null");
        
        // Return input as-is for now (would be replaced with actual transformation)
        return input;
    }}
}}'''
        
        return {
            "name": class_name,
            "type": "transformation",
            "class_name": class_name,
            "package": f"{base_package}.processor",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/processor/{class_name}.java",
            "content": content,
            "purpose": purpose,
            "dependencies": ["org.apache.camel.Processor"]
        }
    
    def _to_class_name(self, name: str) -> str:
        """Convert name to Java class name"""
        words = name.replace("_", " ").replace("-", " ").split()
        return "".join(word.capitalize() for word in words if word)


def processor_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = ProcessorGeneratorAgent(llm)
    return generator.generate_processors(state)