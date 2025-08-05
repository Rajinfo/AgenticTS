package com.salesforce.integration.processor;

import org.apache.camel.Exchange;
import org.apache.camel.Processor;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

/**
 * Global error handler for logging and managing exceptions in Camel routes.
 */
@Component
public class GlobalErrorHandler implements Processor {
    private static final Logger logger = LoggerFactory.getLogger(GlobalErrorHandler.class);

    @Override
    public void process(Exchange exchange) throws Exception {
        Throwable cause = exchange.getProperty(Exchange.EXCEPTION_CAUGHT, Throwable.class);
        logger.error("Error occurred: {}", cause.getMessage());
        exchange.getIn().setBody("{\"error\": \"An error occurred while processing the request.\"}");
        exchange.getIn().setHeader("CamelHttpResponseCode", 500);
    }
}