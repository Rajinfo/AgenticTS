package com.credit_scoring_service.exception;

/**
 * Exception for CreditAggregation processing errors.
 * Thrown when creditaggregation business logic encounters errors.
 */
public class CreditaggregationException extends BusinessException {
    
    public CreditaggregationException(String message) {
        super(message, "CREDITAGGREGATION_ERROR");
    }
    
    public CreditaggregationException(String message, Throwable cause) {
        super(message, "CREDITAGGREGATION_ERROR", cause);
    }
    
    public CreditaggregationException(String message, String errorCode) {
        super(message, errorCode);
    }
    
    public CreditaggregationException(String message, String errorCode, Throwable cause) {
        super(message, errorCode, cause);
    }
}