export interface VoiceDiaryEntry {
  id: string;
  transcription: string;
  emotion: string;
  sentiment: string;
  confidence: number;
  provider: string;
  createdAt: string;
}
