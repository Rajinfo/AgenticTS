package com.credit_scoring_service.integration;

import com.credit_scoring_service.model.*;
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
 * Integration tests for credit_scoring_service with external service mocking.
 * Tests complete flow from REST endpoint to external service calls.
 */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@TestPropertySource(properties = {
    "integration.services.*.host=localhost",
    "integration.services.*.port=${wiremock.server.port}"
})
class CreditScoringServiceIntegrationTest {
    
    @RegisterExtension
    static WireMockExtension wireMock = WireMockExtension.newInstance()
        .options(wireMockConfig().port(8089))
        .build();
    
    @Autowired
    private TestRestTemplate restTemplate;
    
    @Test
    void shouldProcessRequest_whenExternalServicesRespondCorrectly() {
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
    }
    
    private String createMockServiceResponse() {
        return "{\"status\":\"success\",\"data\":\"mock response\"}";
    }
    
    private Object createValidRequest() {
        return new Object(); // Would be replaced with actual request
    }
}