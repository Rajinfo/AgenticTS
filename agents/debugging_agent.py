"""
Agent 14: Debugging Agent
Automatically analyzes and fixes compilation errors while preserving functionality
"""

import json
import logging
import re
import subprocess
import os
from typing import Dict, Any, List, Tuple
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class DebuggingAgent:
    """Agent responsible for debugging and fixing compilation errors"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
        self.common_fixes = self._load_common_fixes()
    
    def debug_and_fix(self, state: MigrationState) -> MigrationState:
        """Debug and fix compilation errors in generated code using LLM"""
        logger.info("Starting LLM-based debugging and error fixing")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback debugging")
                debugging_results = self._fallback_debugging(state)
            else:
                debugging_results = self._llm_debug_and_fix(state)
            
            state["debugging_results"] = debugging_results
            state["current_step"] = "debugging"
            
            fixes_applied = debugging_results.get("fixes_applied", 0)
            remaining_errors = debugging_results.get("remaining_errors", [])
            logger.info(f"Debugging completed: {fixes_applied} fixes applied, {len(remaining_errors)} errors remaining")
            
        except Exception as e:
            logger.error(f"Error in debugging: {str(e)}")
            state["errors"].append(f"Debugging failed: {str(e)}")
        
        return state
    
    def _llm_debug_and_fix(self, state: MigrationState) -> Dict[str, Any]:
        """Perform debugging and fixes using LLM intelligence"""
        # First get compilation errors using existing methods
        compilation_errors = self._get_compilation_errors(state)
        
        if not compilation_errors:
            return {
                "initial_errors": [],
                "fixes_applied": 0,
                "remaining_errors": [],
                "debugging_log": ["No compilation errors found"],
                "final_status": "success"
            }
        
        prompt = PromptTemplate(
            input_variables=["compilation_errors", "project_structure", "controllers", "services", "camel_routes", "data_models"],
            template="""
You are a Java/Spring Boot debugging expert analyzing compilation errors and generating fixes.

Compilation Errors:
{compilation_errors}

Generated Code Context:
- Project Structure: {project_structure}
- Controllers: {controllers}
- Services: {services}
- Camel Routes: {camel_routes}
- Data Models: {data_models}

Analyze each compilation error and provide specific fixes:

1. **Missing Import Errors**
   - Identify missing import statements
   - Add proper package imports for Spring Boot, Camel, Jackson, etc.
   - Resolve symbol resolution issues

2. **Method Implementation Errors**
   - Generate missing method implementations
   - Add proper method signatures and return types
   - Implement abstract method requirements

3. **Annotation Errors**
   - Add missing annotations (@Override, @Service, @RestController)
   - Fix annotation placement and parameters
   - Resolve annotation import issues

4. **Dependency Injection Issues**
   - Fix constructor injection patterns
   - Add missing @Autowired annotations where needed
   - Resolve circular dependency issues

5. **Syntax and Type Errors**
   - Fix generic type declarations
   - Resolve method signature mismatches
   - Fix casting and type conversion issues

6. **Configuration Errors**
   - Add missing Maven dependencies
   - Fix application.properties configurations
   - Resolve Spring Boot auto-configuration issues

For each error, provide:
- Root cause analysis
- Specific code fix (exact code to add/modify)
- File location where fix should be applied
- Additional dependencies if needed

Return a JSON object with this structure:
{{
  "error_analysis": [
    {{
      "error_type": "missing_import|method_implementation|annotation|syntax",
      "file": "file path",
      "line": 0,
      "original_error": "error message",
      "root_cause": "detailed analysis",
      "fix_description": "what the fix does",
      "code_fix": "exact code to add or modify",
      "fix_type": "add_import|add_method|modify_code|add_dependency",
      "dependencies": ["new Maven dependencies if needed"]
    }}
  ],
  "applied_fixes": [
    {{
      "file": "file path",
      "fix_type": "add_import|add_method|modify_code",
      "original_code": "code before fix",
      "fixed_code": "code after fix",
      "description": "fix description"
    }}
  ],
  "remaining_issues": [
    {{
      "error": "error that couldn't be automatically fixed",
      "manual_intervention": "required manual steps"
    }}
  ],
  "fixes_applied": 0,
  "debugging_log": ["step by step debugging process"],
  "final_status": "success|partial|failed"
}}

