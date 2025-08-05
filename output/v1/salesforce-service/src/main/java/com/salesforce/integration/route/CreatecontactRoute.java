package com.salesforce.integration.route;

import com.salesforce.integration.model.*;
import com.salesforce.integration.processor.*;
import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Camel route for CreateContact processing.
 * Converted from TIBCO BusinessWorks process: CreateContact
 * 
 * Implements enterprise integration patterns for business process orchestration.
 */
@Component
public class CreatecontactRoute extends RouteBuilder {
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.host:localhost}")
    private String sfdccontactsCreateContactResourceHost;
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.port:8080}")
    private int sfdccontacts.CreateContact-ResourcePort;
    
    @Value("${integration.services.sfdccontacts.CreateContact-Resource.path:/api}")
    private String sfdccontacts.CreateContact-ResourcePath;
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.host:localhost}")
    private String tibco.tci.samples.salesforce.CreateContact-ResourceHost;
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.port:8080}")
    private int tibco.tci.samples.salesforce.CreateContact-ResourcePort;
    
    @Value("${integration.services.tibco.tci.samples.salesforce.CreateContact-Resource.path:/api}")
    private String tibco.tci.samples.salesforce.CreateContact-ResourcePath;
    
    
    @Override
    public void configure() throws Exception {
        
        // Global exception handling (converted from TIBCO fault handlers)
        onException(Exception.class)
            .handled(true)
            .log("Error in CreateContact: ${exception.message}")
            .setHeader("CamelHttpResponseCode", constant(500))
            .setBody(simple("Error processing CreateContact: ${exception.message}"))
            .to("log:error");
        
        // Main route (converted from TIBCO main process flow)
        from("direct:createcontact")
            .routeId("createcontact-route")
            .log("Starting CreateContact processing for: ${body}")
            
            // Request validation (if needed)
            .process(new RequestValidationProcessor())
            
            // Parallel processing (converted from BPEL parallel links)
            .multicast()
            .parallelProcessing()
            .aggregationStrategy(new ResponseAggregationProcessor())
            .to("direct:sfdccontacts.createcontact-resource", "direct:tibco.tci.samples.salesforce.createcontact-resource")
            
            .log("CreateContact processing completed: ${body}")
            .end();
            
        
        // External service integration route for sfdccontacts.CreateContact-Resource
        from("direct:sfdccontacts.createcontact-resource")
            .routeId("sfdccontacts.createcontact-resource-integration-route")
            .log("Calling sfdccontacts.CreateContact-Resource service: ${body}")
            
            // Data transformation (converted from TIBCO JSON render)
            .marshal().json(JsonLibrary.Jackson)
            
            // HTTP headers
            .setHeader("Content-Type", constant("application/json"))
            .setHeader("Accept", constant("application/json"))
            
            // External service call with dynamic URL
            .toD("http://" + sfdccontacts.CreateContact-ResourceHost + ":" + sfdccontacts.CreateContact-ResourcePort + sfdccontacts.CreateContact-ResourcePath + "?httpMethod=POST&connectTimeout=5000&socketTimeout=10000")
            
            // Response processing (converted from TIBCO JSON parse)
            .unmarshal().json(JsonLibrary.Jackson)
            
            .onException(Exception.class)
                .handled(true)
                .log("sfdccontacts.CreateContact-Resource service error: ${exception.message}")
                .setBody().constant("{\"error\": \"sfdccontacts.CreateContact-Resource service unavailable\"}")
            .end();
        
        // External service integration route for tibco.tci.samples.salesforce.CreateContact-Resource
        from("direct:tibco.tci.samples.salesforce.createcontact-resource")
            .routeId("tibco.tci.samples.salesforce.createcontact-resource-integration-route")
            .log("Calling tibco.tci.samples.salesforce.CreateContact-Resource service: ${body}")
            
            // Data transformation (converted from TIBCO JSON render)
            .marshal().json(JsonLibrary.Jackson)
            
            // HTTP headers
            .setHeader("Content-Type", constant("application/json"))
            .setHeader("Accept", constant("application/json"))
            
            // External service call with dynamic URL
            .toD("http://" + tibco.tci.samples.salesforce.CreateContact-ResourceHost + ":" + tibco.tci.samples.salesforce.CreateContact-ResourcePort + tibco.tci.samples.salesforce.CreateContact-ResourcePath + "?httpMethod=POST&connectTimeout=5000&socketTimeout=10000")
            
            // Response processing (converted from TIBCO JSON parse)
            .unmarshal().json(JsonLibrary.Jackson)
            
            .onException(Exception.class)
                .handled(true)
                .log("tibco.tci.samples.salesforce.CreateContact-Resource service error: ${exception.message}")
                .setBody().constant("{\"error\": \"tibco.tci.samples.salesforce.CreateContact-Resource service unavailable\"}")
            .end();
    }
}