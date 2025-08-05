"""
Agent 6: Data Model Generator
Pure LLM-based conversion of TIBCO XSD schemas to Java data models
"""

import json
import logging
from typing import Dict, Any, List
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

DATA_MODEL_GENERATOR_PROMPT = """
You are an expert in converting XSD schemas to Java data models.

**CONTEXT FROM PREVIOUS STEPS:**
Component Inventory: {component_inventory}
Target Architecture: {target_architecture}
Project Structure: {project_structure}

**TASK:**
Convert all TIBCO XSD schemas to Java data models (Records/DTOs) based on ACTUAL XSD content.

**CONVERSION RULES:**

1. **Schema to Java Record Mapping:**
   - XSD complexType → Java Record
   - XSD elements → Record parameters
   - XSD restrictions → Bean Validation annotations
   - Preserve original field names for API compatibility

2. **Validation Annotations:**
   - required elements (minOccurs="1") → @NotNull, @NotBlank
   - pattern restrictions → @Pattern
   - length restrictions → @Size
   - type validations → appropriate validators

3. **JSON Serialization:**
   - Add @JsonProperty for field name mapping
   - Handle optional fields properly
   - Configure Jackson serialization

4. **Documentation:**
   - Add JavaDoc for each record
   - Document validation rules
   - Include usage examples

5. **Best Practices:**
   - Use Java 17+ Record syntax
   - Follow Spring Boot conventions
   - Include proper imports
   - Add meaningful validation messages
   - Generate clean, readable code

**CRITICAL REQUIREMENTS:**
- Analyze ACTUAL XSD content from schemas
- Extract real element definitions, types, and constraints
- Generate accurate Java types based on XSD types
- Include proper validation based on XSD constraints
- Create meaningful class and field names
- Generate complete, compilable Java code

**INPUT SCHEMAS:**
{schemas_list}

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "data_models": [
    {{
      "schema_name": "ActualSchemaName",
      "java_class_name": "CreditRequestDTO",
      "package": "com.{project_name}.model",
      "file_path": "src/main/java/com/{project_name}/model/CreditRequestDTO.java",
      "content": "complete Java Record implementation with all imports, annotations, and javadoc",
      "dependencies": ["jakarta.validation.constraints", "com.fasterxml.jackson.annotation"],
      "usage": "Input DTO for credit request endpoint"
    }}
  ]
}}

**EXAMPLE CONVERSION:**

XSD Schema:
```xml
<xs:complexType name="CustomerRequest">
  <xs:sequence>
    <xs:element name="FirstName" type="xs:string" minOccurs="1"/>
    <xs:element name="LastName" type="xs:string" minOccurs="1"/>
    <xs:element name="SSN" type="xs:string" minOccurs="0"/>
  </xs:sequence>
</xs:complexType>
```

Java Record:
```java
package com.projectname.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;

/**
 * Customer request data model converted from TIBCO XSD schema.
 * Used for credit application input validation.
 */
public record CustomerRequestDTO(
    @JsonProperty("FirstName")
    @NotBlank(message = "First name is required")
    String firstName,
    
    @JsonProperty("LastName")
    @NotBlank(message = "Last name is required")
    String lastName,
    
    @JsonProperty("SSN")
    @Pattern(regexp = "\\\\d{{3}}-\\\\d{{2}}-\\\\d{{4}}", message = "SSN must be in format XXX-XX-XXXX")
    String ssn
) {{
    /**
     * Creates a customer request with validation.
     * @param firstName Customer's first name (required)
     * @param lastName Customer's last name (required)  
     * @param ssn Customer's SSN in XXX-XX-XXXX format (optional)
     */
}}
```

Generate complete Java data models from the actual XSD schemas:
"""


