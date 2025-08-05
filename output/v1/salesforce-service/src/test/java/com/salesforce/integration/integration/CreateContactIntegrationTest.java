package com.salesforce.integration.integration;

import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpMethod;
import org.springframework.http.ResponseEntity;
import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class CreateContactIntegrationTest {

    @Autowired
    private TestRestTemplate restTemplate;

    @Test
    void testCreateContactIntegration() {
        ResourceParameterDTO request = new ResourceParameterDTO("John", "Doe");

        ResponseEntity<SalesforceMetadataDTO> response = restTemplate.exchange(
                "/api/v1/contact",
                HttpMethod.POST,
                new HttpEntity<>(request),
                SalesforceMetadataDTO.class
        );

        assertThat(response.getStatusCodeValue()).isEqualTo(201);
        // Add more assertions based on expected response
    }
}