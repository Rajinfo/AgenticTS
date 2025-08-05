package com.salesforce.integration.service;

import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;
import org.apache.camel.ProducerTemplate;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.MockitoAnnotations;
import org.mockito.junit.jupiter.MockitoExtension;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.junit.jupiter.api.Assertions.assertThrows;

@ExtendWith(MockitoExtension.class)
class CreateContactServiceImplTest {

    @Mock
    private ProducerTemplate producerTemplate;

    @InjectMocks
    private CreateContactServiceImpl createContactService;

    @BeforeEach
    void setUp() {
        MockitoAnnotations.openMocks(this);
    }

    @Test
    void testCreateContact_Success() {
        ResourceParameterDTO request = new ResourceParameterDTO("John", "Doe");
        SalesforceMetadataDTO expectedResponse = new SalesforceMetadataDTO();

        when(producerTemplate.requestBody(any(String.class), any(ResourceParameterDTO.class), any(Class.class))).thenReturn(expectedResponse);

        SalesforceMetadataDTO actualResponse = createContactService.createContact(request);

        assertEquals(expectedResponse, actualResponse);
    }

    @Test
    void testCreateContact_ErrorHandling() {
        ResourceParameterDTO request = new ResourceParameterDTO("John", "Doe");

        when(producerTemplate.requestBody(any(String.class), any(ResourceParameterDTO.class), any(Class.class))).thenThrow(new RuntimeException("Service error"));

        ResponseStatusException exception = assertThrows(ResponseStatusException.class, () -> createContactService.createContact(request));
        assertEquals(HttpStatus.INTERNAL_SERVER_ERROR, exception.getStatus());
        assertEquals("Error creating contact: Service error", exception.getReason());
    }
}