package com.mindly.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "mindly.ai-service")
public record AiServiceProperties(
        String baseUrl,
        String analyzePath
) {
}
