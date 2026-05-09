package com.mindly.service;

import com.mindly.client.AiVoiceClient;
import com.mindly.dto.AiAnalysisResponse;
import com.mindly.dto.VoiceDiaryResponse;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;

@Service
public class VoiceDiaryService {

    private final AiVoiceClient aiVoiceClient;
    private final List<VoiceDiaryResponse> history = new CopyOnWriteArrayList<>();

    public VoiceDiaryService(AiVoiceClient aiVoiceClient) {
        this.aiVoiceClient = aiVoiceClient;
    }

    public VoiceDiaryResponse process(MultipartFile file) {
        validateAudio(file);

        AiAnalysisResponse analysis = aiVoiceClient.analyze(file);
        VoiceDiaryResponse response = new VoiceDiaryResponse(
                UUID.randomUUID(),
                analysis.transcription(),
                analysis.emotion(),
                analysis.sentiment(),
                analysis.confidence(),
                analysis.provider(),
                Instant.now()
        );

        history.add(response);
        return response;
    }

    public List<VoiceDiaryResponse> listHistory() {
        return new ArrayList<>(history).stream()
                .sorted(Comparator.comparing(VoiceDiaryResponse::createdAt).reversed())
                .toList();
    }

    private void validateAudio(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new IllegalArgumentException("Envie um arquivo de audio valido.");
        }

        String contentType = file.getContentType();
        if (contentType == null || !contentType.startsWith("audio/")) {
            throw new IllegalArgumentException("O arquivo enviado precisa ser um audio.");
        }
    }
}
