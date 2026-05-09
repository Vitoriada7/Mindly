package com.mindly.controller;

import com.mindly.dto.VoiceDiaryResponse;
import com.mindly.service.VoiceDiaryService;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

import java.util.List;

@RestController
@RequestMapping("/api/voice-diary")
public class VoiceDiaryController {

    private final VoiceDiaryService voiceDiaryService;

    public VoiceDiaryController(VoiceDiaryService voiceDiaryService) {
        this.voiceDiaryService = voiceDiaryService;
    }

    @PostMapping(consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public VoiceDiaryResponse processVoiceDiary(@RequestParam("file") MultipartFile file) {
        return voiceDiaryService.process(file);
    }

    @GetMapping("/history")
    public List<VoiceDiaryResponse> listHistory() {
        return voiceDiaryService.listHistory();
    }
}
