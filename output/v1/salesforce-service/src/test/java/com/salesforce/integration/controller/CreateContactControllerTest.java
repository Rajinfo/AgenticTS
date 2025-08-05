package com.salesforce.integration.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;
import com.salesforce.integration.service.CreateContactService;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.MockitoAnnotations;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.setup.MockMvcBuilders;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.content;

class CreateContactControllerTest {

    @Autowired
    private MockMvc mockMvc;

    @Mock
    private CreateContactService createContactService;

    @InjectMocks
    private CreateContactController createContactController;

    private ObjectMapper objectMapper;

    @BeforeEach
    void setUp() {
        MockitoAnnotations.openMocks(this);
        mockMvc = MockMvcBuilders.standaloneSetup(createContactController).build();
        objectMapper = new ObjectMapper();
    }

    @Test
    void testCreateContact_Success() throws Exception {
        ResourceParameterDTO request = new ResourceParameterDTO("John", "Doe");
        SalesforceMetadataDTO response = new SalesforceMetadataDTO();

        when(createContactService.createContact(any(ResourceParameterDTO.class))).thenReturn(response);

        mockMvc.perform(post("/api/v1/contact")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isCreated())
                .andExpect(content().contentType(MediaType.APPLICATION_JSON));
    }

    @Test
    void testCreateContact_InvalidInput() throws Exception {
        ResourceParameterDTO request = new ResourceParameterDTO("", ""); // Invalid input

        mockMvc.perform(post("/api/v1/contact")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
                .andExpect(status().isBadRequest());
    }
}