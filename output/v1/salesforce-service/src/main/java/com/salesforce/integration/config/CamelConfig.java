package com.salesforce.integration.config;

import org.apache.camel.builder.RouteBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

@Configuration
public class CamelConfig {

    @Bean
    public RouteBuilder routeBuilder() {
        return new RouteBuilder() {
            @Override
            public void configure() throws Exception {
                // Define your routes here
                rest("/contacts")
                    .post()
                    .to("direct:createContact");

                from("direct:createContact")
                    .log("Creating contact with body: ${body}")
                    .to("http://localhost:8080/resource");
            }
        };
    }
}