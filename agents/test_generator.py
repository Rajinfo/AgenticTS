"""
Agent 12: Test Generator
Generates comprehensive test suites for Spring Boot and Apache Camel applications
"""

import json
import logging
from typing import Dict, Any, List
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from migration_state import MigrationState

logger = logging.getLogger(__name__)


class TestGeneratorAgent:
    """Agent responsible for generating comprehensive test suites"""
    
    def __init__(self, llm=None):
        self.llm = llm
        self.parser = JsonOutputParser()
    
    def generate_tests(self, state: MigrationState) -> MigrationState:
        """Generate comprehensive test suites using LLM"""
        logger.info("Starting LLM-based test generation")
        
        try:
            if not self.llm:
                logger.warning("No LLM available, using fallback generation")
                test_suites = self._fallback_generation(state)
            else:
                test_suites = self._llm_generate_tests(state)
            
            state["test_suites"] = test_suites
            state["current_step"] = "test_generation"
            
            total_tests = sum(len(suite.get("test_classes", [])) for suite in test_suites)
            logger.info(f"Generated {len(test_suites)} test suites with {total_tests} test classes")
            
        except Exception as e:
            logger.error(f"Error in test generation: {str(e)}")
            state["errors"].append(f"Test generation failed: {str(e)}")
        
        return state
    
    def _llm_generate_tests(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Generate test suites using LLM"""
        controllers = state["controllers"]
        services = state["services"]
        camel_routes = state["camel_routes"]
        data_models = state["data_models"]
        target_architecture = state["target_architecture"]
        project_name = state["project_name"]
        
        prompt = PromptTemplate(
            input_variables=["controllers", "services", "camel_routes", "data_models", "target_architecture", "project_name"],
            template="""
You are a Spring Boot testing expert generating comprehensive test suites for a TIBCO to Spring Boot migration.

Project Context:
- Project Name: {project_name}
- Target Architecture: {target_architecture}
- Controllers: {controllers}
- Services: {services}
- Camel Routes: {camel_routes}
- Data Models: {data_models}

Generate comprehensive test suites including:

1. **Unit Tests for Controllers**
   - @WebMvcTest with MockMvc
   - Mock service dependencies
   - Test valid/invalid requests
   - Verify HTTP status codes and responses
   - Include JSON request/response validation

2. **Unit Tests for Services**
   - @ExtendWith(MockitoExtension.class)
   - Mock ProducerTemplate for Camel integration
   - Test business logic validation
   - Test error handling scenarios
   - Verify service method behavior

3. **Unit Tests for Camel Routes**
   - @CamelSpringBootTest
   - Test route behavior with mock endpoints
   - Verify message transformation
   - Test error handling in routes
   - Validate routing logic

4. **Integration Tests**
   - @SpringBootTest with TestRestTemplate
   - WireMock for external service mocking
   - End-to-end testing scenarios
   - Test complete request-response cycles
   - Verify external service interactions

For each test class, generate:
- Complete Java test code with proper imports
- Meaningful test method names following naming conventions
- Proper setup and teardown methods
- Assert statements with clear validations
- Mock configurations and test data builders
- Error scenario testing

Return a JSON array of test suite objects with this structure:
{{
  "name": "TestSuiteName",
  "type": "unit|integration",
  "description": "Test suite description",
  "test_classes": [
    {{
      "class_name": "TestClassName",
      "file_path": "src/test/java/package/path/TestClassName.java",
      "content": "complete Java test class code",
      "test_methods": ["methodName1", "methodName2"],
      "dependencies": ["@WebMvcTest", "MockMvc", "MockBean"]
    }}
  ]
}}

Generate production-ready, comprehensive test suites with high code coverage.
"""
        )
        
        try:
            chain = prompt | self.llm | self.parser
            response = chain.invoke({
                "controllers": json.dumps(controllers, indent=2),
                "services": json.dumps(services, indent=2),
                "camel_routes": json.dumps(camel_routes, indent=2),
                "data_models": json.dumps(data_models, indent=2),
                "target_architecture": json.dumps(target_architecture, indent=2),
                "project_name": project_name
            })
            
            if isinstance(response, list):
                return response
            else:
                logger.warning("LLM returned non-list response, using fallback")
                return self._fallback_generation(state)
                
        except Exception as e:
            logger.error(f"LLM test generation failed: {str(e)}")
            return self._fallback_generation(state)
    
    def _fallback_generation(self, state: MigrationState) -> List[Dict[str, Any]]:
        """Fallback generation when LLM is not available"""
        controllers = state["controllers"]
        services = state["services"]
        camel_routes = state["camel_routes"]
        data_models = state["data_models"]
        target_architecture = state["target_architecture"]
        project_name = state["project_name"]
        
        return self._generate_all_test_suites(
            controllers, services, camel_routes, data_models, 
            target_architecture, project_name
        )
    
    def _generate_all_test_suites(self, controllers: List[Dict[str, Any]],
                                services: List[Dict[str, Any]],
                                camel_routes: List[Dict[str, Any]],
                                data_models: List[Dict[str, Any]],
                                target_architecture: Dict[str, Any],
                                project_name: str) -> List[Dict[str, Any]]:
        """Generate all test suites"""
        
        base_package = target_architecture.get("package_structure", {}).get("base_package", f"com.{project_name.replace('-', '_')}")
        test_suites = []
        
        # Generate controller tests
        if controllers:
            controller_tests = self._generate_controller_tests(controllers, base_package)
            test_suites.append(controller_tests)
        
        # Generate service tests
        if services:
            service_tests = self._generate_service_tests(services, base_package)
            test_suites.append(service_tests)
        
        # Generate route tests
        if camel_routes:
            route_tests = self._generate_route_tests(camel_routes, base_package)
            test_suites.append(route_tests)
        
        # Generate integration tests
        integration_tests = self._generate_integration_tests(controllers, base_package, project_name)
        test_suites.append(integration_tests)
        
        return test_suites
    
    def _generate_controller_tests(self, controllers: List[Dict[str, Any]], 
                                 base_package: str) -> Dict[str, Any]:
        """Generate controller test suite"""
        
        test_classes = []
        
        for controller in controllers:
            class_name = controller.get("class_name", "Unknown")
            service_name = controller.get("service_name", "Unknown")
            
            test_class = self._generate_controller_test_class(controller, base_package)
            test_classes.append(test_class)
        
        return {
            "name": "ControllerTests",
            "type": "unit",
            "test_classes": test_classes,
            "description": "Unit tests for REST controllers"
        }
    
    def _generate_controller_test_class(self, controller: Dict[str, Any], 
                                      base_package: str) -> Dict[str, Any]:
        """Generate test class for a controller"""
        
        class_name = controller.get("class_name", "Unknown")
        service_name = controller.get("service_name", "Unknown")
        test_class_name = f"{class_name}Test"
        
        content = f'''package {base_package}.controller;

import {base_package}.model.*;
import {base_package}.service.{self._to_class_name(service_name)}Service;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

/**
 * Unit tests for {class_name}.
 * Tests REST endpoint behavior with mocked services.
 */
@WebMvcTest({class_name}.class)
class {test_class_name} {{
    
    @Autowired
    private MockMvc mockMvc;
    
    @Autowired
    private ObjectMapper objectMapper;
    
    @MockBean
    private {self._to_class_name(service_name)}Service service;
    
    @Test
    void shouldProcessValidRequest_whenValidInputProvided() throws Exception {{
        // Given
        var request = create{self._to_class_name(service_name)}Request();
        var expectedResponse = create{self._to_class_name(service_name)}Response();
        
        when(service.{self._generate_method_name(service_name)}(any()))
            .thenReturn(expectedResponse);
        
        // When & Then
        mockMvc.perform(post("/api/v1/{service_name.lower()}")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isOk())
                .andExpect(content().contentType(MediaType.APPLICATION_JSON));
    }}
    
    @Test
    void shouldReturnBadRequest_whenInvalidInputProvided() throws Exception {{
        // Given - invalid request (null required fields)
        var invalidRequest = "{{}}";
        
        // When & Then
        mockMvc.perform(post("/api/v1/{service_name.lower()}")
                .contentType(MediaType.APPLICATION_JSON)
                .content(invalidRequest))
                .andExpect(status().isBadRequest());
    }}
    
    private Object create{self._to_class_name(service_name)}Request() {{
        // Create valid request object
        return new Object(); // Would be replaced with actual model
    }}
    
    private Object create{self._to_class_name(service_name)}Response() {{
        // Create valid response object
        return new Object(); // Would be replaced with actual model
    }}
}}'''
        
        return {
            "class_name": test_class_name,
            "file_path": f"src/test/java/{base_package.replace('.', '/')}/controller/{test_class_name}.java",
            "content": content,
            "test_methods": ["shouldProcessValidRequest_whenValidInputProvided", "shouldReturnBadRequest_whenInvalidInputProvided"],
            "dependencies": ["@WebMvcTest", "MockMvc", "MockBean"]
        }
    
    def _generate_service_tests(self, services: List[Dict[str, Any]], 
                              base_package: str) -> Dict[str, Any]:
        """Generate service test suite"""
        
        test_classes = []
        
        for service in services:
            test_class = self._generate_service_test_class(service, base_package)
            test_classes.append(test_class)
        
        return {
            "name": "ServiceTests",
            "type": "unit",
            "test_classes": test_classes,
            "description": "Unit tests for service layer"
        }
    
    def _generate_service_test_class(self, service: Dict[str, Any], 
                                   base_package: str) -> Dict[str, Any]:
        """Generate test class for a service"""
        
        interface_class = service.get("interface_class", "Unknown")
        impl_class = service.get("implementation_class", "Unknown")
        test_class_name = f"{interface_class}Test"
        
        content = f'''package {base_package}.service;

import {base_package}.model.*;
import {base_package}.service.impl.{impl_class};
import org.apache.camel.ProducerTemplate;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.*;
import static org.mockito.Mockito.when;

/**
 * Unit tests for {interface_class}.
 * Tests service layer business logic with mocked Camel routes.
 */
@ExtendWith(MockitoExtension.class)
class {test_class_name} {{
    
    @Mock
    private ProducerTemplate producerTemplate;
    
    private {interface_class} service;
    
    @BeforeEach
    void setUp() {{
        service = new {impl_class}(producerTemplate);
    }}
    
    @Test
    void shouldProcessRequest_whenValidInputProvided() {{
        // Given
        var request = createValidRequest();
        var expectedResponse = createValidResponse();
        
        when(producerTemplate.requestBody(anyString(), any(), any(Class.class)))
            .thenReturn(expectedResponse);
        
        // When
        var result = service.{self._generate_method_name(service.get('service_name', 'Unknown'))}(request);
        
        // Then
        assertThat(result).isNotNull();
        assertThat(result).isEqualTo(expectedResponse);
    }}
    
    private Object createValidRequest() {{
        return new Object(); // Would be replaced with actual model
    }}
    
    private Object createValidResponse() {{
        return new Object(); // Would be replaced with actual model
    }}
}}'''
        
        return {
            "class_name": test_class_name,
            "file_path": f"src/test/java/{base_package.replace('.', '/')}/service/{test_class_name}.java",
            "content": content,
            "test_methods": ["shouldProcessRequest_whenValidInputProvided"],
            "dependencies": ["@ExtendWith", "MockitoExtension", "ProducerTemplate"]
        }
    
    def _generate_route_tests(self, camel_routes: List[Dict[str, Any]], 
                            base_package: str) -> Dict[str, Any]:
        """Generate Camel route test suite"""
        
        test_classes = []
        
        for route in camel_routes:
            test_class = self._generate_route_test_class(route, base_package)
            test_classes.append(test_class)
        
        return {
            "name": "RouteTests",
            "type": "unit",
            "test_classes": test_classes,
            "description": "Unit tests for Camel routes"
        }
    
    def _generate_route_test_class(self, route: Dict[str, Any], 
                                 base_package: str) -> Dict[str, Any]:
        """Generate test class for a Camel route"""
        
        class_name = route.get("class_name", "Unknown")
        test_class_name = f"{class_name}Test"
        entry_point = route.get("entry_point", "direct:test")
        
        content = f'''package {base_package}.route;

import {base_package}.model.*;
import org.apache.camel.CamelContext;
import org.apache.camel.ProducerTemplate;
import org.apache.camel.test.spring.junit5.CamelSpringBootTest;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Tests for {class_name}.
 * Validates Camel route behavior with mock endpoints.
 */
@CamelSpringBootTest
@SpringBootTest
class {test_class_name} {{
    
    @Autowired
    private CamelContext camelContext;
    
    @Autowired
    private ProducerTemplate producerTemplate;
    
    @Test
    void shouldProcessRoute_whenValidInputProvided() {{
        // Given
        var input = createValidInput();
        
        // When
        var result = producerTemplate.requestBody(
            "{entry_point}", 
            input, 
            Object.class
        );
        
        // Then
        assertThat(result).isNotNull();
    }}
    
    private Object createValidInput() {{
        return new Object(); // Would be replaced with actual input
    }}
}}'''
        
        return {
            "class_name": test_class_name,
            "file_path": f"src/test/java/{base_package.replace('.', '/')}/route/{test_class_name}.java",
            "content": content,
            "test_methods": ["shouldProcessRoute_whenValidInputProvided"],
            "dependencies": ["@CamelSpringBootTest", "CamelContext", "ProducerTemplate"]
        }
    
    def _generate_integration_tests(self, controllers: List[Dict[str, Any]], 
                                  base_package: str, project_name: str) -> Dict[str, Any]:
        """Generate integration test suite"""
        
        test_classes = []
        
        # Generate main integration test
        integration_test = self._generate_main_integration_test(controllers, base_package, project_name)
        test_classes.append(integration_test)
        
        return {
            "name": "IntegrationTests",
            "type": "integration",
            "test_classes": test_classes,
            "description": "Integration tests with external service mocking"
        }
    
    def _generate_main_integration_test(self, controllers: List[Dict[str, Any]], 
                                      base_package: str, project_name: str) -> Dict[str, Any]:
        """Generate main integration test class"""
        
        test_class_name = f"{self._to_class_name(project_name)}IntegrationTest"
        
        json_response = '\\"{\\\"status\\\":\\\"success\\\",\\\"data\\\":\\\"mock response\\\"}\\"'
        content = f'''package {base_package}.integration;

import {base_package}.model.*;
import com.github.tomakehurst.wiremock.junit5.WireMockExtension;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.RegisterExtension;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.test.context.TestPropertySource;

import static com.github.tomakehurst.wiremock.client.WireMock.*;
import static com.github.tomakehurst.wiremock.core.WireMockConfiguration.wireMockConfig;
import static org.assertj.core.api.Assertions.assertThat;

/**
 * Integration tests for {project_name} with external service mocking.
 * Tests complete flow from REST endpoint to external service calls.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@TestPropertySource(properties = {{
    "integration.services.*.host=localhost",
    "integration.services.*.port=${{wiremock.server.port}}"
}})
class {test_class_name} {{
    
    @RegisterExtension
    static WireMockExtension wireMock = WireMockExtension.newInstance()
        .options(wireMockConfig().port(8089))
        .build();
    
    @Autowired
    private TestRestTemplate restTemplate;
    
    @Test
    void shouldProcessRequest_whenExternalServicesRespondCorrectly() {{
        // Given - Mock external services
        wireMock.stubFor(post(urlMatching("/.*"))
            .willReturn(aResponse()
                .withStatus(200)
                .withHeader("Content-Type", "application/json")
                .withBody(createMockServiceResponse())));
        
        var request = createValidRequest();
        
        // When
        ResponseEntity<Object> response = restTemplate.postForEntity(
            "/api/v1/test", request, Object.class);
        
        // Then
        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(response.getBody()).isNotNull();
        
        // Verify external service calls
        wireMock.verify(atLeast(1), postRequestedFor(urlMatching("/.*")));
    }}
    
    private String createMockServiceResponse() {{
        return "{{\\\"status\\\":\\\"success\\\",\\\"data\\\":\\\"mock response\\\"}}";
    }}
    
    private Object createValidRequest() {{
        return new Object(); // Would be replaced with actual request
    }}
}}'''
        
        return {
            "class_name": test_class_name,
            "file_path": f"src/test/java/{base_package.replace('.', '/')}/integration/{test_class_name}.java",
            "content": content,
            "test_methods": ["shouldProcessRequest_whenExternalServicesRespondCorrectly"],
            "dependencies": ["@SpringBootTest", "TestRestTemplate", "WireMock"]
        }
    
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


def test_generator_agent(state: MigrationState) -> MigrationState:
    """Agent function for LangGraph workflow"""
    from config import CONFIG, get_llm_instance
    
    llm = get_llm_instance(CONFIG) if not CONFIG.enable_mock_mode else None
    generator = TestGeneratorAgent(llm)
    return generator.generate_tests(state)