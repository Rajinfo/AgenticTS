"""
Agent 5: Project Scaffolder
Pure LLM-based generation of complete Spring Boot project structure
"""

import json
import logging
from typing import Dict, Any, List
from migration_state import MigrationState
from config import get_llm_instance, CONFIG

logger = logging.getLogger(__name__)

PROJECT_SCAFFOLDER_PROMPT = """
You are an expert Spring Boot application generator.

**CONTEXT FROM PREVIOUS STEPS:**
Target Architecture: {target_architecture}
Migration Strategy: {migration_strategy}
Project Name: {project_name}

**TASK:**
Generate the complete Spring Boot project structure with all necessary files.

**SCAFFOLDING REQUIREMENTS:**

1. **Maven Configuration (pom.xml)**
2. **Main Application Class**
3. **Package Structure Creation**
4. **Base Configuration Classes**
5. **Application Properties Templates**
6. **Docker Configuration**

**SPECIFIC REQUIREMENTS:**

1. **pom.xml should include:**
   - Spring Boot parent (3.2.0)
   - Apache Camel starters based on architecture analysis
   - Testing dependencies (JUnit 5, Testcontainers, WireMock)
   - Maven plugins for build and test

2. **Main Application Class:**
   - Proper annotations
   - Component scanning configuration
   - Camel auto-configuration

3. **Base Configuration Classes:**
   - CamelConfig for Camel context configuration
   - ApplicationConfig for application-wide settings
   - SecurityConfig if authentication needed

4. **Application Properties:**
   - Base configuration in application.yml
   - Environment-specific profiles
   - External service configurations based on TIBCO analysis

5. **Package Structure:**
   - Empty package directories with package-info.java
   - Proper package organization following architecture

**CRITICAL REQUIREMENTS:**
- Analyze target architecture for actual technology requirements
- Generate complete, compilable file contents
- Use actual project name for package structure
- Include all necessary dependencies based on identified patterns
- Create proper Maven project structure
- Generate comprehensive configuration files
- Include Docker configuration for deployment

**OUTPUT FORMAT:**
Return ONLY valid JSON (no markdown, no explanation):
{{
  "project_structure": {{
    "root_directory": "{project_name}",
    "maven_files": [
      {{
        "path": "pom.xml",
        "content": "complete pom.xml content with all dependencies"
      }}
    ],
    "source_files": [
      {{
        "path": "src/main/java/com/projectname/Application.java",
        "content": "complete main application class",
        "type": "main_class"
      }}
    ],
    "config_files": [
      {{
        "path": "src/main/resources/application.yml",
        "content": "complete configuration content",
        "type": "configuration"
      }}
    ],
    "docker_files": [
      {{
        "path": "Dockerfile",
        "content": "complete Docker configuration",
        "type": "deployment"
      }}
    ]
  }}
}}

Generate the complete project scaffolding:
   - Proper annotations
   - Component scanning configuration
   - Camel auto-configuration

3. **Base Configuration Classes:**
   - CamelConfig for Camel context configuration
   - ApplicationConfig for application-wide settings
   - SecurityConfig if authentication needed

4. **Application Properties:**
   - Base configuration in application.yml
   - Environment-specific profiles
   - External service configurations based on TIBCO analysis

5. **Package Structure:**
   - Empty package directories with package-info.java
   - Proper package organization following architecture

Generate the complete project scaffolding:
"""


