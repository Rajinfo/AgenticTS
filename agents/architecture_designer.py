"""
Agent 4: Architecture Designer
Pure LLM-based design of target Spring Boot + Apache Camel architecture
"""

import json
import logging
from typing import Dict, Any, List
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

ARCHITECTURE_DESIGNER_PROMPT = """
You are a senior software architect specializing in microservices and integration patterns.

**CONTEXT FROM PREVIOUS ANALYSIS:**
Component Inventory: {component_inventory}
Complexity Assessment: {complexity_assessment}
BPEL Mapping: {bpel_mapping}

**TASK:**
Design the target Spring Boot + Apache Camel architecture based on the analysis.

**ARCHITECTURE DESIGN REQUIREMENTS:**

1. **Application Structure:**
   - Define package structure following Spring Boot best practices
   - Separate concerns (controllers, services, routes, models)
   - Plan for testability and maintainability

2. **Layer Architecture:**
   - Presentation Layer: REST controllers
   - Service Layer: Business logic orchestration
   - Integration Layer: Camel routes
   - Data Layer: Models and DTOs

3. **Technology Stack Selection:**
   - Based on complexity assessment
   - Consider operational requirements
   - Plan for monitoring and observability

4. **Configuration Strategy:**
   - Environment-specific configurations
   - External service configurations
   - Security considerations

5. **Deployment Architecture:**
   - Container strategy
   - Scaling considerations
   - Environment promotion

**CRITICAL REQUIREMENTS:**
- Analyze actual component inventory for real requirements
- Consider complexity assessment for technology choices
- Use BPEL mapping to determine Camel component needs
- Design for the specific processes and integrations identified
- Create realistic migration phases based on actual complexity
- Generate appropriate package structure for the identified components
- Recommend suitable technology stack based on identified patterns

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "target_architecture": {{
    "application_type": "spring_boot_microservice",
    "technology_stack": {{
      "framework": "Spring Boot 3.2.0",
      "integration": "Apache Camel 4.2.0",
      "java_version": "17",
      "packaging": "jar",
      "additional_dependencies": ["jackson", "validation", "actuator"]
    }},
    "package_structure": {{
      "base_package": "com.{{project_name}}",
      "sub_packages": [
        "controller",
        "service", 
        "route",
        "model",
        "processor",
        "config",
        "integration"
      ]
    }},
    "layer_responsibilities": {{
      "controller": "REST endpoints, request validation, response formatting",
      "service": "Business logic orchestration, Camel route invocation",
      "route": "Integration flows, parallel processing, external calls",
      "processor": "Data transformation, business rule processing",
      "integration": "External service clients, authentication handling"
    }}
  }},
  "migration_strategy": {{
    "approach": "big_bang|phased|strangler_fig",
    "phases": [
      {{
        "phase": 1,
        "scope": "Core business processes",
        "duration_weeks": 3,
        "deliverables": ["Main orchestration routes", "Core data models"]
      }}
    ],
    "risk_mitigation": [
      "Parallel running with TIBCO",
      "Comprehensive testing strategy",
      "Gradual traffic migration"
    ]
  }},
  "configuration_strategy": {{
    "environment_configs": ["dev", "test", "prod"],
    "external_services": [
      {{
        "service": "service_name",
        "config_prefix": "integration.service_name",
        "properties": ["host", "port", "timeout", "path"]
      }}
    ],
    "security_considerations": [
      "API authentication",
      "TLS for external calls",
      "Input validation"
    ]
  }},
  "deployment_architecture": {{
    "container_strategy": "docker",
    "orchestration": "kubernetes",
    "scaling": {{
      "min_replicas": 2,
      "max_replicas": 10,
      "cpu_threshold": 70
    }},
    "monitoring": {{
      "health_checks": "Spring Boot Actuator",
      "metrics": "Micrometer + Prometheus",
      "logging": "Structured JSON logging"
    }}
  }}
}}

Design the complete target architecture:
"""


