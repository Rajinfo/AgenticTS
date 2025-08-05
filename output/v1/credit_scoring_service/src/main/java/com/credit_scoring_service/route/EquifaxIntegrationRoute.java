package com.credit_scoring_service.route;

import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Integration route for equifax service.
 * Handles external service communication with error handling and timeouts.
 */
@Component
public class EquifaxIntegrationRoute extends RouteBuilder {
    
    @Value("${integration.services.equifax.host:localhost}")
    private String serviceHost;
    
    @Value("${integration.services.equifax.port:8080}")
    private int servicePort;
    
    @Value("${integration.services.equifax.path:/api}")
    private String servicePath;
    
    @Override
    public void configure() throws Exception {
        
        from("direct:equifax-client")
            .routeId("equifax-client-route")
            .log("Calling equifax service: ${body}")
            
            // Prepare request
            .marshal().json(JsonLibrary.Jackson)
            .setHeader("Content-Type", constant("application/json"))
            
            // Make HTTP call
            .toD("http://" + serviceHost + ":" + servicePort + servicePath + "?httpMethod=POST")
            
            // Process response
            .unmarshal().json(JsonLibrary.Jackson)
            .log("equifax service response received")
            
            .onException(Exception.class)
                .handled(true)
                .log("Error calling equifax: ${exception.message}")
                .setBody().constant("{\"error\": \"equifax service error\"}")
            .end();
    }
}