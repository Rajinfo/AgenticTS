"""
Agent 11: Configuration Generator
Generates all configuration files and classes for the Spring Boot application
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class ConfigGeneratorAgent:
    """Agent responsible for generating configuration files"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def generate_configurations(self, state: MigrationState) -> MigrationState:
        """Generate all configuration files using LLM"""
        logger.info("Starting LLM-based configuration generation")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback generation")
                configurations = self._fallback_generation(state)
            else:
                configurations = self._llm_generate_configurations(state)
            
            state["configurations"] = configurations
            state["current_step"] = "config_generation"
            
            logger.info(f"Generated {len(configurations)} configuration files")
            
        except Exception as e:
            logger.error(f"Error in configuration generation: {str(e)}")
            state["errors"].append(f"Configuration generation failed: {str(e)}")
        
        return state
    
    def _llm_generate_configurations(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Generate configurations using LLM"""
        component_inventory = state["component_inventory"]
        target_architecture = state["target_architecture"]
        project_structure = state["project_structure"]
        
        prompt = PromptTemplate(
            input_variables=["component_inventory", "target_architecture", "project_structure", "project_name"],
            template="""
You are a Spring Boot expert generating configuration files for a TIBCO to Spring Boot migration.

Project Context:
- Project Name: {project_name}
- Component Inventory: {component_inventory}
- Target Architecture: {target_architecture}
- Project Structure: {project_structure}

Generate comprehensive Spring Boot configuration files:
1. application.yml/properties with Camel, database, and messaging config
2. Java Configuration classes with @Configuration annotations
3. Camel RouteBuilder configuration
4. Database and connection pool configuration
5. Logging configuration (logback-spring.xml)
6. Build configuration (Maven pom.xml)
7. Docker and deployment configurations

Return a JSON array of configuration objects with this structure:
{{
  "name": "string",
  "type": "string", 
  "file_path": "string",
  "content": "string",
  "purpose": "string",
  "format": "string"
}}

Generate production-ready configurations with:
- Proper environment-specific settings
- Security configurations
- Monitoring and health check endpoints
- Comprehensive error handling
- Best practices for Spring Boot applications
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "component_inventory": json.dumps(component_inventory, indent=2),
                "target_architecture": json.dumps(target_architecture, indent=2),
                "project_structure": json.dumps(project_structure, indent=2),
                "project_name": state["project_name"]
            })
            
            if isinstance(response, list):
                return response
            else:
                logger.warning("LLM returned non-list response, using fallback")
                return self._fallback_generation(state)
                
        except Exception as e:
            logger.error(f"LLM configuration generation failed: {str(e)}")
            return self._fallback_generation(state)
    
    def _fallback_generation(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Fallback generation when LLM is not available"""
        component_inventory = state["component_inventory"]
        target_architecture = state["target_architecture"]
        project_structure = state["project_structure"]
        project_name = state["project_name"]
        
        return self._generate_all_configurations(
            component_inventory, target_architecture, project_structure, project_name
        )
    
    def _generate_all_configurations(self, component_inventory: Dict[str, Any],
                                   target_architecture: Dict[str, Any],
                                   project_structure: Dict[str, Any],
                                   project_name: str) -> List[Dict[str, Any]]:
        """Generate all configuration files"""
        
        base_package = target_architecture.get("package_structure", {}).get("base_package", f"com.{project_name.replace('-', '_')}")
        external_services = component_inventory.get("integrations", [])
        
        configurations = []
        
        # Generate configuration properties classes
        for service in external_services:
            config = self._generate_service_config_class(service, base_package)
            configurations.append(config)
        
        # Generate monitoring configuration
        configurations.append(self._generate_monitoring_config(base_package))
        
        # Generate security configuration if needed
        configurations.append(self._generate_security_config(base_package))
        
        # Generate exception classes
        configurations.extend(self._generate_exception_classes(component_inventory, base_package))
        
        return configurations
    
    def _generate_service_config_class(self, service: Dict[str, Any], base_package: str) -> Dict[str, Any]:
        """Generate configuration properties class for external service"""
        
        service_name = service.get("name", "unknown")
        class_name = f"{self._to_class_name(service_name)}Config"
        
        content = f'''package {base_package}.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;

/**
 * Configuration properties for {service_name} integration.
 * Maps to integration.services.{service_name} properties.
 */
@ConfigurationProperties(prefix = "integration.services.{service_name}")
@Validated
public record {class_name}(
    @NotBlank(message = "Host is required")
    String host,
    
    @Positive(message = "Port must be positive")
    int port,
    
    @NotBlank(message = "Path is required") 
    String path,
    
    @Positive(message = "Timeout must be positive")
    int timeout,
    
    @Positive(message = "Connect timeout must be positive")
    int connectTimeout
) {{
    
    /**
     * Returns the complete service URL.
     */
    public String getServiceUrl() {{
        return String.format("http://%s:%d%s", host, port, path);
    }}
}}'''
        
        return {
            "name": f"{service_name}Config",
            "type": "configuration_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/config/{class_name}.java",
            "content": content,
            "purpose": f"Configuration properties for {service_name} service"
        }
    
    def _generate_monitoring_config(self, base_package: str) -> Dict[str, Any]:
        """Generate monitoring and observability configuration"""
        
        content = f'''package {base_package}.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;

/**
 * Monitoring and observability configuration.
 * Configures metrics, health checks, and monitoring endpoints.
 */
@Configuration
public class MonitoringConfig {{
    
    /**
     * Configure custom meter registry for application metrics.
     */
    @Bean
    public MeterRegistry meterRegistry() {{
        return new SimpleMeterRegistry();
    }}
}}'''
        
        return {
            "name": "MonitoringConfig",
            "type": "configuration_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/config/MonitoringConfig.java",
            "content": content,
            "purpose": "Monitoring and observability configuration"
        }
    
    def _generate_security_config(self, base_package: str) -> Dict[str, Any]:
        """Generate security configuration"""
        
        content = f'''package {base_package}.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.web.SecurityFilterChain;

/**
 * Security configuration for the application.
 * Configures authentication and authorization rules.
 */
@Configuration
@EnableWebSecurity
public class SecurityConfig {{
    
    /**
     * Configure HTTP security.
     */
    @Bean
    public SecurityFilterChain filterChain(HttpSecurity http) throws Exception {{
        http
            .authorizeHttpRequests(authz -> authz
                .requestMatchers("/actuator/**").permitAll()
                .requestMatchers("/api/v1/**").authenticated()
                .anyRequest().authenticated()
            )
            .csrf(csrf -> csrf.disable())
            .httpBasic();
        
        return http.build();
    }}
}}'''
        
        return {
            "name": "SecurityConfig",
            "type": "configuration_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/config/SecurityConfig.java",
            "content": content,
            "purpose": "Security configuration"
        }
    
    def _generate_exception_classes(self, component_inventory: Dict[str, Any], 
                                  base_package: str) -> List[Dict[str, Any]]:
        """Generate exception classes for each process"""
        
        processes = component_inventory.get("processes", [])
        exceptions = []
        
        # Generate base exception
        base_exception = self._generate_base_exception(base_package)
        exceptions.append(base_exception)
        
        # Generate ErrorResponse class
        error_response = self._generate_error_response_class(base_package)
        exceptions.append(error_response)
        
        # Generate process-specific exceptions
        for process in processes:
            if process.get("type") == "main":
                exception = self._generate_process_exception(process, base_package)
                exceptions.append(exception)
        
        return exceptions
    
    def _generate_base_exception(self, base_package: str) -> Dict[str, Any]:
        """Generate base exception class"""
        
        content = f'''package {base_package}.exception;

/**
 * Base exception for all business exceptions in the application.
 */
public class BusinessException extends RuntimeException {{
    
    private final String errorCode;
    
    public BusinessException(String message) {{
        super(message);
        this.errorCode = "BUSINESS_ERROR";
    }}
    
    public BusinessException(String message, String errorCode) {{
        super(message);
        this.errorCode = errorCode;
    }}
    
    public BusinessException(String message, Throwable cause) {{
        super(message, cause);
        this.errorCode = "BUSINESS_ERROR";
    }}
    
    public BusinessException(String message, String errorCode, Throwable cause) {{
        super(message, cause);
        this.errorCode = errorCode;
    }}
    
    public String getErrorCode() {{
        return errorCode;
    }}
}}'''
        
        return {
            "name": "BusinessException",
            "type": "exception_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/exception/BusinessException.java",
            "content": content,
            "purpose": "Base exception class"
        }
    
    def _generate_error_response_class(self, base_package: str) -> Dict[str, Any]:
        """Generate ErrorResponse class"""
        
        content = f'''package {base_package}.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.time.LocalDateTime;

/**
 * Standard error response format for API errors.
 */
public record ErrorResponse(
    @JsonProperty("message")
    String message,
    
    @JsonProperty("errorCode")
    String errorCode,
    
    @JsonProperty("timestamp")
    LocalDateTime timestamp
) {{
    
    /**
     * Create an ErrorResponse with current timestamp.
     */
    public static ErrorResponse of(String message, String errorCode) {{
        return new ErrorResponse(message, errorCode, LocalDateTime.now());
    }}
    
    /**
     * Create an ErrorResponse builder.
     */
    public static Builder builder() {{
        return new Builder();
    }}
    
    public static class Builder {{
        private String message;
        private String errorCode;
        private LocalDateTime timestamp = LocalDateTime.now();
        
        public Builder message(String message) {{
            this.message = message;
            return this;
        }}
        
        public Builder errorCode(String errorCode) {{
            this.errorCode = errorCode;
            return this;
        }}
        
        public Builder timestamp(LocalDateTime timestamp) {{
            this.timestamp = timestamp;
            return this;
        }}
        
        public ErrorResponse build() {{
            return new ErrorResponse(message, errorCode, timestamp);
        }}
    }}
}}'''
        
        return {
            "name": "ErrorResponse",
            "type": "model_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/model/ErrorResponse.java",
            "content": content,
            "purpose": "Standard error response format"
        }
    
    def _generate_process_exception(self, process: Dict[str, Any], base_package: str) -> Dict[str, Any]:
        """Generate exception class for a specific process"""
        
        process_name = process.get("name", "Unknown")
        class_name = f"{self._to_class_name(process_name)}Exception"
        
        content = f'''package {base_package}.exception;

/**
 * Exception for {process_name} processing errors.
 * Thrown when {process_name.lower()} business logic encounters errors.
 */
public class {class_name} extends BusinessException {{
    
    public {class_name}(String message) {{
        super(message, "{process_name.upper()}_ERROR");
    }}
    
    public {class_name}(String message, Throwable cause) {{
        super(message, "{process_name.upper()}_ERROR", cause);
    }}
    
    public {class_name}(String message, String errorCode) {{
        super(message, errorCode);
    }}
    
    public {class_name}(String message, String errorCode, Throwable cause) {{
        super(message, errorCode, cause);
    }}
}}'''
        
        return {
            "name": class_name,
            "type": "exception_class",
            "file_path": f"src/main/java/{base_package.replace('.', '/')}/exception/{class_name}.java",
            "content": content,
            "purpose": f"Exception class for {process_name} processing"
        }
    
    def _to_class_name(self, name: str) -> str:
        """Convert name to Java class name"""
        words = name.replace("_", " ").replace("-", " ").split()
        return "".join(word.capitalize() for word in words if word)


def config_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = ConfigGeneratorAgent(llm)
    return generator.generate_configurations(state)