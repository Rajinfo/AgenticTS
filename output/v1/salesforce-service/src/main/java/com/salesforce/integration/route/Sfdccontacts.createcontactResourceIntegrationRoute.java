package com.salesforce.integration.route;

import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Integration route for sfdccontacts.CreateContact-Resource service.
 * Handles external service communication with error handling and timeouts.
 */
@Component
public class Sfdccontacts.createcontactResourceIntegrationRoute extends RouteBuilder {
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.host:localhost}")
    private String serviceHost;
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.port:8080}")
    private int servicePort;
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.path:/api}")
    private String servicePath;
    
    @Override
    public void configure() throws Exception {
        
        from("direct:sfdccontacts.CreateContact-Resource-client")
            .routeId("sfdccontacts.CreateContact-Resource-client-route")
            .log("Calling sfdccontacts.CreateContact-Resource service: ${body}")
            
            // Prepare request
            .marshal().json(JsonLibrary.Jackson)
            .setHeader("Content-Type", constant("application/json"))
            
            // Make HTTP call
            .toD("http://" + serviceHost + ":" + servicePort + servicePath + "?httpMethod=POST")
            
            // Process response
            .unmarshal().json(JsonLibrary.Jackson)
            .log("sfdccontacts.CreateContact-Resource service response received")
            
            .onException(Exception.class)
                .handled(true)
                .log("Error calling sfdccontacts.CreateContact-Resource: ${exception.message}")
                .setBody().constant("{\"error\": \"sfdccontacts.CreateContact-Resource service error\"}")
            .end();
    }
}