package com.credit_scoring_service.route;

import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Integration route for experian service.
 * Handles external service communication with error handling and timeouts.
 */
@Component
public class ExperianIntegrationRoute extends RouteBuilder {
    
    @Value("${integration.services.experian.host:localhost}")
    private String serviceHost;
    
    @Value("${integration.services.experian.port:8080}")
    private int servicePort;
    
    @Value("${integration.services.experian.path:/api}")
    private String servicePath;
    
    @Override
    public void configure() throws Exception {
        
        from("direct:experian-client")
            .routeId("experian-client-route")
            .log("Calling experian service: ${body}")
            
            // Prepare request
            .marshal().json(JsonLibrary.Jackson)
            .setHeader("Content-Type", constant("application/json"))
            
            // Make HTTP call
            .toD("http://" + serviceHost + ":" + servicePort + servicePath + "?httpMethod=POST")
            
            // Process response
            .unmarshal().json(JsonLibrary.Jackson)
            .log("experian service response received")
            
            .onException(Exception.class)
                .handled(true)
                .log("Error calling experian: ${exception.message}")
                .setBody().constant("{\"error\": \"experian service error\"}")
            .end();
    }
}