package com.mindly.dto;

import java.time.Instant;
import java.util.UUID;

public record VoiceDiaryResponse(
        UUID id,
        String transcription,
        String emotion,
        String sentiment,
        double confidence,
        String provider,
        Instant createdAt
) {
}