class DataModelGeneratorAgent:
    """Agent responsible for pure LLM-based generation of Java data models from XSD schemas"""
    
    def __init__(self):
        self.llm = get_llm_instance(CONFIG)
    
    def generate_data_models(self, state: MigrationState) -> MigrationState:
        """
        Convert XSD schemas to Java data models using LLM intelligence
        """
        logger.info("Starting pure LLM-based data model generation")
        
        try:
            # Get context from previous agents
            component_inventory = state.get("component_inventory", {})
            target_architecture = state.get("target_architecture", {})
            project_structure = state.get("project_structure", {})
            project_name = state.get("project_name", "unknown")
            
            schemas = component_inventory.get("schemas", [])
            
            if not schemas:
                logger.warning("No schemas found for data model generation")
                state["data_models"] = []
                state["current_step"] = "data_model_generation"
                return state
            
            if not self.llm:
                logger.warning("No LLM available, using fallback generation")
                return self._fallback_generation(state)
            
            # Format prompt with all context
            prompt = DATA_MODEL_GENERATOR_PROMPT.format(
                component_inventory=json.dumps(component_inventory, indent=2, ensure_ascii=False),
                target_architecture=json.dumps(target_architecture, indent=2, ensure_ascii=False),
                project_structure=json.dumps(project_structure, indent=2, ensure_ascii=False),
                schemas_list=json.dumps(schemas, indent=2, ensure_ascii=False),
                project_name=project_name
            )
            
            # Get LLM analysis
            logger.info(f"Sending {len(schemas)} schemas to LLM for data model generation...")
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            data_models = self._parse_models_response(response.content)
            
            # Validate and enhance models
            data_models = self._validate_models(data_models, project_name)
            
            # Update state
            state["data_models"] = data_models
            state["current_step"] = "data_model_generation"
            
            logger.info(f"LLM generated {len(data_models)} data models")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM data model generation: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Data model generation failed: {str(e)}"]
            return self._fallback_generation(state)
    
    def _parse_models_response(self, response_content: str) -> List[Dict[str, Any]]:
        """Parse LLM response and extract data models"""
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
                
                data_models = parsed.get("data_models", [])
                logger.info(f"Successfully parsed {len(data_models)} data models from LLM response")
                return data_models
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return []
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return []
    
    def _validate_models(self, data_models: List[Dict[str, Any]], project_name: str) -> List[Dict[str, Any]]:
        """Validate and ensure data models have required structure"""
        validated_models = []
        
        for model in data_models:
            if not isinstance(model, dict):
                logger.warning("Invalid model format, skipping")
                continue
            
            # Ensure required fields
            if "schema_name" not in model:
                model["schema_name"] = "UnknownSchema"
            if "java_class_name" not in model:
                model["java_class_name"] = "GeneratedDTO"
            if "package" not in model:
                base_package = f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}"
                model["package"] = f"{base_package}.model"
            if "file_path" not in model:
                package_path = model["package"].replace(".", "/")
                model["file_path"] = f"src/main/java/{package_path}/{model['java_class_name']}.java"
            if "content" not in model or not model["content"]:
                model["content"] = self._generate_fallback_content(model)
            if "dependencies" not in model:
                model["dependencies"] = ["jakarta.validation.constraints", "com.fasterxml.jackson.annotation"]
            if "usage" not in model:
                model["usage"] = f"Data model for {model['schema_name']}"
            
            validated_models.append(model)
        
        return validated_models
    
    def _generate_fallback_content(self, model: Dict[str, Any]) -> str:
        """Generate fallback Java content if LLM didn't provide complete content"""
        class_name = model.get("java_class_name", "GeneratedDTO")
        package = model.get("package", "com.example.model")
        schema_name = model.get("schema_name", "Unknown")
        
        return f'''package {package};

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/**
 * Data model converted from TIBCO XSD schema: {schema_name}.
 * Generated by automated migration tool.
 */
public record {class_name}(
    @JsonProperty("id")
    @NotNull(message = "ID is required")
    String id,
    
    @JsonProperty("name")
    @NotBlank(message = "Name is required")
    String name
) {{
    /**
     * Creates a {class_name} with validation.
     */
}}'''
    
    def _fallback_generation(self, state: MigrationState) -> MigrationState:
        """Fallback generation when LLM is not available"""
        logger.info("Using fallback data model generation")
        
        component_inventory = state.get("component_inventory", {})
        project_name = state.get("project_name", "unknown")
        schemas = component_inventory.get("schemas", [])
        
        data_models = []
        base_package = f"com.{project_name.replace('-', '_').replace(' ', '_').lower()}"
        
        for schema in schemas:
            schema_name = schema.get("name", "UnknownSchema")
            class_name = self._to_class_name(schema_name)
            
            data_models.append({
                "schema_name": schema_name,
                "java_class_name": class_name,
                "package": f"{base_package}.model",
                "file_path": f"src/main/java/{base_package.replace('.', '/')}/model/{class_name}.java",
                "content": self._generate_simple_dto(class_name, base_package, schema_name),
                "dependencies": ["jakarta.validation.constraints", "com.fasterxml.jackson.annotation"],
                "usage": f"Data model for {schema_name}"
            })
        
        state["data_models"] = data_models
        state["current_step"] = "data_model_generation"
        
        return state
    
    def _generate_simple_dto(self, class_name: str, base_package: str, schema_name: str) -> str:
        """Generate a simple DTO when schema details are not available"""
        return f'''package {base_package}.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

/**
 * Data model converted from TIBCO XSD schema: {schema_name}.
 * Generated by automated migration tool.
 */
public record {class_name}(
    @JsonProperty("id")
    @NotNull(message = "ID is required")
    String id,
    
    @JsonProperty("name")
    @NotBlank(message = "Name is required")
    String name,
    
    @JsonProperty("value")
    String value
) {{
    /**
     * Creates a {class_name} with validation.
     * Converted from TIBCO XSD schema: {schema_name}
     */
}}'''
    
    def _to_class_name(self, name: str) -> str:
        """Convert name to Java class name convention"""
        # Remove common suffixes and clean up
        cleaned = name.replace("Request", "").replace("Response", "").replace("Type", "").replace(".xsd", "")
        
        # Convert to PascalCase
        words = cleaned.replace("_", " ").replace("-", " ").split()
        class_name = "".join(word.capitalize() for word in words if word)
        
        # Add appropriate suffix based on original name
        if "request" in name.lower():
            class_name += "RequestDTO"
        elif "response" in name.lower():
            class_name += "ResponseDTO"
        elif not class_name.endswith(("DTO", "Model", "Data")):
            class_name += "DTO"
        
        return class_name or "GeneratedDTO"


def data_model_generator_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based data model generation
    """
    generator = DataModelGeneratorAgent()
    return generator.generate_data_models(state)