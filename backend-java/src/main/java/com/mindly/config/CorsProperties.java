package com.mindly.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.util.List;

@ConfigurationProperties(prefix = "mindly.cors")
public record CorsProperties(List<String> allowedOrigins) {
}
