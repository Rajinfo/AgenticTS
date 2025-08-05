package com.credit_scoring_service.route;

import com.credit_scoring_service.model.*;
import com.credit_scoring_service.processor.*;
import org.apache.camel.builder.RouteBuilder;
import org.apache.camel.model.dataformat.JsonLibrary;
import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;

/**
 * Camel route for CreditAggregation processing.
 * Converted from TIBCO BusinessWorks process: CreditAggregation
 * 
 * Implements enterprise integration patterns for business process orchestration.
 */
@Component
public class CreditaggregationRoute extends RouteBuilder {
    
    @Value("${integration.services.equifax.host:localhost}")
    private String equifaxHost;
    
    @Value("${integration.services.equifax.port:8080}")
    private int equifaxPort;
    
    @Value("${integration.services.equifax.path:/api}")
    private String equifaxPath;
    
    @Value("${integration.services.experian.host:localhost}")
    private String experianHost;
    
    @Value("${integration.services.experian.port:8080}")
    private int experianPort;
    
    @Value("${integration.services.experian.path:/api}")
    private String experianPath;
    
    
    @Override
    public void configure() throws Exception {
        
        // Global exception handling (converted from TIBCO fault handlers)
        onException(Exception.class)
            .handled(true)
            .log("Error in CreditAggregation: ${exception.message}")
            .setHeader("CamelHttpResponseCode", constant(500))
            .setBody(simple("Error processing CreditAggregation: ${exception.message}"))
            .to("log:error");
        
        // Main route (converted from TIBCO main process flow)
        from("direct:creditaggregation")
            .routeId("creditaggregation-route")
            .log("Starting CreditAggregation processing for: ${body}")
            
            // Request validation (if needed)
            .process(new RequestValidationProcessor())
            
            // Parallel processing (converted from BPEL parallel links)
            .multicast()
            .parallelProcessing()
            .aggregationStrategy(new ResponseAggregationProcessor())
            .to("direct:equifax", "direct:experian")
            // Sequential sub-process calls
            .pipeline()
            .to("direct:scorevalidation")
            
            .log("CreditAggregation processing completed: ${body}")
            .end();
            
        
        // External service integration route for equifax
        from("direct:equifax")
            .routeId("equifax-integration-route")
            .log("Calling equifax service: ${body}")
            
            // Data transformation (converted from TIBCO JSON render)
            .marshal().json(JsonLibrary.Jackson)
            
            // HTTP headers
            .setHeader("Content-Type", constant("application/json"))
            .setHeader("Accept", constant("application/json"))
            
            // External service call with dynamic URL
            .toD("http://" + equifaxHost + ":" + equifaxPort + equifaxPath + "?httpMethod=POST&connectTimeout=5000&socketTimeout=10000")
            
            // Response processing (converted from TIBCO JSON parse)
            .unmarshal().json(JsonLibrary.Jackson)
            
            .onException(Exception.class)
                .handled(true)
                .log("equifax service error: ${exception.message}")
                .setBody().constant("{\"error\": \"equifax service unavailable\"}")
            .end();
        
        // External service integration route for experian
        from("direct:experian")
            .routeId("experian-integration-route")
            .log("Calling experian service: ${body}")
            
            // Data transformation (converted from TIBCO JSON render)
            .marshal().json(JsonLibrary.Jackson)
            
            // HTTP headers
            .setHeader("Content-Type", constant("application/json"))
            .setHeader("Accept", constant("application/json"))
            
            // External service call with dynamic URL
            .toD("http://" + experianHost + ":" + experianPort + experianPath + "?httpMethod=POST&connectTimeout=5000&socketTimeout=10000")
            
            // Response processing (converted from TIBCO JSON parse)
            .unmarshal().json(JsonLibrary.Jackson)
            
            .onException(Exception.class)
                .handled(true)
                .log("experian service error: ${exception.message}")
                .setBody().constant("{\"error\": \"experian service unavailable\"}")
            .end();

        
        // Sub-process route for ScoreValidation
        from("direct:scorevalidation")
            .routeId("scorevalidation-route")
            .log("Processing ScoreValidation: ${body}")
            .process(new ScorevalidationProcessor())
            .log("ScoreValidation processing completed");
    }
}