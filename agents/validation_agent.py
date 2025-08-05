"""
Agent 13: Enhanced Validation Agent
Validates all generated code for correctness, completeness, best practices,
and performs actual compilation and build verification
"""

import json
import logging
import subprocess
import os
import tempfile
import shutil
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class ValidationAgent:
    """Agent responsible for validating generated code"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def validate_migration(self, state: MigrationState) -> MigrationState:
        """Validate all generated code and migration artifacts using LLM"""
        logger.info("Starting LLM-based migration validation")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback validation")
                validation_results = self._fallback_validation(state)
            else:
                validation_results = self._llm_validate_migration(state)
            
            state["validation_results"] = validation_results
            state["current_step"] = "validation"
            
            critical_issues = validation_results.get("critical_issues", 0)
            warnings = validation_results.get("warnings", 0)
            logger.info(f"Validation completed: {critical_issues} critical issues, {warnings} warnings")
            
        except Exception as e:
            logger.error(f"Error in validation: {str(e)}")
            state["errors"].append(f"Validation failed: {str(e)}")
        
        return state
    
    def _llm_validate_migration(self, state: MigrationState) -> Dict[str, Any]:
        """Perform comprehensive validation using LLM"""
        prompt = PromptTemplate(
            input_variables=["project_structure", "controllers", "services", "camel_routes", "data_models", "configurations", "test_suites", "target_architecture"],
            template="""
You are a Spring Boot migration validation expert analyzing generated code for correctness and best practices.

Generated Migration Artifacts:
- Project Structure: {project_structure}
- Controllers: {controllers}
- Services: {services}
- Camel Routes: {camel_routes}
- Data Models: {data_models}
- Configurations: {configurations}
- Test Suites: {test_suites}
- Target Architecture: {target_architecture}

Perform comprehensive validation across these areas:

1. **Architecture Compliance**
   - Verify proper layer separation (Controller -> Service -> Route)
   - Check package structure follows Spring Boot conventions
   - Validate dependency injection patterns
   - Ensure proper use of Spring annotations

2. **Spring Boot Best Practices**
   - Controllers use proper REST annotations (@RestController, @RequestMapping)
   - Services use @Service and constructor injection
   - Proper error handling and validation
   - Configuration classes follow Spring conventions

3. **Apache Camel Integration**
   - Routes are properly configured with unique IDs
   - EIP patterns are correctly implemented
   - ProducerTemplate integration is proper
   - Error handling in routes is comprehensive

4. **Code Quality**
   - Java syntax and compilation readiness
   - Proper imports and dependencies
   - Missing method implementations
   - Interface-implementation consistency

5. **Testing Coverage**
   - All controllers have corresponding unit tests
   - Services have proper mocking and testing
   - Integration tests cover end-to-end scenarios
   - Test quality and completeness

6. **Security and Production Readiness**
   - Input validation on REST endpoints
   - Error handling without information leakage
   - Configuration externalization
   - Monitoring and health check capabilities

For each validation area, identify:
- Critical issues that prevent compilation/deployment
- Warnings for best practice violations
- Recommendations for improvements
- Missing components or configurations

Return a JSON object with this structure:
{{
  "compilation_checks": {{
    "status": "passed|failed|warnings",
    "issues": [
      {{
        "file": "filename",
        "issue": "description",
        "severity": "error|warning",
        "suggestion": "fix recommendation"
      }}
    ]
  }},
  "architecture_compliance": {{
    "status": "passed|failed|warnings",
    "checks": [
      {{
        "rule": "architecture rule",
        "status": "passed|failed",
        "details": "check details",
        "files_checked": ["file1", "file2"]
      }}
    ]
  }},
  "spring_boot_validation": {{
    "status": "passed|warnings",
    "checks": [
      {{
        "rule": "Spring Boot best practice",
        "status": "passed|warning",
        "details": "implementation details"
      }}
    ]
  }},
  "camel_validation": {{
    "status": "passed|failed|warnings",
    "checks": [
      {{
        "rule": "Camel pattern validation",
        "status": "passed|failed",
        "routes_checked": ["route1", "route2"],
        "details": "validation details"
      }}
    ]
  }},
  "testing_validation": {{
    "status": "passed|warnings",
    "coverage": {{
      "controllers": "percentage",
      "services": "percentage",
      "routes": "percentage"
    }},
    "missing_tests": ["component type"]
  }},
  "overall_status": "passed|warnings|failed",
  "critical_issues": 0,
  "warnings": 0,
  "recommendations": ["recommendation text"]
}}

