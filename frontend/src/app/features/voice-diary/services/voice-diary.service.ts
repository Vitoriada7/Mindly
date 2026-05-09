import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { environment } from '../../../../environments/environment';
import { VoiceDiaryEntry } from '../models/voice-diary-entry.model';

@Injectable({
  providedIn: 'root'
})
export class VoiceDiaryService {
  private readonly baseUrl = `${environment.apiBaseUrl}/voice-diary`;

  constructor(private readonly http: HttpClient) {}

  processAudio(audio: Blob): Observable<VoiceDiaryEntry> {
    const formData = new FormData();
    formData.append('file', audio, 'mindly-entry.webm');

    return this.http.post<VoiceDiaryEntry>(this.baseUrl, formData);
  }

  listHistory(): Observable<VoiceDiaryEntry[]> {
    return this.http.get<VoiceDiaryEntry[]>(`${this.baseUrl}/history`);
  }
}
