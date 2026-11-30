export interface CaptionCue {
  id: number;
  startSec: number;
  endSec: number;
  speaker: 'host' | 'vicity';
  color: string;
  lines: string[];
  emphasisWord?: string;
  emphasisAccent?: boolean;
  emoji?: string;
}

export const HOST_COLOR = '#38BDF8';
export const VICITY_COLOR = '#FFFFFF';
export const ACCENT_RED = '#EF4444';

export const CAPTION_CUES: CaptionCue[] = [
  { id: 1, startSec: 0.00, endSec: 0.62, speaker: 'host', color: HOST_COLOR, lines: ['HAVE YOU GOT INTO'] },
  { id: 2, startSec: 0.62, endSec: 1.22, speaker: 'host', color: HOST_COLOR, lines: ['A RELATIONSHIP'] },
  { id: 3, startSec: 1.22, endSec: 1.74, speaker: 'host', color: HOST_COLOR, lines: ['ARE YOU COOL WITH'] },
  { id: 4, startSec: 1.74, endSec: 2.667, speaker: 'host', color: HOST_COLOR, lines: ['SHARING PASSWORDS?'], emphasisWord: 'PASSWORDS', emoji: '🔐📱' },

  { id: 5, startSec: 2.667, endSec: 3.48, speaker: 'vicity', color: VICITY_COLOR, lines: ['IT DEPENDS'] },
  { id: 6, startSec: 3.48, endSec: 4.28, speaker: 'vicity', color: VICITY_COLOR, lines: ['ON THE RELATIONSHIP'] },
  { id: 7, startSec: 4.28, endSec: 4.88, speaker: 'host', color: HOST_COLOR, lines: ['OKAY'] },
  { id: 8, startSec: 4.88, endSec: 5.34, speaker: 'vicity', color: VICITY_COLOR, lines: ['I MEAN A'] },
  { id: 9, startSec: 5.34, endSec: 6.52, speaker: 'vicity', color: VICITY_COLOR, lines: ['DATING RELATIONSHIP'], emphasisWord: 'DATING', emphasisAccent: true },
  { id: 10, startSec: 6.52, endSec: 7.02, speaker: 'vicity', color: VICITY_COLOR, lines: ['IT DEPENDS'] },

  { id: 11, startSec: 7.02, endSec: 8.17, speaker: 'vicity', color: VICITY_COLOR, lines: ['I THINK SOME THINGS'] },
  { id: 12, startSec: 8.17, endSec: 9.65, speaker: 'vicity', color: VICITY_COLOR, lines: ['ARE RESERVED', 'FOR YOUR'] },
  { id: 13, startSec: 9.65, endSec: 10.37, speaker: 'vicity', color: VICITY_COLOR, lines: ['FIANCÉE'], emphasisWord: 'FIANCÉE', emphasisAccent: true },
  { id: 14, startSec: 10.37, endSec: 10.72, speaker: 'host', color: HOST_COLOR, lines: ['OKAY'] },
  { id: 15, startSec: 10.72, endSec: 11.39, speaker: 'vicity', color: VICITY_COLOR, lines: ['SOME THINGS ARE'] },
  { id: 16, startSec: 11.39, endSec: 12.17, speaker: 'vicity', color: VICITY_COLOR, lines: ['RESERVED FOR', 'YOUR WIFE'], emphasisWord: 'WIFE', emphasisAccent: true },

  { id: 17, startSec: 12.17, endSec: 12.91, speaker: 'vicity', color: VICITY_COLOR, lines: ["BUT IF I'M IN"] },
  { id: 18, startSec: 12.91, endSec: 14.41, speaker: 'vicity', color: VICITY_COLOR, lines: ['SOMETHING SERIOUS'], emphasisWord: 'SERIOUS', emphasisAccent: true },
  { id: 19, startSec: 14.41, endSec: 15.73, speaker: 'vicity', color: VICITY_COLOR, lines: ["AND I'M REALLY IN THE"] },
  { id: 20, startSec: 15.73, endSec: 16.27, speaker: 'vicity', color: VICITY_COLOR, lines: ['INTENTIONS'] },
  { id: 21, startSec: 16.27, endSec: 16.66, speaker: 'vicity', color: VICITY_COLOR, lines: ['FOR US TO GROW'] },
  { id: 22, startSec: 16.66, endSec: 17.08, speaker: 'host', color: HOST_COLOR, lines: ['YEAH'] },
  { id: 23, startSec: 17.08, endSec: 18.05, speaker: 'vicity', color: VICITY_COLOR, lines: ['I WOULD WANT'] },
  { id: 24, startSec: 18.05, endSec: 18.92, speaker: 'vicity', color: VICITY_COLOR, lines: ['US TO HAVE', 'PASSWORDS'], emphasisWord: 'PASSWORDS', emphasisAccent: true },
  { id: 25, startSec: 18.92, endSec: 20.40, speaker: 'vicity', color: VICITY_COLOR, lines: ['AND ALL THAT STUFF', 'BECAUSE'] },

  { id: 26, startSec: 20.40, endSec: 21.37, speaker: 'host', color: HOST_COLOR, lines: ['WAIT, YOU WOULD?!'], emphasisWord: 'WOULD', emoji: '😳⚡' },
  { id: 27, startSec: 21.37, endSec: 21.77, speaker: 'host', color: HOST_COLOR, lines: ["Y'ALL WOULD?!"] },
  { id: 28, startSec: 21.77, endSec: 22.53, speaker: 'vicity', color: VICITY_COLOR, lines: ['I WOULD', 'ABSOLUTELY'], emphasisWord: 'ABSOLUTELY', emphasisAccent: true },
  { id: 29, startSec: 22.53, endSec: 23.93, speaker: 'host', color: HOST_COLOR, lines: ["OKAY I DON'T", 'NEED IT'] },

  { id: 30, startSec: 23.93, endSec: 24.82, speaker: 'vicity', color: VICITY_COLOR, lines: ['BUT IF YOU —'] },
  { id: 31, startSec: 24.82, endSec: 26.05, speaker: 'vicity', color: VICITY_COLOR, lines: ["I WOULDN'T HAVE", 'A PROBLEM'] },
  { id: 32, startSec: 26.05, endSec: 27.74, speaker: 'vicity', color: VICITY_COLOR, lines: ['I THINK REMEMBER', "'DRE 3000"], emphasisWord: '3000' },
  { id: 33, startSec: 27.74, endSec: 28.76, speaker: 'vicity', color: VICITY_COLOR, lines: ['HAD THAT SONG', 'ERYKAH BADU'] },
  { id: 34, startSec: 28.76, endSec: 29.39, speaker: 'vicity', color: VICITY_COLOR, lines: ['HE SAID CHALLENGE'], emphasisWord: 'CHALLENGE', emphasisAccent: true },
  { id: 35, startSec: 29.39, endSec: 30.69, speaker: 'vicity', color: VICITY_COLOR, lines: ['LEAVE YOUR PHONE', 'FACE UP'], emphasisWord: 'PHONE' },
  { id: 36, startSec: 30.69, endSec: 31.19, speaker: 'vicity', color: VICITY_COLOR, lines: ['UNLOCKED'], emphasisWord: 'UNLOCKED', emphasisAccent: true },
  { id: 37, startSec: 31.19, endSec: 32.15, speaker: 'vicity', color: VICITY_COLOR, lines: ['WITHOUT THROWING YOUR'] },
  { id: 38, startSec: 32.15, endSec: 32.92, speaker: 'vicity', color: VICITY_COLOR, lines: ['B*TCH OFF BALANCE'] },
  { id: 39, startSec: 32.92, endSec: 33.47, speaker: 'host', color: HOST_COLOR, lines: ['YEAH'] },

  { id: 40, startSec: 33.55, endSec: 34.95, speaker: 'vicity', color: VICITY_COLOR, lines: ['IF YOU REALLY', 'LOCKED IN'], emphasisWord: 'LOCKED' },
  { id: 41, startSec: 34.95, endSec: 35.43, speaker: 'vicity', color: VICITY_COLOR, lines: ['AND YOU HONEST'], emphasisWord: 'HONEST', emphasisAccent: true },
  { id: 42, startSec: 35.43, endSec: 36.01, speaker: 'vicity', color: VICITY_COLOR, lines: ['AND ALL THAT STUFF'] },
  { id: 43, startSec: 36.01, endSec: 36.81, speaker: 'vicity', color: VICITY_COLOR, lines: ['YOU SHOULD BE CUZ'] },
  { id: 44, startSec: 36.81, endSec: 37.65, speaker: 'vicity', color: VICITY_COLOR, lines: ['SAY IF SOMETHING', 'HAPPENS'] },
  { id: 45, startSec: 37.65, endSec: 38.43, speaker: 'vicity', color: VICITY_COLOR, lines: ['AND I NEED', 'YOU TO GO'] },
  { id: 46, startSec: 38.43, endSec: 39.15, speaker: 'vicity', color: VICITY_COLOR, lines: ['IN MY PHONE OR'] },
  { id: 47, startSec: 39.15, endSec: 40.10, speaker: 'vicity', color: VICITY_COLOR, lines: ['SOMETHING ON', 'MY COMPUTER'] },
  { id: 48, startSec: 40.10, endSec: 41.05, speaker: 'vicity', color: VICITY_COLOR, lines: ['TO GET', 'SOMETHING AND'] },

  { id: 49, startSec: 41.80, endSec: 42.98, speaker: 'host', color: HOST_COLOR, lines: ["YOU CAN'T"] },
  { id: 50, startSec: 42.98, endSec: 44.00, speaker: 'host', color: HOST_COLOR, lines: ["CUZ YOU DON'T", 'KNOW THE PASSWORD'], emphasisWord: 'PASSWORD' },

  { id: 51, startSec: 44.00, endSec: 44.32, speaker: 'vicity', color: VICITY_COLOR, lines: ['RIGHT'] },
  { id: 52, startSec: 44.32, endSec: 45.20, speaker: 'vicity', color: VICITY_COLOR, lines: ["OR IF I'M", 'ON BOGUS'], emphasisWord: 'BOGUS', emphasisAccent: true },
  { id: 53, startSec: 45.20, endSec: 45.92, speaker: 'vicity', color: VICITY_COLOR, lines: ['YOU KNOW', "WHAT I'M SAYIN'"] },
  { id: 54, startSec: 45.92, endSec: 46.85, speaker: 'vicity', color: VICITY_COLOR, lines: ["IF I'M ON DUMMY"], emphasisWord: 'DUMMY', emphasisAccent: true },
  { id: 55, startSec: 47.55, endSec: 48.55, speaker: 'vicity', color: VICITY_COLOR, lines: ["AH I CAN'T", 'I GOT IT'] },
  { id: 56, startSec: 48.55, endSec: 49.38, speaker: 'vicity', color: VICITY_COLOR, lines: ["Y'KNOW?"], emoji: '🤫🔑' },
  { id: 57, startSec: 49.38, endSec: 49.97, speaker: 'host', color: HOST_COLOR, lines: ['RIGHT'] },
];
