package com.mindly.client;

import com.mindly.config.AiServiceProperties;
import com.mindly.dto.AiAnalysisResponse;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.MediaType;
import org.springframework.http.client.MultipartBodyBuilder;
import org.springframework.stereotype.Component;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.reactive.function.BodyInserters;
import org.springframework.web.reactive.function.client.WebClient;

import java.io.IOException;

@Component
public class AiVoiceClient {

    private final WebClient aiWebClient;
    private final AiServiceProperties properties;

    public AiVoiceClient(WebClient aiWebClient, AiServiceProperties properties) {
        this.aiWebClient = aiWebClient;
        this.properties = properties;
    }

    public AiAnalysisResponse analyze(MultipartFile file) {
        MultipartBodyBuilder builder = new MultipartBodyBuilder();
        builder.part("file", toResource(file))
                .filename(resolveFilename(file))
                .contentType(resolveContentType(file));

        return aiWebClient.post()
                .uri(properties.analyzePath())
                .contentType(MediaType.MULTIPART_FORM_DATA)
                .body(BodyInserters.fromMultipartData(builder.build()))
                .retrieve()
                .bodyToMono(AiAnalysisResponse.class)
                .block();
    }

    private ByteArrayResource toResource(MultipartFile file) {
        try {
            byte[] bytes = file.getBytes();
            return new ByteArrayResource(bytes) {
                @Override
                public String getFilename() {
                    return resolveFilename(file);
                }
            };
        } catch (IOException exception) {
            throw new IllegalArgumentException("Nao foi possivel ler o arquivo de audio.", exception);
        }
    }

    private String resolveFilename(MultipartFile file) {
        String originalFilename = file.getOriginalFilename();
        return originalFilename == null || originalFilename.isBlank() ? "voice-diary.webm" : originalFilename;
    }

    private MediaType resolveContentType(MultipartFile file) {
        String contentType = file.getContentType();
        return contentType == null || contentType.isBlank()
                ? MediaType.APPLICATION_OCTET_STREAM
                : MediaType.parseMediaType(contentType);
    }
}
