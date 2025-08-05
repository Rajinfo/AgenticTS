package com.salesforce.integration.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import jakarta.validation.constraints.NotBlank;

/**
 * Resource parameter data model converted from TIBCO XSD schema.
 * Used for creating a contact in Salesforce.
 */
public record ResourceParameterDTO(
    @JsonProperty("Firstname")
    @NotBlank(message = "First name is required")
    String firstName,

    @JsonProperty("LastName")
    @NotBlank(message = "Last name is required")
    String lastName
) {
    /**
     * Creates a resource parameter with validation.
     * @param firstName Contact's first name (required)
     * @param lastName Contact's last name (required)
     */
}