class ProjectScaffolderAgent:
    """Agent responsible for pure LLM-based project scaffolding generation"""
    
    def __init__(self):
        self.llm = get_llm_instance(CONFIG)
    
    def generate_scaffolding(self, state: MigrationState) -> MigrationState:
        """
        Generate complete Spring Boot project structure using LLM intelligence
        """
        logger.info("Starting pure LLM-based project scaffolding generation")
        
        try:
            # Get context from previous agents
            target_architecture = state.get("target_architecture", {})
            migration_strategy = state.get("migration_strategy", {})
            project_name = state.get("project_name", "unknown")
            
            if not self.llm:
                logger.warning("No LLM available, using fallback scaffolding")
                return self._fallback_scaffolding(state)
            
            # Format prompt with all context
            prompt = PROJECT_SCAFFOLDER_PROMPT.format(
                target_architecture=json.dumps(target_architecture, indent=2, ensure_ascii=False),
                migration_strategy=json.dumps(migration_strategy, indent=2, ensure_ascii=False),
                project_name=project_name
            )
            
            # Get LLM analysis
            logger.info("Sending architecture context to LLM for project scaffolding...")
            response = self.llm.invoke(prompt)
            
            # Parse LLM response
            project_structure = self._parse_scaffolding_response(response.content)
            
            # Validate structure
            project_structure = self._validate_structure(project_structure, project_name)
            
            # Update state
            state["project_structure"] = project_structure
            state["current_step"] = "project_scaffolding"
            
            files_count = (
                len(project_structure.get("maven_files", [])) +
                len(project_structure.get("source_files", [])) +
                len(project_structure.get("config_files", [])) +
                len(project_structure.get("docker_files", []))
            )
            logger.info(f"LLM generated {files_count} project structure files")
            
            return state
            
        except Exception as e:
            logger.error(f"Error in LLM project scaffolding: {str(e)}")
            state["errors"] = state.get("errors", []) + [f"Project scaffolding failed: {str(e)}"]
            return self._fallback_scaffolding(state)
    
    def _parse_scaffolding_response(self, response_content: str) -> Dict[str, Any]:
        """Parse LLM response and extract project structure"""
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
                structure = json.loads(json_str)
                
                # Extract project_structure if it's nested
                if "project_structure" in structure:
                    structure = structure["project_structure"]
                
                logger.info("Successfully parsed LLM project structure")
                return structure
            else:
                logger.warning("No valid JSON boundaries found in LLM response")
                return self._create_empty_structure()
                
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.debug(f"LLM response content: {response_content[:500]}...")
            return self._create_empty_structure()
    
    def _validate_structure(self, structure: Dict[str, Any], project_name: str) -> Dict[str, Any]:
        """Validate and ensure structure has required components"""
        if not isinstance(structure, dict):
            logger.warning("Invalid structure format, creating empty structure")
            return self._create_empty_structure()
        
        # Ensure required keys exist
        required_keys = ["maven_files", "source_files", "config_files", "docker_files"]
        for key in required_keys:
            if key not in structure:
                structure[key] = []
        
        # Ensure root directory is set
        if "root_directory" not in structure:
            structure["root_directory"] = project_name
        
        return structure
    
    def _create_empty_structure(self) -> Dict[str, Any]:
        """Create empty project structure"""
        return {
            "root_directory": "unknown",
            "maven_files": [],
            "source_files": [],
            "config_files": [],
            "docker_files": []
        }
    
    def _fallback_scaffolding(self, state: MigrationState) -> MigrationState:
        """Fallback scaffolding when LLM is not available"""
        logger.info("Using fallback project scaffolding")
        
        target_architecture = state.get("target_architecture", {})
        migration_strategy = state.get("migration_strategy", {})
        project_name = state.get("project_name", "unknown")
        
        # Use the existing generate_project_structure method
        project_structure = self._generate_project_structure_fallback(
            target_architecture, migration_strategy, project_name
        )
        
        state["project_structure"] = project_structure
        state["current_step"] = "project_scaffolding"
        
        return state
    
    def _generate_project_structure_fallback(self, target_architecture: Dict[str, Any],
                                  migration_strategy: Dict[str, Any],
                                  project_name: str) -> Dict[str, Any]:
        """Generate fallback project structure based on architecture"""
        
        # Get architecture details
        tech_stack = target_architecture.get("technology_stack", {})
        package_structure = target_architecture.get("package_structure", {})
        base_package = package_structure.get("base_package", f"com.{project_name.replace('-', '_')}")
        
        # Generate Maven POM
        pom_content = self._generate_pom_xml(tech_stack, project_name)
        
        # Generate main application class
        app_class_content = self._generate_application_class(base_package, project_name, tech_stack)
        
        # Generate configuration files
        application_yml = self._generate_application_yml(target_architecture, project_name)
        
        # Generate configuration classes
        config_classes = self._generate_config_classes(base_package, tech_stack)
        
        # Generate Docker files
        dockerfile = self._generate_dockerfile(project_name)
        
        # Generate package-info files
        package_infos = self._generate_package_infos(package_structure)
        
        return {
            "root_directory": project_name,
            "maven_files": [
                {
                    "path": "pom.xml",
                    "content": pom_content,
                    "type": "build_config"
                }
            ],
            "source_files": [
                {
                    "path": f"src/main/java/{base_package.replace('.', '/')}/{self._to_class_name(project_name)}Application.java",
                    "content": app_class_content,
                    "type": "main_class"
                }
            ] + config_classes + package_infos,
            "config_files": [
                {
                    "path": "src/main/resources/application.yml",
                    "content": application_yml,
                    "type": "configuration"
                },
                {
                    "path": "src/main/resources/application-dev.yml",
                    "content": self._generate_dev_config(),
                    "type": "configuration"
                },
                {
                    "path": "src/main/resources/application-test.yml",
                    "content": self._generate_test_config(),
                    "type": "configuration"
                },
                {
                    "path": "src/main/resources/application-prod.yml",
                    "content": self._generate_prod_config(),
                    "type": "configuration"
                }
            ],
            "docker_files": [
                {
                    "path": "Dockerfile",
                    "content": dockerfile,
                    "type": "deployment"
                },
                {
                    "path": "docker-compose.yml",
                    "content": self._generate_docker_compose(),
                    "type": "deployment"
                }
            ],
            "build_files": [
                {
                    "path": ".gitignore",
                    "content": self._generate_gitignore(),
                    "type": "build_config"
                },
                {
                    "path": "README.md",
                    "content": self._generate_readme(project_name),
                    "type": "documentation"
                }
            ]
        }
    
    def _generate_pom_xml(self, tech_stack: Dict[str, Any], project_name: str) -> str:
        """Generate Maven POM.xml"""
        spring_boot_version = tech_stack.get("framework", "Spring Boot 3.2.0").split()[-1]
        camel_version = tech_stack.get("integration", "Apache Camel 4.2.0").split()[-1] if tech_stack.get("integration") else "4.2.0"
        java_version = tech_stack.get("java_version", "17")
        
        camel_components = tech_stack.get("camel_components", [])
        additional_deps = tech_stack.get("additional_dependencies", [])
        
        # Build dependencies
        dependencies = []
        
        # Spring Boot starters
        if "Web" in tech_stack.get("spring_features", []):
            dependencies.append("spring-boot-starter-web")
        dependencies.append("spring-boot-starter-actuator")
        dependencies.append("spring-boot-starter-validation")
        dependencies.append("spring-boot-starter-security")  # Add security by default
        
        # Camel dependencies
        if tech_stack.get("integration"):
            dependencies.append("camel-spring-boot-starter")
            dependencies.append("camel-http")  # Add HTTP component for external calls
            dependencies.append("camel-jackson")  # Add Jackson for JSON processing
            for component in camel_components:
                if component.startswith("camel-"):
                    dependencies.append(component)
        
        # Temporal dependencies
        if tech_stack.get("temporal"):
            dependencies.append("temporal-sdk")
        
        # Remove duplicates while preserving order
        dependencies = self._remove_duplicates(dependencies)
        
        # Testing dependencies
        test_deps = [
            "spring-boot-starter-test",
            "camel-test-spring-junit5",
            "testcontainers-junit-jupiter",
            "wiremock-jre8"
        ]
        test_deps = self._remove_duplicates(test_deps)
        
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <parent>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-parent</artifactId>
        <version>{spring_boot_version}</version>
        <relativePath/>
    </parent>

    <groupId>com.migration</groupId>
    <artifactId>{project_name}</artifactId>
    <version>1.0.0-SNAPSHOT</version>
    <packaging>jar</packaging>

    <name>{project_name}</name>
    <description>Migrated from TIBCO BusinessWorks</description>

    <properties>
        <java.version>{java_version}</java.version>
        <camel.version>{camel_version}</camel.version>
        <testcontainers.version>1.19.0</testcontainers.version>
        <wiremock.version>2.35.0</wiremock.version>
    </properties>

    <dependencies>
        <!-- Spring Boot Dependencies -->
        {self._format_dependencies(dependencies)}
        
        <!-- Testing Dependencies -->
        {self._format_test_dependencies(test_deps)}
    </dependencies>

    <build>
        <plugins>
            <plugin>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-maven-plugin</artifactId>
            </plugin>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-surefire-plugin</artifactId>
                <version>3.0.0-M9</version>
            </plugin>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-failsafe-plugin</artifactId>
                <version>3.0.0-M9</version>
            </plugin>
        </plugins>
    </build>
