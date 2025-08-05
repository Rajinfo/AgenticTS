package com.credit_scoring_service.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.simple.SimpleMeterRegistry;

/**
 * Monitoring and observability configuration.
 * Configures metrics, health checks, and monitoring endpoints.
 */
@Configuration
public class MonitoringConfig {
    
    /**
     * Configure custom meter registry for application metrics.
     */
    @Bean
    public MeterRegistry meterRegistry() {
        return new SimpleMeterRegistry();
    }
}