export interface CaptionCue {
  id: number;
  startSec: number;
  endSec: number;
  speaker: 'host' | 'vicity';
  color: string;
  text: string;
  emphasisWord?: string;
  emphasisAccent?: boolean;
  emoji?: string;
}

export const HOST_COLOR = '#38BDF8';
export const VICITY_COLOR = '#FFFFFF';
export const ACCENT_RED = '#EF4444';

export const CAPTION_CUES: CaptionCue[] = [
  { id: 1, startSec: 0.00, endSec: 0.65, speaker: 'host', color: HOST_COLOR, text: 'GIVE US ONE' },
  { id: 2, startSec: 0.65, endSec: 1.57, speaker: 'host', color: HOST_COLOR, text: 'INDUSTRY SECRET', emphasisWord: 'SECRET', emoji: '🤫🎙️' },
  { id: 3, startSec: 1.57, endSec: 2.43, speaker: 'vicity', color: VICITY_COLOR, text: 'THAT YOU NEED' },
  { id: 4, startSec: 2.43, endSec: 3.55, speaker: 'vicity', color: VICITY_COLOR, text: 'A BUDGET TO DO ANYTHING', emphasisWord: 'BUDGET', emphasisAccent: true },
  { id: 5, startSec: 4.33, endSec: 5.25, speaker: 'vicity', color: VICITY_COLOR, text: 'YOU CAN BE —' },
  { id: 6, startSec: 5.25, endSec: 6.37, speaker: 'vicity', color: VICITY_COLOR, text: 'ORGANIC IS REAL', emphasisWord: 'ORGANIC', emphasisAccent: true },
  { id: 7, startSec: 6.37, endSec: 7.33, speaker: 'vicity', color: VICITY_COLOR, text: 'AND IT CAN HAPPEN' },
  { id: 8, startSec: 7.33, endSec: 8.55, speaker: 'vicity', color: VICITY_COLOR, text: 'BUT THE SECRET', emphasisWord: 'SECRET' },
  { id: 9, startSec: 8.55, endSec: 9.28, speaker: 'vicity', color: VICITY_COLOR, text: 'THEY USED TO TELL' },
  { id: 10, startSec: 9.28, endSec: 10.12, speaker: 'vicity', color: VICITY_COLOR, text: "PEOPLE — TRYIN' TO MAKE" },
  { id: 11, startSec: 10.12, endSec: 10.99, speaker: 'vicity', color: VICITY_COLOR, text: 'PEOPLE BELIEVE IS THAT' },
  { id: 12, startSec: 10.99, endSec: 11.97, speaker: 'vicity', color: VICITY_COLOR, text: "IF IT DIDN'T GO, IT WAS —" },
  { id: 13, startSec: 11.97, endSec: 12.98, speaker: 'vicity', color: VICITY_COLOR, text: 'NOW YEAH YOU CAN' },
  { id: 14, startSec: 12.98, endSec: 13.45, speaker: 'vicity', color: VICITY_COLOR, text: 'HAVE A BUDGET', emphasisWord: 'BUDGET' },
  { id: 15, startSec: 13.45, endSec: 14.00, speaker: 'vicity', color: VICITY_COLOR, text: 'AND STILL NOT GO' },
  { id: 16, startSec: 14.00, endSec: 14.49, speaker: 'vicity', color: VICITY_COLOR, text: 'CUZ YOU STILL NEED' },
  { id: 17, startSec: 14.49, endSec: 15.05, speaker: 'vicity', color: VICITY_COLOR, text: 'THE PRODUCT', emphasisWord: 'PRODUCT', emphasisAccent: true },
  { id: 18, startSec: 15.05, endSec: 15.55, speaker: 'vicity', color: VICITY_COLOR, text: 'AND IT STILL NEED' },
  { id: 19, startSec: 15.55, endSec: 16.05, speaker: 'vicity', color: VICITY_COLOR, text: 'TO BE DOPE', emphasisWord: 'DOPE', emphasisAccent: true },
  { id: 20, startSec: 16.05, endSec: 16.65, speaker: 'vicity', color: VICITY_COLOR, text: 'AND IT STILL GOTTA BE' },
  { id: 21, startSec: 16.65, endSec: 17.40, speaker: 'vicity', color: VICITY_COLOR, text: 'REAL', emphasisWord: 'REAL', emphasisAccent: true },
  { id: 22, startSec: 17.40, endSec: 18.17, speaker: 'vicity', color: VICITY_COLOR, text: 'AND PEOPLE HAS TO' },
  { id: 23, startSec: 18.17, endSec: 18.70, speaker: 'vicity', color: VICITY_COLOR, text: 'CONNECT', emphasisWord: 'CONNECT', emphasisAccent: true },
  { id: 24, startSec: 18.70, endSec: 19.65, speaker: 'vicity', color: VICITY_COLOR, text: 'THEY HAVE TO CONNECT TO IT', emphasisWord: 'CONNECT' },
  { id: 25, startSec: 19.65, endSec: 20.33, speaker: 'vicity', color: VICITY_COLOR, text: "SO THAT'S REAL", emphasisWord: 'REAL' },
  { id: 26, startSec: 20.33, endSec: 21.55, speaker: 'vicity', color: VICITY_COLOR, text: 'BUT THE WHOLE —' },
  { id: 27, startSec: 21.95, endSec: 22.85, speaker: 'vicity', color: VICITY_COLOR, text: 'ANYTHING & EVERYTHING' },
  { id: 28, startSec: 22.85, endSec: 24.10, speaker: 'vicity', color: VICITY_COLOR, text: "YOU SEE THAT'S ORGANIC", emphasisWord: 'ORGANIC', emphasisAccent: true },
  { id: 29, startSec: 24.10, endSec: 25.35, speaker: 'vicity', color: VICITY_COLOR, text: 'IT TOOK A BUDGET', emphasisWord: 'BUDGET', emphasisAccent: true },
  { id: 30, startSec: 25.35, endSec: 26.00, speaker: 'vicity', color: VICITY_COLOR, text: 'TO GET THERE FIRST', emoji: '💰🔥' },
  { id: 31, startSec: 26.00, endSec: 26.70, speaker: 'host', color: HOST_COLOR, text: 'OKAY' },
  { id: 32, startSec: 26.70, endSec: 28.40, speaker: 'vicity', color: VICITY_COLOR, text: 'IT TOOK GAS TO', emphasisWord: 'GAS', emphasisAccent: true },
  { id: 33, startSec: 28.40, endSec: 29.57, speaker: 'vicity', color: VICITY_COLOR, text: 'MOVE THE MACHINE', emphasisWord: 'MACHINE', emoji: '⛽⚙️' },
];