</project>'''
    
    def _format_dependencies(self, dependencies: list) -> str:
        """Format dependencies for POM"""
        formatted = []
        for dep in dependencies:
            if dep == "spring-boot-starter-web":
                formatted.append("""        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-web</artifactId>
        </dependency>""")
            elif dep == "spring-boot-starter-actuator":
                formatted.append("""        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-actuator</artifactId>
        </dependency>""")
            elif dep == "spring-boot-starter-validation":
                formatted.append("""        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-validation</artifactId>
        </dependency>""")
            elif dep == "spring-boot-starter-security":
                formatted.append("""        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-security</artifactId>
        </dependency>""")
            elif dep == "camel-spring-boot-starter":
                formatted.append("""        <dependency>
            <groupId>org.apache.camel.springboot</groupId>
            <artifactId>camel-spring-boot-starter</artifactId>
            <version>${camel.version}</version>
        </dependency>""")
            elif dep.startswith("camel-"):
                formatted.append(f"""        <dependency>
            <groupId>org.apache.camel</groupId>
            <artifactId>{dep}</artifactId>
            <version>${{camel.version}}</version>
        </dependency>""")
        
        return "\n".join(formatted)
    
    def _format_test_dependencies(self, test_deps: list) -> str:
        """Format test dependencies for POM"""
        formatted = []
        for dep in test_deps:
            if dep == "spring-boot-starter-test":
                formatted.append("""        <dependency>
            <groupId>org.springframework.boot</groupId>
            <artifactId>spring-boot-starter-test</artifactId>
            <scope>test</scope>
        </dependency>""")
            elif dep == "camel-test-spring-junit5":
                formatted.append("""        <dependency>
            <groupId>org.apache.camel</groupId>
            <artifactId>camel-test-spring-junit5</artifactId>
            <version>${camel.version}</version>
            <scope>test</scope>
        </dependency>""")
            elif dep == "testcontainers-junit-jupiter":
                formatted.append("""        <dependency>
            <groupId>org.testcontainers</groupId>
            <artifactId>junit-jupiter</artifactId>
            <version>${testcontainers.version}</version>
            <scope>test</scope>
        </dependency>""")
            elif dep == "wiremock-jre8":
                formatted.append("""        <dependency>
            <groupId>com.github.tomakehurst</groupId>
            <artifactId>wiremock-jre8</artifactId>
            <version>${wiremock.version}</version>
            <scope>test</scope>
        </dependency>""")
        
        return "\n".join(formatted)
    
    def _generate_application_class(self, base_package: str, project_name: str, tech_stack: Dict[str, Any]) -> str:
        """Generate main application class"""
        class_name = self._to_class_name(project_name)
        
        imports = ["org.springframework.boot.SpringApplication", "org.springframework.boot.autoconfigure.SpringBootApplication"]
        
        if tech_stack.get("integration"):
            imports.append("org.apache.camel.spring.boot.CamelSpringBootApplicationController")
        
        import_statements = "\n".join(f"import {imp};" for imp in imports)
        
        return f'''package {base_package};

