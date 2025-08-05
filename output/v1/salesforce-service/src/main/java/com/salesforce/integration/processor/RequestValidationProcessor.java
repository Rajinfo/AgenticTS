package com.salesforce.integration.processor;

import com.salesforce.integration.model.ResourceParameterDTO;
import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.springframework.stereotype.Component;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import jakarta.validation.ValidatorFactory;
import jakarta.validation.ConstraintViolation;
import java.util.Set;

/**
 * Processor for validating incoming requests for creating contacts.
 * Ensures that required fields are present and valid.
 */
@Component
public class RequestValidationProcessor implements Processor {
    private final Validator validator;

    public RequestValidationProcessor() {
        ValidatorFactory factory = Validation.buildDefaultValidatorFactory();
        this.validator = factory.getValidator();
    }

    @Override
    public void process(Exchange exchange) throws Exception {
        ResourceParameterDTO request = exchange.getIn().getBody(ResourceParameterDTO.class);
        Set<ConstraintViolation<ResourceParameterDTO>> violations = validator.validate(request);

        if (!violations.isEmpty()) {
            StringBuilder errorMessage = new StringBuilder("Validation errors: ");
            for (ConstraintViolation<ResourceParameterDTO> violation : violations) {
                errorMessage.append(violation.getMessage()).append("; ");
            }
            throw new IllegalArgumentException(errorMessage.toString());
        }
        exchange.getIn().setBody(request);
    }
}