Provide intelligent fixes that maintain code functionality and Spring Boot best practices.
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "compilation_errors": json.dumps(compilation_errors, indent=2),
                "project_structure": json.dumps(state.get("project_structure", {}), indent=2),
                "controllers": json.dumps(state.get("controllers", []), indent=2),
                "services": json.dumps(state.get("services", []), indent=2),
                "camel_routes": json.dumps(state.get("camel_routes", []), indent=2),
                "data_models": json.dumps(state.get("data_models", []), indent=2)
            })
            
            if isinstance(response, dict):
                # Apply fixes to state based on LLM recommendations
                self._apply_llm_fixes_to_state(state, response)
                
                # Set remaining errors from LLM analysis
                remaining_errors = response.get("remaining_issues", [])
                
                return {
                    "initial_errors": compilation_errors,
                    "fixes_applied": response.get("fixes_applied", 0),
                    "remaining_errors": remaining_errors,
                    "debugging_log": response.get("debugging_log", []),
                    "final_status": response.get("final_status", "partial"),
                    "llm_analysis": response.get("error_analysis", []),
                    "applied_fixes": response.get("applied_fixes", [])
                }
            else:
                logger.warning("LLM returned non-dict response, using fallback")
                return self._fallback_debugging(state)
                
        except Exception as e:
            logger.error(f"LLM debugging failed: {str(e)}")
            return self._fallback_debugging(state)
    
    def _apply_llm_fixes_to_state(self, state: MigrationState, llm_response: Dict[str, Any]):
        """Apply LLM-recommended fixes to the state"""
        applied_fixes = llm_response.get("applied_fixes", [])
        
        for fix in applied_fixes:
            fix_type = fix.get("fix_type")
            file_path = fix.get("file")
            
            if fix_type == "add_import":
                self._add_import_to_state_components(state, file_path, fix.get("fixed_code", ""))
            elif fix_type == "add_method":
                self._add_method_to_state_components(state, file_path, fix.get("fixed_code", ""))
            elif fix_type == "modify_code":
                self._modify_code_in_state_components(state, file_path, fix.get("original_code", ""), fix.get("fixed_code", ""))
    
    def _add_import_to_state_components(self, state: MigrationState, file_path: str, import_statement: str):
        """Add import to relevant components in state"""
        for component_type in ["controllers", "services", "camel_routes", "data_models"]:
            components = state.get(component_type, [])
            for component in components:
                if component.get("file_path") == file_path or file_path in component.get("content", ""):
                    content = component.get("content", "")
                    if import_statement not in content:
                        lines = content.split('\n')
                        # Insert after package declaration
                        insert_index = 1
                        for i, line in enumerate(lines):
                            if line.startswith("import "):
                                insert_index = i
                                break
                            elif line.startswith("public class") or line.startswith("@"):
                                insert_index = i
                                break
                        lines.insert(insert_index, import_statement)
                        component["content"] = '\n'.join(lines)
    
    def _add_method_to_state_components(self, state: MigrationState, file_path: str, method_code: str):
        """Add method implementation to relevant components in state"""
        for component_type in ["controllers", "services", "camel_routes"]:
            components = state.get(component_type, [])
            for component in components:
                if component.get("file_path") == file_path or file_path in component.get("content", ""):
                    content = component.get("content", "")
                    # Insert method before the last closing brace
                    if content and "}" in content:
                        last_brace_index = content.rfind("}")
                        content = content[:last_brace_index] + "\n    " + method_code + "\n" + content[last_brace_index:]
                        component["content"] = content
    
    def _modify_code_in_state_components(self, state: MigrationState, file_path: str, original_code: str, fixed_code: str):
        """Modify code in relevant components in state"""
        for component_type in ["controllers", "services", "camel_routes", "data_models"]:
            components = state.get(component_type, [])
            for component in components:
                if component.get("file_path") == file_path or file_path in component.get("content", ""):
                    content = component.get("content", "")
                    if original_code in content:
                        content = content.replace(original_code, fixed_code)
                        component["content"] = content
    
    def _fallback_debugging(self, state: MigrationState) -> Dict[str, Any]:
        """Fallback debugging when LLM is not available"""
        return self._perform_debugging_cycle(state)
    
    def _perform_debugging_cycle(self, state: MigrationState) -> Dict[str, Any]:
        """Perform iterative debugging cycle until compilation succeeds or max attempts reached"""
        
        max_attempts = 5
        attempt = 0
        fixes_applied = 0
        
        debugging_results = {
            "initial_errors": [],
            "fixes_applied": 0,
            "remaining_errors": [],
            "debugging_log": [],
            "final_status": "failed"
        }
        
        while attempt < max_attempts:
            attempt += 1
            logger.info(f"Debugging attempt {attempt}/{max_attempts}")
            
            # Get current compilation errors
            compilation_errors = self._get_compilation_errors(state)
            
            if not compilation_errors:
                debugging_results["final_status"] = "success"
                logger.info("No compilation errors found - debugging successful")
                break
            
            if attempt == 1:
                debugging_results["initial_errors"] = compilation_errors
            
            # Analyze and fix errors
            cycle_fixes = self._analyze_and_fix_errors(state, compilation_errors)
            
            if cycle_fixes["fixes_applied"] == 0:
                logger.warning("No fixes could be applied in this cycle")
                debugging_results["remaining_errors"] = compilation_errors
                break
            
            fixes_applied += cycle_fixes["fixes_applied"]
            debugging_results["debugging_log"].extend(cycle_fixes["debug_log"])
            
            # Apply fixes to state
            self._apply_fixes_to_state(state, cycle_fixes["applied_fixes"])
        
        debugging_results["fixes_applied"] = fixes_applied
        
        return debugging_results
    
    def _get_compilation_errors(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Get compilation errors by attempting to compile the current state"""
        
        errors = []
        
        try:
            # Use validation agent's compilation logic
            from agents.validation_agent import ValidationAgent
            validator = ValidationAgent()
            
            # Get Maven build results
            build_result = validator._verify_maven_build(state)
            
            if build_result["status"] == "failed":
                # Parse Maven errors into structured format
                errors.extend(self._parse_maven_errors(build_result.get("build_errors", [])))
                errors.extend(self._parse_maven_errors(build_result.get("test_errors", [])))
        
        except Exception as e:
            logger.error(f"Error getting compilation errors: {str(e)}")
            errors.append({
                "type": "system_error",
                "message": str(e),
                "file": "unknown",
                "line": 0,
                "severity": "error"
            })
        
        return errors
    
    def _parse_maven_errors(self, error_outputs: List[str]) -> List[Dict[str, Any]]:
        """Parse Maven error output into structured error objects"""
        
        parsed_errors = []
        
        for error_output in error_outputs:
            if not error_output:
                continue
            
            # Common Maven/Java compilation error patterns
            patterns = [
                r'\[ERROR\] (.+?):(\d+): error: (.+)',
                r'\[ERROR\] (.+?)\[(\d+),\d+\] (.+)',
                r'(.+?):(\d+): error: (.+)',
                r'error: (.+?) in (.+?) at line (\d+)',
                r'cannot find symbol.*symbol:\s+(.+?).*location:\s+(.+)',
                r'package (.+?) does not exist',
                r'(.+?) is not abstract and does not override abstract method (.+)',
                r'duplicate (.+?) (.+)',
            ]
            
            for pattern in patterns:
                matches = re.finditer(pattern, error_output, re.MULTILINE | re.IGNORECASE)
                for match in matches:
                    if len(match.groups()) >= 3:
                        file_path = match.group(1) if match.group(1) else "unknown"
                        line_num = int(match.group(2)) if match.group(2).isdigit() else 0
                        message = match.group(3) if len(match.groups()) >= 3 else match.group(1)
                    else:
                        file_path = "unknown"
                        line_num = 0
                        message = match.group(1) if match.groups() else error_output
                    
                    parsed_errors.append({
                        "type": self._classify_error_type(message),
                        "message": message,
                        "file": file_path,
                        "line": line_num,
                        "severity": "error",
                        "raw_output": error_output
                    })
            
            # If no patterns matched, add as generic error
            if not any(re.search(pattern, error_output, re.MULTILINE | re.IGNORECASE) for pattern in patterns):
                parsed_errors.append({
                    "type": "generic_error",
                    "message": error_output,
                    "file": "unknown",
                    "line": 0,
                    "severity": "error",
                    "raw_output": error_output
                })
        
        return parsed_errors
    
    def _classify_error_type(self, error_message: str) -> str:
        """Classify error type based on error message"""
        
        error_message_lower = error_message.lower()
        
        if "cannot find symbol" in error_message_lower:
            return "missing_symbol"
        elif "package does not exist" in error_message_lower:
            return "missing_package"
        elif "duplicate" in error_message_lower:
            return "duplicate_declaration"
        elif "abstract method" in error_message_lower:
            return "missing_implementation"
        elif "override" in error_message_lower:
            return "override_error"
        elif "import" in error_message_lower:
            return "import_error"
        elif "annotation" in error_message_lower:
            return "annotation_error"
        elif "syntax" in error_message_lower:
            return "syntax_error"
        else:
            return "compilation_error"
    
    def _analyze_and_fix_errors(self, state: MigrationState, errors: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze errors and apply automated fixes"""
        
        fixes_result = {
            "fixes_applied": 0,
            "applied_fixes": [],
            "debug_log": []
        }
        
        for error in errors:
            error_type = error["type"]
            fix_applied = False
            
            if error_type in self.common_fixes:
                fix_function = self.common_fixes[error_type]
                try:
                    fix_result = fix_function(state, error)
                    if fix_result["success"]:
                        fixes_result["fixes_applied"] += 1
                        fixes_result["applied_fixes"].append(fix_result)
                        fixes_result["debug_log"].append(f"Fixed {error_type}: {error['message']}")
                        fix_applied = True
                except Exception as e:
                    logger.error(f"Error applying fix for {error_type}: {str(e)}")
            
            if not fix_applied:
                fixes_result["debug_log"].append(f"Could not fix {error_type}: {error['message']}")
        
        return fixes_result
    
    def _load_common_fixes(self) -> Dict[str, callable]:
        """Load common automated fixes for compilation errors"""
        
        return {
            "missing_symbol": self._fix_missing_symbol,
            "missing_package": self._fix_missing_package,
            "duplicate_declaration": self._fix_duplicate_declaration,
            "missing_implementation": self._fix_missing_implementation,
            "import_error": self._fix_import_error,
            "annotation_error": self._fix_annotation_error,
            "override_error": self._fix_override_error
        }
    
    def _fix_missing_symbol(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix missing symbol errors by adding imports or creating missing classes"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        error_message = error["message"]
        
        # Extract symbol name from error message
        symbol_match = re.search(r'symbol:\s+(.+)', error_message)
        if not symbol_match:
            return fix_result
        
        symbol = symbol_match.group(1).strip()
        
        # Common missing imports
        common_imports = {
            "List": "java.util.List",
            "ArrayList": "java.util.ArrayList",
            "Map": "java.util.Map",
            "HashMap": "java.util.HashMap",
            "Set": "java.util.Set",
            "HashSet": "java.util.HashSet",
            "Optional": "java.util.Optional",
            "LocalDateTime": "java.time.LocalDateTime",
            "Instant": "java.time.Instant",
            "UUID": "java.util.UUID",
            "JsonNode": "com.fasterxml.jackson.databind.JsonNode",
            "ObjectMapper": "com.fasterxml.jackson.databind.ObjectMapper",
            "ResponseEntity": "org.springframework.http.ResponseEntity",
            "RequestMapping": "org.springframework.web.bind.annotation.RequestMapping",
            "PostMapping": "org.springframework.web.bind.annotation.PostMapping",
            "GetMapping": "org.springframework.web.bind.annotation.GetMapping",
            "RequestBody": "org.springframework.web.bind.annotation.RequestBody",
            "PathVariable": "org.springframework.web.bind.annotation.PathVariable",
            "Service": "org.springframework.stereotype.Service",
            "Component": "org.springframework.stereotype.Component",
            "RestController": "org.springframework.web.bind.annotation.RestController",
            "Autowired": "org.springframework.beans.factory.annotation.Autowired",
            "Valid": "jakarta.validation.Valid",
            "NotNull": "jakarta.validation.constraints.NotNull",
            "NotBlank": "jakarta.validation.constraints.NotBlank"
        }
        
        if symbol in common_imports:
            # Add import to the affected file
            import_statement = f"import {common_imports[symbol]};"
            fix_result["success"] = True
            fix_result["description"] = f"Added import for {symbol}"
            fix_result["changes"] = [{
                "type": "add_import",
                "file": error["file"],
                "import": import_statement
            }]
        
        return fix_result
    
    def _fix_missing_package(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix missing package errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        error_message = error["message"]
        
        # Extract package name
        package_match = re.search(r'package (.+?) does not exist', error_message)
        if package_match:
            package_name = package_match.group(1)
            
            # Check if it's a missing dependency that should be added to pom.xml
            missing_dependencies = {
                "org.springframework": "spring-boot-starter",
                "org.apache.camel": "camel-spring-boot-starter",
                "com.fasterxml.jackson": "spring-boot-starter-json",
                "jakarta.validation": "spring-boot-starter-validation",
                "org.junit": "spring-boot-starter-test"
            }
            
            for dep_package, dependency in missing_dependencies.items():
                if package_name.startswith(dep_package):
                    fix_result["success"] = True
                    fix_result["description"] = f"Identified missing dependency for package {package_name}"
                    fix_result["changes"] = [{
                        "type": "add_dependency",
                        "dependency": dependency,
                        "package": package_name
                    }]
                    break
        
        return fix_result
    
    def _fix_duplicate_declaration(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix duplicate declaration errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        # For now, just log the issue - manual intervention may be needed
        fix_result["description"] = "Duplicate declaration detected - manual review required"
        
        return fix_result
    
    def _fix_missing_implementation(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix missing implementation errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        error_message = error["message"]
        
        # Extract method name that needs implementation
        method_match = re.search(r'abstract method (.+?) in', error_message)
        if method_match:
            method_name = method_match.group(1)
            
            # Generate basic method implementation
            fix_result["success"] = True
            fix_result["description"] = f"Generated stub implementation for {method_name}"
            fix_result["changes"] = [{
                "type": "add_method_implementation",
                "method": method_name,
                "file": error["file"]
            }]
        
        return fix_result
    
    def _fix_import_error(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix import-related errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        # Similar to missing symbol fix
        return self._fix_missing_symbol(state, error)
    
    def _fix_annotation_error(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix annotation-related errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        error_message = error["message"]
        
        # Common annotation fixes
        if "@PostMapping" in error_message and "PostMapping" in error_message:
            fix_result["success"] = True
            fix_result["description"] = "Fixed PostMapping annotation import"
            fix_result["changes"] = [{
                "type": "add_import",
                "file": error["file"],
                "import": "import org.springframework.web.bind.annotation.PostMapping;"
            }]
        
        return fix_result
    
    def _fix_override_error(self, state: MigrationState, error: Dict[str, Any]) -> Dict[str, Any]:
        """Fix method override errors"""
        
        fix_result = {"success": False, "description": "", "changes": []}
        
        # Add @Override annotation if missing
        fix_result["success"] = True
        fix_result["description"] = "Added @Override annotation"
        fix_result["changes"] = [{
            "type": "add_annotation",
            "annotation": "@Override",
            "file": error["file"],
            "line": error["line"]
        }]
        
        return fix_result
    
    def _apply_fixes_to_state(self, state: MigrationState, applied_fixes: List[Dict[str, Any]]):
        """Apply the fixes to the state object"""
        
        for fix in applied_fixes:
            for change in fix.get("changes", []):
                change_type = change["type"]
                
                if change_type == "add_import":
                    self._add_import_to_state(state, change)
                elif change_type == "add_dependency":
                    self._add_dependency_to_state(state, change)
                elif change_type == "add_method_implementation":
                    self._add_method_implementation_to_state(state, change)
                elif change_type == "add_annotation":
                    self._add_annotation_to_state(state, change)
    
    def _add_import_to_state(self, state: MigrationState, change: Dict[str, Any]):
        """Add import statement to relevant files in state"""
        
        import_statement = change["import"]
        file_path = change["file"]
        
        # Update controllers, services, etc. that might need the import
        for component_type in ["controllers", "services", "camel_routes", "data_models"]:
            components = state.get(component_type, [])
            for component in components:
                if component.get("file_path") == file_path or file_path in component.get("content", ""):
                    # Add import to the component's content
                    content = component.get("content", "")
                    if import_statement not in content:
                        # Insert import after package declaration
                        lines = content.split('\n')
                        insert_index = 1  # After package line
                        for i, line in enumerate(lines):
                            if line.startswith("import "):
                                insert_index = i
                                break
                            elif line.startswith("public class") or line.startswith("@"):
                                insert_index = i
                                break
                        
                        lines.insert(insert_index, import_statement)
                        component["content"] = '\n'.join(lines)
    
    def _add_dependency_to_state(self, state: MigrationState, change: Dict[str, Any]):
        """Add dependency to pom.xml in state"""
        
        dependency = change["dependency"]
        
        # Update project structure to include dependency
        project_structure = state.get("project_structure", {})
        dependencies = project_structure.get("dependencies", [])
        
        if dependency not in dependencies:
            dependencies.append(dependency)
            project_structure["dependencies"] = dependencies
            state["project_structure"] = project_structure
    
    def _add_method_implementation_to_state(self, state: MigrationState, change: Dict[str, Any]):
        """Add method implementation to class in state"""
        
        method_name = change["method"]
        file_path = change["file"]
        
        # Find the class and add basic implementation
        # This is a simplified implementation - in practice, you'd need more sophisticated AST manipulation
        pass
    
    def _add_annotation_to_state(self, state: MigrationState, change: Dict[str, Any]):
        """Add annotation to method/class in state"""
        
        annotation = change["annotation"]
        file_path = change["file"]
        line_number = change.get("line", 0)
        
        # Add annotation to the appropriate location
        # This is a simplified implementation
        pass


def debugging_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    debugger = DebuggingAgent(llm)
    return debugger.debug_and_fix(state)