package com.credit_scoring_service.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.time.LocalDateTime;

/**
 * Standard error response format for API errors.
 */
public record ErrorResponse(
    @JsonProperty("message")
    String message,
    
    @JsonProperty("errorCode")
    String errorCode,
    
    @JsonProperty("timestamp")
    LocalDateTime timestamp
) {
    
    /**
     * Create an ErrorResponse with current timestamp.
     */
    public static ErrorResponse of(String message, String errorCode) {
        return new ErrorResponse(message, errorCode, LocalDateTime.now());
    }
    
    /**
     * Create an ErrorResponse builder.
     */
    public static Builder builder() {
        return new Builder();
    }
    
    public static class Builder {
        private String message;
        private String errorCode;
        private LocalDateTime timestamp = LocalDateTime.now();
        
        public Builder message(String message) {
            this.message = message;
            return this;
        }
        
        public Builder errorCode(String errorCode) {
            this.errorCode = errorCode;
            return this;
        }
        
        public Builder timestamp(LocalDateTime timestamp) {
            this.timestamp = timestamp;
            return this;
        }
        
        public ErrorResponse build() {
            return new ErrorResponse(message, errorCode, timestamp);
        }
    }
}