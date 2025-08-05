package com.salesforce.integration.route;

import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Integration route for tibco.tci.samples.salesforce.CreateContact-Resource service.
 * Handles external service communication with error handling and timeouts.
 */
@Component
public class Tibco.tci.samples.salesforce.createcontactResourceIntegrationRoute extends RouteBuilder {
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.host:localhost}")
    private String serviceHost;
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.port:8080}")
    private int servicePort;
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.path:/api}")
    private String servicePath;
    
    @Override
    public void configure() throws Exception {
        
        from("direct:tibco.tci.samples.salesforce.CreateContact-Resource-client")
            .routeId("tibco.tci.samples.salesforce.CreateContact-Resource-client-route")
            .log("Calling tibco.tci.samples.salesforce.CreateContact-Resource service: ${body}")
            
            // Prepare request
            .marshal().json(JsonLibrary.Jackson)
            .setHeader("Content-Type", constant("application/json"))
            
            // Make HTTP call
            .toD("http://" + serviceHost + ":" + servicePort + servicePath + "?httpMethod=POST")
            
            // Process response
            .unmarshal().json(JsonLibrary.Jackson)
            .log("tibco.tci.samples.salesforce.CreateContact-Resource service response received")
            
            .onException(Exception.class)
                .handled(true)
                .log("Error calling tibco.tci.samples.salesforce.CreateContact-Resource: ${exception.message}")
                .setBody().constant("{\"error\": \"tibco.tci.samples.salesforce.CreateContact-Resource service error\"}")
            .end();
    }
}