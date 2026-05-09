import { Component, EventEmitter, OnDestroy, Output, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressBarModule } from '@angular/material/progress-bar';

@Component({
  selector: 'app-audio-recorder',
  standalone: true,
  imports: [MatButtonModule, MatIconModule, MatProgressBarModule],
  templateUrl: './audio-recorder.component.html',
  styleUrl: './audio-recorder.component.scss'
})
export class AudioRecorderComponent implements OnDestroy {
  @Output() audioReady = new EventEmitter<Blob>();

  protected readonly isRecording = signal(false);
  protected readonly error = signal<string | null>(null);

  private mediaRecorder?: MediaRecorder;
  private stream?: MediaStream;
  private chunks: BlobPart[] = [];

  async startRecording(): Promise<void> {
    this.error.set(null);

    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      this.chunks = [];
      this.mediaRecorder = new MediaRecorder(this.stream, { mimeType: this.resolveMimeType() });

      this.mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          this.chunks.push(event.data);
        }
      };

      this.mediaRecorder.onstop = () => {
        const audio = new Blob(this.chunks, { type: this.mediaRecorder?.mimeType || 'audio/webm' });
        this.audioReady.emit(audio);
        this.stopStream();
      };

      this.mediaRecorder.start();
      this.isRecording.set(true);
    } catch {
      this.error.set('Nao foi possivel acessar o microfone.');
      this.stopStream();
    }
  }

  stopRecording(): void {
    if (this.mediaRecorder && this.mediaRecorder.state !== 'inactive') {
      this.mediaRecorder.stop();
    }
    this.isRecording.set(false);
  }

  ngOnDestroy(): void {
    this.stopStream();
  }

  private resolveMimeType(): string {
    return MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
      ? 'audio/webm;codecs=opus'
      : 'audio/webm';
  }

  private stopStream(): void {
    this.stream?.getTracks().forEach((track) => track.stop());
    this.stream = undefined;
  }
}