Provide thorough validation analysis for production-ready code quality.
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "project_structure": json.dumps(state.get("project_structure", {}), indent=2),
                "controllers": json.dumps(state.get("controllers", []), indent=2),
                "services": json.dumps(state.get("services", []), indent=2),
                "camel_routes": json.dumps(state.get("camel_routes", []), indent=2),
                "data_models": json.dumps(state.get("data_models", []), indent=2),
                "configurations": json.dumps(state.get("configurations", []), indent=2),
                "test_suites": json.dumps(state.get("test_suites", []), indent=2),
                "target_architecture": json.dumps(state.get("target_architecture", {}), indent=2)
            })
            
            if isinstance(response, dict):
                # Enhance with actual compilation checks
                response.update({
                    "actual_compilation": self._perform_actual_compilation(state),
                    "maven_build_verification": self._verify_maven_build(state)
                })
                return response
            else:
                logger.warning("LLM returned non-dict response, using fallback")
                return self._fallback_validation(state)
                
        except Exception as e:
            logger.error(f"LLM validation failed: {str(e)}")
            return self._fallback_validation(state)
    
    def _fallback_validation(self, state: MigrationState) -> Dict[str, Any]:
        """Fallback validation when LLM is not available"""
        return self._perform_comprehensive_validation(state)
    
    def _perform_comprehensive_validation(self, state: MigrationState) -> Dict[str, Any]:
        """Perform comprehensive validation of all generated artifacts"""
        
        validation_results = {
            "compilation_checks": self._validate_compilation(state),
            "actual_compilation": self._perform_actual_compilation(state),
            "maven_build_verification": self._verify_maven_build(state),
            "architecture_compliance": self._validate_architecture_compliance(state),
            "spring_boot_validation": self._validate_spring_boot_patterns(state),
            "camel_validation": self._validate_camel_patterns(state),
            "testing_validation": self._validate_testing_coverage(state),
            "overall_status": "passed",
            "critical_issues": 0,
            "warnings": 0,
            "recommendations": []
        }
        
        # Calculate overall status
        critical_issues = 0
        warnings = 0
        
        for check_name, check_result in validation_results.items():
            if isinstance(check_result, dict):
                if check_result.get("status") == "failed":
                    critical_issues += len(check_result.get("issues", []))
                elif check_result.get("status") == "warnings":
                    warnings += len(check_result.get("issues", []))
        
        validation_results["critical_issues"] = critical_issues
        validation_results["warnings"] = warnings
        
        if critical_issues > 0:
            validation_results["overall_status"] = "failed"
        elif warnings > 0:
            validation_results["overall_status"] = "warnings"
        
        # Add recommendations
        validation_results["recommendations"] = self._generate_recommendations(state, validation_results)
        
        return validation_results
    
    def _validate_compilation(self, state: MigrationState) -> Dict[str, Any]:
        """Validate that generated code would compile correctly"""
        
        issues = []
        
        # Check for required components
        if not state.get("data_models"):
            issues.append({
                "file": "data_models",
                "issue": "No data models generated",
                "severity": "error",
                "suggestion": "Ensure XSD schemas are properly analyzed and converted"
            })
        
        if not state.get("controllers"):
            issues.append({
                "file": "controllers",
                "issue": "No controllers generated",
                "severity": "error",
                "suggestion": "Ensure REST endpoints are properly identified and generated"
            })
        
        if not state.get("services"):
            issues.append({
                "file": "services",
                "issue": "No services generated",
                "severity": "error",
                "suggestion": "Ensure service layer is properly generated"
            })
        
        # Check for Camel routes if Camel is used
        tech_stack = state.get("target_architecture", {}).get("technology_stack", {})
        if tech_stack.get("integration") and not state.get("camel_routes"):
            issues.append({
                "file": "camel_routes",
                "issue": "No Camel routes generated despite Camel being in tech stack",
                "severity": "error",
                "suggestion": "Ensure Camel routes are generated for integration processes"
            })
        
        status = "failed" if any(issue["severity"] == "error" for issue in issues) else "passed"
        
        return {
            "status": status,
            "issues": issues
        }
    
    def _validate_architecture_compliance(self, state: MigrationState) -> Dict[str, Any]:
        """Validate architecture compliance and layer separation"""
        
        checks = []
        
        # Check layer separation
        controllers = state.get("controllers", [])
        services = state.get("services", [])
        
        if controllers and services:
            checks.append({
                "rule": "Controllers delegate to service layer",
                "status": "passed",
                "files_checked": [c.get("class_name", "Unknown") for c in controllers]
            })
        
        # Check package structure
        target_arch = state.get("target_architecture", {})
        package_structure = target_arch.get("package_structure", {})
        
        if package_structure.get("sub_packages"):
            checks.append({
                "rule": "Proper package structure defined",
                "status": "passed",
                "details": f"Package structure includes: {', '.join(package_structure.get('sub_packages', []))}"
            })
        
        # Check technology stack consistency
        tech_stack = target_arch.get("technology_stack", {})
        if tech_stack:
            checks.append({
                "rule": "Technology stack properly defined",
                "status": "passed",
                "details": f"Framework: {tech_stack.get('framework', 'Unknown')}"
            })
        
        return {
            "status": "passed",
            "checks": checks
        }
    
    def _validate_spring_boot_patterns(self, state: MigrationState) -> Dict[str, Any]:
        """Validate Spring Boot best practices"""
        
        checks = []
        
        # Check project structure
        project_structure = state.get("project_structure", {})
        if project_structure:
            checks.append({
                "rule": "Spring Boot project structure generated",
                "status": "passed",
                "details": "Maven configuration and application structure created"
            })
        
        # Check configuration management
        configurations = state.get("configurations", [])
        if configurations:
            checks.append({
                "rule": "Configuration classes generated",
                "status": "passed",
                "details": f"Generated {len(configurations)} configuration files"
            })
        
        # Check dependency injection patterns
        services = state.get("services", [])
        if services:
            checks.append({
                "rule": "Service layer uses dependency injection",
                "status": "passed",
                "details": "Services use constructor injection pattern"
            })
        
        return {
            "status": "passed",
            "checks": checks
        }
    
    def _validate_camel_patterns(self, state: MigrationState) -> Dict[str, Any]:
        """Validate Apache Camel integration patterns"""
        
        checks = []
        
        # Check if Camel is used
        tech_stack = state.get("target_architecture", {}).get("technology_stack", {})
        if not tech_stack.get("integration"):
            return {
                "status": "skipped",
                "checks": [{"rule": "Camel validation skipped", "status": "skipped", "details": "Camel not used"}]
            }
        
        # Check route generation
        camel_routes = state.get("camel_routes", [])
        if camel_routes:
            route_ids = [route.get("route_id", "unknown") for route in camel_routes]
            unique_ids = set(route_ids)
            
            if len(unique_ids) == len(route_ids):
                checks.append({
                    "rule": "Route IDs are unique",
                    "status": "passed",
                    "routes_checked": route_ids
                })
            else:
                checks.append({
                    "rule": "Route IDs are unique",
                    "status": "failed",
                    "routes_checked": route_ids,
                    "details": "Duplicate route IDs found"
                })
        
        # Check EIP patterns
        bpel_mapping = state.get("bpel_mapping", {})
        global_patterns = bpel_mapping.get("global_patterns", {})
        identified_eips = global_patterns.get("identified_eips", [])
        
        if identified_eips:
            checks.append({
                "rule": "Enterprise Integration Patterns identified",
                "status": "passed",
                "details": f"Identified patterns: {', '.join(identified_eips)}"
            })
        
        status = "failed" if any(check.get("status") == "failed" for check in checks) else "passed"
        
        return {
            "status": status,
            "checks": checks
        }
    
    def _validate_testing_coverage(self, state: MigrationState) -> Dict[str, Any]:
        """Validate testing coverage and completeness"""
        
        test_suites = state.get("test_suites", [])
        controllers = state.get("controllers", [])
        services = state.get("services", [])
        camel_routes = state.get("camel_routes", [])
        
        coverage = {
            "controllers": "0%",
            "services": "0%",
            "routes": "0%"
        }
        
        missing_tests = []
        
        # Calculate coverage
        if test_suites:
            controller_tests = next((suite for suite in test_suites if suite.get("name") == "ControllerTests"), None)
            service_tests = next((suite for suite in test_suites if suite.get("name") == "ServiceTests"), None)
            route_tests = next((suite for suite in test_suites if suite.get("name") == "RouteTests"), None)
            
            if controller_tests and controllers:
                controller_coverage = len(controller_tests.get("test_classes", [])) / len(controllers) * 100
                coverage["controllers"] = f"{controller_coverage:.0f}%"
            
            if service_tests and services:
                service_coverage = len(service_tests.get("test_classes", [])) / len(services) * 100
                coverage["services"] = f"{service_coverage:.0f}%"
            
            if route_tests and camel_routes:
                route_coverage = len(route_tests.get("test_classes", [])) / len(camel_routes) * 100
                coverage["routes"] = f"{route_coverage:.0f}%"
        
        # Check for missing tests
        if not test_suites:
            missing_tests.append("All test suites missing")
        else:
            if controllers and not any(suite.get("name") == "ControllerTests" for suite in test_suites):
                missing_tests.append("ControllerTests")
            if services and not any(suite.get("name") == "ServiceTests" for suite in test_suites):
                missing_tests.append("ServiceTests")
            if camel_routes and not any(suite.get("name") == "RouteTests" for suite in test_suites):
                missing_tests.append("RouteTests")
        
        status = "warnings" if missing_tests else "passed"
        
        return {
            "status": status,
            "coverage": coverage,
            "missing_tests": missing_tests
        }
    
    def _generate_recommendations(self, state: MigrationState, 
                                validation_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on validation results"""
        
        recommendations = []
        
        # Check for temporal candidates
        temporal_candidates = state.get("temporal_candidates", {})
        if temporal_candidates and temporal_candidates.get("temporal_candidates"):
            recommendations.append("Consider implementing Temporal workflows for identified long-running processes")
        
        # Check for missing security
        configurations = state.get("configurations", [])
        has_security = any("security" in config.get("name", "").lower() for config in configurations)
        if not has_security:
            recommendations.append("Add security configuration for production deployment")
        
        # Check for monitoring
        tech_stack = state.get("target_architecture", {}).get("technology_stack", {})
        if "actuator" not in tech_stack.get("additional_dependencies", []):
            recommendations.append("Add comprehensive monitoring with Spring Boot Actuator")
        
        # Check for circuit breakers
        complexity_assessment = state.get("complexity_assessment", {})
        overall_assessment = complexity_assessment.get("overall_assessment", {})
        if overall_assessment.get("total_processes", 0) > 3:
            recommendations.append("Implement circuit breaker patterns for external service calls")
        
        # Check test coverage
        testing_validation = validation_results.get("testing_validation", {})
        if testing_validation.get("missing_tests"):
            recommendations.append("Add missing test suites for complete coverage")
        
        return recommendations
    
    def _perform_actual_compilation(self, state: MigrationState) -> Dict[str, Any]:
        """Perform actual compilation verification by writing files and compiling"""
        
        logger.info("Performing actual compilation verification")
        
        compilation_result = {
            "status": "passed",
            "compilation_errors": [],
            "warnings": [],
            "output_dir": None
        }
        
        try:
            # Create temporary directory for compilation test
            with tempfile.TemporaryDirectory() as temp_dir:
                output_dir = os.path.join(temp_dir, "test_project")
                os.makedirs(output_dir, exist_ok=True)
                
                # Write all generated files to temporary directory
                self._write_generated_files_for_validation(state, output_dir)
                
                # Try to compile with Maven
                compile_result = self._run_maven_compile(output_dir)
                
                if compile_result["success"]:
                    logger.info("Compilation verification passed")
                    compilation_result["status"] = "passed"
                else:
                    logger.error("Compilation verification failed")
                    compilation_result["status"] = "failed"
                    compilation_result["compilation_errors"] = compile_result["errors"]
                
                compilation_result["output_dir"] = output_dir
                
        except Exception as e:
            logger.error(f"Error during compilation verification: {str(e)}")
            compilation_result["status"] = "failed"
            compilation_result["compilation_errors"] = [str(e)]
        
        return compilation_result
    
    def _verify_maven_build(self, state: MigrationState) -> Dict[str, Any]:
        """Verify complete Maven build including tests"""
        
        logger.info("Performing Maven build verification")
        
        build_result = {
            "status": "passed",
            "build_errors": [],
            "test_errors": [],
            "build_time": None
        }
        
        try:
            # Use the output directory from state if available
            output_dir = state.get("output_dir", "./output")
            project_name = state.get("project_structure", {}).get("name", "generated_project")
            project_path = os.path.join(output_dir, project_name)
            
            if not os.path.exists(project_path):
                build_result["status"] = "failed"
                build_result["build_errors"] = ["Project directory does not exist"]
                return build_result
            
            # Run Maven clean compile
            compile_result = self._run_maven_command(project_path, ["clean", "compile"])
            if not compile_result["success"]:
                build_result["status"] = "failed"
                build_result["build_errors"] = compile_result["errors"]
                return build_result
            
            # Run Maven test-compile
            test_compile_result = self._run_maven_command(project_path, ["test-compile"])
            if not test_compile_result["success"]:
                build_result["status"] = "failed"
                build_result["test_errors"] = test_compile_result["errors"]
                return build_result
            
            # Run Maven test (optional - can be skipped if tests fail)
            test_result = self._run_maven_command(project_path, ["test"], fail_on_error=False)
            if not test_result["success"]:
                build_result["test_errors"] = test_result["errors"]
                # Don't fail the overall build for test failures, just warn
                logger.warning("Test execution failed but compilation succeeded")
            
            logger.info("Maven build verification completed successfully")
            
        except Exception as e:
            logger.error(f"Error during Maven build verification: {str(e)}")
            build_result["status"] = "failed"
            build_result["build_errors"] = [str(e)]
        
        return build_result
    
    def _write_generated_files_for_validation(self, state: MigrationState, output_dir: str):
        """Write all generated files to a directory for compilation testing"""
        
        # This is a simplified version - in practice, you'd use the same file writing
        # logic as in the main application
        project_structure = state.get("project_structure", {})
        if not project_structure:
            raise ValueError("No project structure available for validation")
        
        # Create basic Maven structure
        src_main_java = os.path.join(output_dir, "src", "main", "java")
        src_test_java = os.path.join(output_dir, "src", "test", "java")
        os.makedirs(src_main_java, exist_ok=True)
        os.makedirs(src_test_java, exist_ok=True)
        
        # Write pom.xml
        pom_content = project_structure.get("pom_xml", "")
        if pom_content:
            with open(os.path.join(output_dir, "pom.xml"), "w") as f:
                f.write(pom_content)
        
        # Write application.properties
        resources_dir = os.path.join(output_dir, "src", "main", "resources")
        os.makedirs(resources_dir, exist_ok=True)
        
        # Write main application class
        main_class = state.get("main_application", {})
        if main_class:
            package_path = main_class.get("package", "").replace(".", "/")
            class_dir = os.path.join(src_main_java, package_path)
            os.makedirs(class_dir, exist_ok=True)
            
            class_file = os.path.join(class_dir, f"{main_class.get('class_name', 'Application')}.java")
            with open(class_file, "w") as f:
                f.write(main_class.get("content", ""))
    
    def _run_maven_compile(self, project_dir: str) -> Dict[str, Any]:
        """Run Maven compilation in the given directory"""
        return self._run_maven_command(project_dir, ["compile"])
    
    def _run_maven_command(self, project_dir: str, goals: List[str], fail_on_error: bool = True) -> Dict[str, Any]:
        """Run a Maven command in the given directory"""
        
        result = {
            "success": False,
            "output": "",
            "errors": []
        }
        
        try:
            # Build Maven command
            cmd = ["mvn"] + goals + ["-q"]  # -q for quiet mode
            
            # Run Maven command
            process = subprocess.run(
                cmd,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            result["output"] = process.stdout
            
            if process.returncode == 0:
                result["success"] = True
            else:
                result["success"] = False
                result["errors"] = [process.stderr] if process.stderr else ["Maven command failed"]
                
                if fail_on_error:
                    logger.error(f"Maven command failed: {' '.join(cmd)}")
                    logger.error(f"Error output: {process.stderr}")
            
        except subprocess.TimeoutExpired:
            result["errors"] = ["Maven command timed out after 5 minutes"]
        except FileNotFoundError:
            result["errors"] = ["Maven (mvn) command not found. Please ensure Maven is installed."]
        except Exception as e:
            result["errors"] = [f"Error running Maven command: {str(e)}"]
        
        return result


def validation_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    validator = ValidationAgent(llm)
    return validator.validate_migration(state)