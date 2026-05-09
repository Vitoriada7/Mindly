import { DatePipe, PercentPipe } from '@angular/common';
import { Component, OnInit, signal } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatChipsModule } from '@angular/material/chips';
import { MatDividerModule } from '@angular/material/divider';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';

import { AudioRecorderComponent } from '../../components/audio-recorder/audio-recorder.component';
import { VoiceDiaryEntry } from '../../models/voice-diary-entry.model';
import { VoiceDiaryService } from '../../services/voice-diary.service';

@Component({
  selector: 'app-voice-diary-page',
  standalone: true,
  imports: [
    AudioRecorderComponent,
    DatePipe,
    MatCardModule,
    MatChipsModule,
    MatDividerModule,
    MatIconModule,
    MatProgressSpinnerModule,
    PercentPipe
  ],
  templateUrl: './voice-diary-page.component.html',
  styleUrl: './voice-diary-page.component.scss'
})
export class VoiceDiaryPageComponent implements OnInit {
  protected readonly latestEntry = signal<VoiceDiaryEntry | null>(null);
  protected readonly history = signal<VoiceDiaryEntry[]>([]);
  protected readonly isUploading = signal(false);
  protected readonly error = signal<string | null>(null);

  constructor(private readonly voiceDiaryService: VoiceDiaryService) {}

  ngOnInit(): void {
    this.loadHistory();
  }

  processAudio(audio: Blob): void {
    this.isUploading.set(true);
    this.error.set(null);

    this.voiceDiaryService.processAudio(audio).subscribe({
      next: (entry) => {
        this.latestEntry.set(entry);
        this.history.update((items) => [entry, ...items]);
        this.isUploading.set(false);
      },
      error: (error: Error) => {
        this.error.set(error.message);
        this.isUploading.set(false);
      }
    });
  }

  private loadHistory(): void {
    this.voiceDiaryService.listHistory().subscribe({
      next: (entries) => this.history.set(entries),
      error: (error: Error) => this.error.set(error.message)
    });
  }
}
