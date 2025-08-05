package com.salesforce.integration.service;

import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;

/**
 * Service interface for creating contacts in Salesforce.
 */
public interface CreateContactService {
    
    /**
     * Creates a new contact in Salesforce.
     * 
     * @param resourceParameterDTO the resource parameters for the contact
     * @return SalesforceMetadataDTO containing the response from Salesforce
     * @throws IllegalArgumentException if input validation fails
     */
    SalesforceMetadataDTO createContact(ResourceParameterDTO resourceParameterDTO);
}