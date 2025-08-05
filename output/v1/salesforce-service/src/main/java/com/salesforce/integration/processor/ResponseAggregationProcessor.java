package com.salesforce.integration.processor;

import org.apache.camel.Exchange;
import org.apache.camel.processor.aggregate.AggregationStrategy;
import org.springframework.stereotype.Component;

/**
 * Aggregation strategy for combining responses from multiple external service calls.
 */
@Component
public class ResponseAggregationProcessor implements AggregationStrategy {
    @Override
    public Exchange aggregate(Exchange oldExchange, Exchange newExchange) {
        if (oldExchange == null) {
            return newExchange;
        }
        // Combine responses (assuming JSON format)
        String oldBody = oldExchange.getIn().getBody(String.class);
        String newBody = newExchange.getIn().getBody(String.class);
        String combinedResponse = oldBody + ", " + newBody;
        oldExchange.getIn().setBody(combinedResponse);
        return oldExchange;
    }
}