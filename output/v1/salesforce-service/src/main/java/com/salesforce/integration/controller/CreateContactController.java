package com.salesforce.integration.controller;

import com.salesforce.integration.model.ResourceParameterDTO;
import com.salesforce.integration.model.SalesforceMetadataDTO;
import com.salesforce.integration.service.CreateContactService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.ControllerAdvice;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.responses.ApiResponse;
import io.swagger.v3.oas.annotations.responses.ApiResponses;

/**
 * Controller for handling CreateContact requests.
 */
@RestController
@RequestMapping("/api/v1/contact")
public class CreateContactController {

    private final CreateContactService createContactService;

    public CreateContactController(CreateContactService createContactService) {
        this.createContactService = createContactService;
    }

    @Operation(summary = "Create a new contact", description = "Creates a new contact in Salesforce.")
    @ApiResponses({
        @ApiResponse(responseCode = "201", description = "Contact created successfully"),
        @ApiResponse(responseCode = "400", description = "Invalid input data")
    })
    @PostMapping
    public ResponseEntity<SalesforceMetadataDTO> createContact(@Valid @RequestBody ResourceParameterDTO resourceParameterDTO) {
        SalesforceMetadataDTO response = createContactService.createContact(resourceParameterDTO);
        return new ResponseEntity<>(response, HttpStatus.CREATED);
    }

    @ControllerAdvice
    public static class GlobalExceptionHandler {

        @ExceptionHandler(IllegalArgumentException.class)
        @ResponseStatus(HttpStatus.BAD_REQUEST)
        public ResponseEntity<String> handleValidationException(IllegalArgumentException ex) {
            return ResponseEntity.badRequest().body(ex.getMessage());
        }
    }
}