{import_statements}

/**
 * Main Spring Boot application class.
 * Migrated from TIBCO BusinessWorks.
 */
@SpringBootApplication
public class {class_name}Application {{

    public static void main(String[] args) {{
        SpringApplication.run({class_name}Application.class, args);
    }}
}}'''
    
    def _generate_application_yml(self, target_architecture: Dict[str, Any], project_name: str) -> str:
        """Generate application.yml"""
        config_strategy = target_architecture.get("configuration_strategy", {})
        external_services = config_strategy.get("external_services", [])
        
        return f'''# Base application configuration
server:
  port: ${{SERVER_PORT:8080}}

spring:
  application:
    name: {project_name}
  profiles:
    active: ${{SPRING_PROFILES_ACTIVE:dev}}

# Management and monitoring
management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,camel,prometheus
  endpoint:
    health:
      show-details: always
  metrics:
    export:
      prometheus:
        enabled: true

# Apache Camel configuration
camel:
  springboot:
    name: {project_name.replace("-", "_")}_context
  rest:
    binding-mode: json
  component:
    http:
      connection-timeout: 5000
      socket-timeout: 10000

# External service configurations
integration:
  services:
{self._format_external_services(external_services)}

# Logging configuration
logging:
  level:
    com.{project_name.replace("-", "_")}: INFO
    org.apache.camel: INFO
  pattern:
    console: "%d{{yyyy-MM-dd HH:mm:ss}} [%thread] %-5level %logger{{36}} - %msg%n"
