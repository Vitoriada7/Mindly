import { Routes } from '@angular/router';

import { VoiceDiaryPageComponent } from './features/voice-diary/pages/voice-diary-page/voice-diary-page.component';

export const routes: Routes = [
  {
    path: '',
    component: VoiceDiaryPageComponent
  },
  {
    path: '**',
    redirectTo: ''
  }
];
