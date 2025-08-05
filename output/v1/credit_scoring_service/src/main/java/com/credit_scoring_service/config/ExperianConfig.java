package com.credit_scoring_service.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;

/**
 * Configuration properties for experian integration.
 * Maps to integration.services.experian properties.
 */
@ConfigurationProperties(prefix = "integration.services.experian")
@Validated
public record ExperianConfig(
    @NotBlank(message = "Host is required")
    String host,
    
    @Positive(message = "Port must be positive")
    int port,
    
    @NotBlank(message = "Path is required") 
    String path,
    
    @Positive(message = "Timeout must be positive")
    int timeout,
    
    @Positive(message = "Connect timeout must be positive")
    int connectTimeout
) {
    
    /**
     * Returns the complete service URL.
     */
    public String getServiceUrl() {
        return String.format("http://%s:%d%s", host, port, path);
    }
}