'''
    
    def _format_external_services(self, external_services: list) -> str:
        """Format external services configuration"""
        if not external_services:
            return "    # No external services configured"
        
        formatted = []
        for service in external_services:
            service_name = service.get("service", "unknown")
            formatted.append(f'''    {service_name}:
      host: ${{INTEGRATION_{service_name.upper()}_HOST:localhost}}
      port: ${{INTEGRATION_{service_name.upper()}_PORT:8080}}
      path: ${{INTEGRATION_{service_name.upper()}_PATH:/api}}
      timeout: ${{INTEGRATION_{service_name.upper()}_TIMEOUT:5000}}
      connect-timeout: ${{INTEGRATION_{service_name.upper()}_CONNECT_TIMEOUT:3000}}''')
        
        return "\n".join(formatted)
    
    def _generate_config_classes(self, base_package: str, tech_stack: Dict[str, Any]) -> list:
        """Generate configuration classes"""
        config_classes = []
        
        # Generate CamelConfig if Camel is used
        if tech_stack.get("integration"):
            camel_config = f'''package {base_package}.config;

import org.apache.camel.CamelContext;
import org.apache.camel.spring.boot.CamelContextConfiguration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Apache Camel configuration.
 * Configures Camel context for integration processing.
 */
@Configuration
public class CamelConfig {{
    
    @Bean
    public CamelContextConfiguration camelContextConfiguration() {{
        return new CamelContextConfiguration() {{
            @Override
            public void beforeApplicationStart(CamelContext camelContext) {{
                camelContext.setUseBreadcrumb(true);
                camelContext.setUseMDCLogging(true);
                camelContext.setStreamCaching(true);
            }}
            
            @Override
            public void afterApplicationStart(CamelContext camelContext) {{
                // Additional configuration after startup
            }}
        }};
    }}
}}'''
            
            config_classes.append({
                "path": f"src/main/java/{base_package.replace('.', '/')}/config/CamelConfig.java",
                "content": camel_config,
                "type": "configuration_class"
            })
        
        # Generate ApplicationConfig
        app_config = f'''package {base_package}.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

/**
 * Application-wide configuration.
 */
@Configuration
@EnableConfigurationProperties
public class ApplicationConfig {{
    // Application-wide configuration beans
}}'''
        
        config_classes.append({
            "path": f"src/main/java/{base_package.replace('.', '/')}/config/ApplicationConfig.java",
            "content": app_config,
            "type": "configuration_class"
        })
        
        # Generate SecurityConfig
        security_config = f'''package {base_package}.config;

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
                .requestMatchers("/api/v1/**").permitAll()  // Allow API access
                .anyRequest().authenticated()
            )
            .csrf(csrf -> csrf.disable())
            .httpBasic();
        
        return http.build();
    }}
}}'''
        
        config_classes.append({
            "path": f"src/main/java/{base_package.replace('.', '/')}/config/SecurityConfig.java",
            "content": security_config,
            "type": "configuration_class"
        })
        
        return config_classes
    
    def _remove_duplicates(self, items: list) -> list:
        """Remove duplicates while preserving order"""
        seen = set()
        result = []
        for item in items:
            if item not in seen:
                seen.add(item)
                result.append(item)
        return result
    
    def _generate_package_infos(self, package_structure: Dict[str, Any]) -> list:
        """Generate package-info.java files"""
        base_package = package_structure.get("base_package", "com.unknown")
        sub_packages = package_structure.get("sub_packages", [])
        
        package_infos = []
        
        for sub_package in sub_packages:
            package_info = f'''/**
 * {sub_package.title()} package for the migration application.
 */
