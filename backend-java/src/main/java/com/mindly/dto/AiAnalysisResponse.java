package com.mindly.dto;

import com.fasterxml.jackson.annotation.JsonProperty;

public record AiAnalysisResponse(
        String transcription,
        String emotion,
        String sentiment,
        double confidence,
        @JsonProperty("provider")
        String provider
) {
}
