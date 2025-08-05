package com.salesforce.integration.service;

import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;
import org.apache.camel.ProducerTemplate;
import org.springframework.stereotype.Service;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;

/**
 * Implementation of CreateContactService that integrates with Apache Camel routes.
 */
@Service
public class CreateContactServiceImpl implements CreateContactService {

    private final ProducerTemplate producerTemplate;

    @Autowired
    public CreateContactServiceImpl(ProducerTemplate producerTemplate) {
        this.producerTemplate = producerTemplate;
    }

    @Override
    public SalesforceMetadataDTO createContact(ResourceParameterDTO resourceParameterDTO) {
        try {
            // Call the Camel route for creating a contact
            return producerTemplate.requestBody("direct:createcontact", resourceParameterDTO, SalesforceMetadataDTO.class);
        } catch (Exception e) {
            throw new ResponseStatusException(HttpStatus.INTERNAL_SERVER_ERROR, "Error creating contact: " + e.getMessage(), e);
        }
    }
}