package {base_package}.{sub_package};'''
            
            package_infos.append({
                "path": f"src/main/java/{base_package.replace('.', '/')}/{sub_package}/package-info.java",
                "content": package_info,
                "type": "package_info"
            })
        
        return package_infos
    
    def _generate_dockerfile(self, project_name: str) -> str:
        """Generate Dockerfile"""
        return f'''FROM openjdk:17-jdk-slim

WORKDIR /app

COPY target/{project_name}-*.jar app.jar

EXPOSE 8080

ENTRYPOINT ["java", "-jar", "app.jar"]'''
    
    def _generate_docker_compose(self) -> str:
        """Generate docker-compose.yml"""
        return '''version: '3.8'

services:
  app:
    build: .
    ports:
      - "8080:8080"
    environment:
      - SPRING_PROFILES_ACTIVE=dev
    depends_on:
      - wiremock

  wiremock:
    image: wiremock/wiremock:latest
    ports:
      - "8081:8080"
    volumes:
      - ./src/test/resources/wiremock:/home/wiremock'''
    
    def _generate_dev_config(self) -> str:
        """Generate development configuration"""
        return '''# Development environment configuration
logging:
  level:
    root: INFO
    org.apache.camel: DEBUG
    com.migration: DEBUG

management:
  endpoints:
    web:
      exposure:
        include: "*"'''
    
    def _generate_test_config(self) -> str:
        """Generate test configuration"""
        return '''# Test environment configuration
logging:
  level:
    root: WARN
    org.apache.camel: INFO

spring:
  datasource:
    url: jdbc:h2:mem:testdb
    driver-class-name: org.h2.Driver'''
    
    def _generate_prod_config(self) -> str:
        """Generate production configuration"""
        return '''# Production environment configuration
logging:
  level:
    root: WARN
    com.migration: INFO

management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics'''
    
    def _generate_gitignore(self) -> str:
        """Generate .gitignore"""
        return '''target/
!.mvn/wrapper/maven-wrapper.jar
!**/src/main/**/target/
!**/src/test/**/target/

### IntelliJ IDEA ###
.idea
*.iws
*.iml
*.ipr

### Eclipse ###
.apt_generated
.classpath
.factorypath
.project
.settings
.springBeans
.sts4-cache

### NetBeans ###
/nbproject/private/
/nbbuild/
/dist/
/nbdist/
/.nb-gradle/
build/
!**/src/main/**/build/
!**/src/test/**/build/

### VS Code ###
.vscode/

### Mac OS ###
.DS_Store

### Logs ###
*.log

### Environment ###
.env
*.env'''
    
    def _generate_readme(self, project_name: str) -> str:
        """Generate README.md"""
        return f'''# {project_name.title()}

Spring Boot application migrated from TIBCO BusinessWorks.

## Features

- Spring Boot 3.2.0
- Apache Camel integration
- REST API endpoints
- Health checks and monitoring
- Comprehensive testing

## Build and Run

```bash
# Build
mvn clean package

# Run
java -jar target/{project_name}-*.jar

# Run with Docker
docker build -t {project_name} .
docker run -p 8080:8080 {project_name}
```

## API Documentation

- Health Check: http://localhost:8080/actuator/health
- Metrics: http://localhost:8080/actuator/metrics
- Camel Routes: http://localhost:8080/actuator/camel

## Configuration

Environment-specific configurations are available in:
- `application-dev.yml` - Development
- `application-test.yml` - Testing  
- `application-prod.yml` - Production

## Testing

```bash
# Run unit tests
mvn test

# Run integration tests
mvn verify
```'''
    
    def _to_class_name(self, project_name: str) -> str:
        """Convert project name to class name"""
        return ''.join(word.capitalize() for word in project_name.replace('-', '_').split('_'))


def project_scaffolder_agent(state: MigrationState) -> MigrationState:
    """
    Agent function for LangGraph workflow - Pure LLM-based project scaffolding
    """
    scaffolder = ProjectScaffolderAgent()
    return scaffolder.generate_scaffolding(state)