class ArchitectureDesignerAgent:
    """Agent responsible for pure LLM-based target architecture design"""
    
    def __init__(self):
        self.llm = get_llm_instance(CONFIG)
    
    def design_architecture(self, state: MigrationState) -> MigrationState:
        """
        Design target Spring Boot + Camel architecture using LLM intelligence
        """
        logger.info("Starting pure LLM-based architecture design")
        
        try:
            # Get context from previous agents
            component_inventory = state.get("component_inventory", {})
            complexity_assessment = state.get("complexity_assessment", {})
            bpel_mapping = state.get("bpel_mapping", {})
            project_name = state.get("project_name", "unknown")
            
            if not self.llm:
                logger.warning("No LLM available, using fallback architecture design")
                return self._fallback_architecture(state)
            
            # Format prompt with all context
            prompt = ARCHITECTURE_DESIGNER_PROMPT.format(
                component_inventory=json.dumps(component_inventory, indent=2, ensure_ascii=False),
                complexity_assessment=json.dumps(complexity_assessment, indent=2, ensure_ascii=False),
                bpel_mapping=json.dumps(bpel_mapping, indent=2, ensure_ascii=False)
            )
            
            # Get LLM analysis
            logger.info("Sending analysis context to LLM for architecture design...")
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            architecture = self._parse_architecture_response(response.content)
            
            # Validate architecture
            architecture = self._validate_architecture(architecture, project_name)
            
            # Update state
            state["target_architecture"] = architecture.get("target_architecture", {})
            state["migration_strategy"] = architecture.get("migration_strategy", {})
            state["configuration_strategy"] = architecture.get("configuration_strategy", {})
            state["deployment_architecture"] = architecture.get("deployment_architecture", {})
            state["current_step"] = "architecture_design"
            
            logger.info("LLM architecture design completed")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM architecture design: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Architecture design failed: {str(e)}"]
            return self._fallback_architecture(state)
    
    def _parse_architecture_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response and extract architecture design"""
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
                architecture = json.loads(json_str)
                
                logger.info("Successfully parsed LLM architecture design")
                return architecture
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return self._create_empty_architecture()
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return self._create_empty_architecture()
    
    def _validate_architecture(self, architecture: Dict[str, Any], project_name: str) -> Dict[str, Any]:
        """Validate and ensure architecture has required structure"""
        if not isinstance(architecture, dict):
            logger.warning("Invalid architecture format, creating empty architecture")
            return self._create_empty_architecture()
        
        # Ensure required keys exist
        if "target_architecture" not in architecture:
            architecture["target_architecture"] = {}
        if "migration_strategy" not in architecture:
            architecture["migration_strategy"] = {}
        if "configuration_strategy" not in architecture:
            architecture["configuration_strategy"] = {}
        if "deployment_architecture" not in architecture:
            architecture["deployment_architecture"] = {}
        
        # Validate target architecture
        target_arch = architecture["target_architecture"]
        if "package_structure" not in target_arch:
            target_arch["package_structure"] = {
                "base_package": f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}",
                "sub_packages": ["controller", "service", "route", "model", "processor", "config"]
            }
        
        return architecture
    
    def _create_empty_architecture(self) -> Dict[str, Any]:
        """Create empty architecture structure"""
        return {
            "target_architecture": {
                "application_type": "spring_boot_microservice",
                "technology_stack": {
                    "framework": "Spring Boot 3.2.0",
                    "integration": "Apache Camel 4.2.0",
                    "java_version": "17",
                    "packaging": "jar"
                }
            },
            "migration_strategy": {
                "approach": "big_bang",
                "phases": []
            },
            "configuration_strategy": {
                "environment_configs": ["dev", "test", "prod"]
            },
            "deployment_architecture": {
                "container_strategy": "docker"
            }
        }
    
    def _fallback_architecture(self, state: MigrationState) -> MigrationState:
        """Fallback architecture design when LLM is not available"""
        logger.info("Using fallback architecture design")
        
        component_inventory = state.get("component_inventory", {})
        complexity_assessment = state.get("complexity_assessment", {})
        bpel_mapping = state.get("bpel_mapping", {})
        project_name = state.get("project_name", "unknown")
        
        # Determine technology stack based on complexity
        overall_assessment = complexity_assessment.get("overall_assessment", {})
        recommended_stack = overall_assessment.get("recommended_stack", ["Spring Boot", "Apache Camel"])
        temporal_required = overall_assessment.get("temporal_required", False)
        
        # Determine additional dependencies
        additional_deps = ["jackson", "validation", "actuator"]
        global_patterns = bpel_mapping.get("global_patterns", {})
        camel_components = global_patterns.get("camel_components_needed", [])
        spring_features = global_patterns.get("spring_boot_features", [])
        
        if temporal_required:
            additional_deps.append("temporal-sdk")
        
        # Determine migration approach
        total_processes = overall_assessment.get("total_processes", 1)
        estimated_weeks = overall_assessment.get("estimated_effort_weeks", 4)
        
        if total_processes <= 3 and estimated_weeks <= 4:
            approach = "big_bang"
        elif total_processes <= 8:
            approach = "phased"
        else:
            approach = "strangler_fig"
        
        # Create phases based on complexity
        phases = self._create_migration_phases(
            component_inventory, complexity_assessment, approach
        )
        
        # Identify external services for configuration
        integrations = component_inventory.get("integrations", [])
        external_services = [
            {
                "service": integration.get("name", "unknown"),
                "config_prefix": f"integration.{integration.get('name', 'unknown')}",
                "properties": ["host", "port", "timeout", "path"]
            }
            for integration in integrations
        ]
        
        # Determine scaling requirements
        complexity_dist = overall_assessment.get("complexity_distribution", {})
        complex_count = complexity_dist.get("complex", 0)
        
        min_replicas = 2 if complex_count > 0 else 1
        max_replicas = 10 if complex_count > 2 else 5
        
        architecture = {
            "target_architecture": {
                "application_type": "spring_boot_microservice",
                "technology_stack": {
                    "framework": "Spring Boot 3.2.0",
                    "integration": "Apache Camel 4.2.0" if "Apache Camel" in recommended_stack else None,
                    "temporal": "Temporal 1.20.0" if temporal_required else None,
                    "java_version": "17",
                    "packaging": "jar",
                    "additional_dependencies": additional_deps,
                    "camel_components": camel_components,
                    "spring_features": spring_features
                },
                "package_structure": {
                    "base_package": f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}",
                    "sub_packages": [
                        "controller",
                        "service",
                        "route",
                        "model",
                        "processor",
                        "config",
                        "integration"
                    ] + (["workflow"] if temporal_required else [])
                },
                "layer_responsibilities": {
                    "controller": "REST endpoints, request validation, response formatting",
                    "service": "Business logic orchestration, Camel route invocation",
                    "route": "Integration flows, parallel processing, external calls",
                    "processor": "Data transformation, business rule processing",
                    "integration": "External service clients, authentication handling",
                    "workflow": "Temporal workflows for long-running processes" if temporal_required else None
                }
            },
            "migration_strategy": {
                "approach": approach,
                "phases": phases,
                "risk_mitigation": [
                    "Parallel running with TIBCO during transition",
                    "Comprehensive testing strategy with WireMock",
                    "Gradual traffic migration with feature flags",
                    "Rollback plan with monitoring alerts"
                ]
            },
            "configuration_strategy": {
                "environment_configs": ["dev", "test", "staging", "prod"],
                "external_services": external_services,
                "security_considerations": [
                    "API authentication with JWT",
                    "TLS 1.3 for external calls",
                    "Input validation with Bean Validation",
                    "Rate limiting and circuit breakers"
                ]
            },
            "deployment_architecture": {
                "container_strategy": "docker",
                "orchestration": "kubernetes",
                "scaling": {
                    "min_replicas": min_replicas,
                    "max_replicas": max_replicas,
                    "cpu_threshold": 70,
                    "memory_threshold": 80
                },
                "monitoring": {
                    "health_checks": "Spring Boot Actuator",
                    "metrics": "Micrometer + Prometheus",
                    "logging": "Structured JSON logging with Logback",
                    "tracing": "OpenTelemetry with Jaeger"
                }
            }
        }
        
        state["target_architecture"] = architecture["target_architecture"]
        state["migration_strategy"] = architecture["migration_strategy"]
        state["configuration_strategy"] = architecture["configuration_strategy"]
        state["deployment_architecture"] = architecture["deployment_architecture"]
        state["current_step"] = "architecture_design"
        
        return state
    
    def _create_migration_phases(self, component_inventory: Dict[str, Any],
                               complexity_assessment: Dict[str, Any],
                               approach: str) -> list:
        """Create migration phases based on approach and complexity"""
        
        processes = component_inventory.get("processes", [])
        process_assessments = complexity_assessment.get("process_assessments", [])
        
        if approach == "big_bang":
            return [
                {
                    "phase": 1,
                    "scope": "Complete migration",
                    "duration_weeks": complexity_assessment.get("overall_assessment", {}).get("estimated_effort_weeks", 4),
                    "deliverables": [
                        "All Spring Boot controllers",
                        "All Camel routes",
                        "Complete data models",
                        "Configuration and tests"
                    ]
                }
            ]
        
        elif approach == "phased":
            # Group by complexity
            simple_processes = [p for p in process_assessments if p.get("migration_effort") == "low"]
            medium_processes = [p for p in process_assessments if p.get("migration_effort") == "medium"]
            complex_processes = [p for p in process_assessments if p.get("migration_effort") == "high"]
            
            phases = []
            
            if simple_processes:
                phases.append({
                    "phase": 1,
                    "scope": "Simple processes",
                    "duration_weeks": 2,
                    "deliverables": [
                        "Basic controllers and routes",
                        "Core data models",
                        "Basic configuration"
                    ]
                })
            
            if medium_processes:
                phases.append({
                    "phase": 2,
                    "scope": "Medium complexity processes",
                    "duration_weeks": 3,
                    "deliverables": [
                        "Advanced Camel routes",
                        "Service orchestration",
                        "External integrations"
                    ]
                })
            
            if complex_processes:
                phases.append({
                    "phase": 3,
                    "scope": "Complex processes",
                    "duration_weeks": 4,
                    "deliverables": [
                        "Advanced EIP patterns",
                        "Temporal workflows",
                        "Performance optimization"
                    ]
                })
            
            return phases if phases else [{"phase": 1, "scope": "All processes", "duration_weeks": 4, "deliverables": ["Complete migration"]}]
        
        else:  # strangler_fig
            return [
                {
                    "phase": 1,
                    "scope": "Core business logic",
                    "duration_weeks": 3,
                    "deliverables": [
                        "Main orchestration processes",
                        "Core data models",
                        "Basic routing"
                    ]
                },
                {
                    "phase": 2,
                    "scope": "External integrations",
                    "duration_weeks": 4,
                    "deliverables": [
                        "Service adapters",
                        "Error handling",
                        "Monitoring setup"
                    ]
                },
                {
                    "phase": 3,
                    "scope": "Advanced features",
                    "duration_weeks": 3,
                    "deliverables": [
                        "Performance optimization",
                        "Advanced EIPs",
                        "Operational readiness"
                    ]
                }
            ]


def architecture_designer_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based architecture design
    """
    designer = ArchitectureDesignerAgent()
    return designer.design_architecture(state)