export interface WordTiming {
  word: string;
  start_s: number;
  end_s?: number;
  emph?: number;
}

export type CaptionMode =
  | 'clean-block'
  | 'active-word'
  | 'editorial-minimal'
  | 'dim-highlight'
  | 'pill-box'
  | 'viral-3d-pop'
  | 'cartoon-clean-bottom';

export interface CaptionCue {
  id: number;
  start_s: number;
  end_s: number;
  speaker: string;
  color: string;
  mode?: CaptionMode;
  placement?: 'default' | 'split-seam';
  lines: string[];
  emphasis_word?: string | null;
  emphasis_accent?: boolean;
  emphasis_secondary?: boolean;
  emoji?: string | null;
  words?: WordTiming[];
}

export interface BannerSpec {
  enabled: boolean;
  mode?: 'bicolor-2line' | 'pill-tag' | 'headline-box' | 'none';
  line1?: string;
  line2?: string;
  start_s?: number;
  end_s?: number;
}

export interface CardItemSpec {
  num: string;
  label: string;
  trigger_s: number;
}

export interface CardSpec {
  type: 'progress' | 'quote' | 'stat';
  start_s: number;
  end_s: number;
  position?: 'lower-safe' | 'top-wall';
  eyebrow?: string;
  title?: string;
  items?: CardItemSpec[];
  quote?: string;
  source?: string;
  highlight?: string;
  value?: string;
  label?: string;
}

export interface LowerThirdSpec {
  start_s: number;
  end_s: number;
  name: string;
  role?: string;
  position?: 'bottom-left' | 'mid-left' | 'lower-left';
}

export interface InterstitialSpec {
  type: 'color-block' | 'editorial-pip';
  start_s: number;
  end_s: number;
  bg_color?: string;
  eyebrow?: string;
  headline?: string;
  accent_word?: string;
  subline?: string;
  lines?: string[];
  line_triggers_s?: number[];
  word_timings?: WordTiming[];
  hide_captions?: boolean;
  icon?: 'trojan' | 'shield' | 'alert' | 'bolt' | 'chart' | 'none';
  pip_size_px?: number;
  pip_pos?: 'center' | 'top-right' | 'top-center';
  pip_source?: 'base-circle' | 'card-only';
  pip_scale?: number;
  pip_object_position?: string;
  pip_video_public_path?: string;
  items?: Array<{ label: string; trigger_s?: number }>;
}

export interface ChevronListSpec {
  start_s: number;
  end_s: number;
  eyebrow?: string;
  title?: string;
  theme?: 'dark' | 'light';
  position?: 'lower-safe' | 'top-wall';
  items: Array<{ label: string; trigger_s: number }>;
}

export interface BrandSpec {
  enabled: boolean;
  mode: 'watermark' | 'outro' | 'both' | 'none';
  has_watermark?: boolean;
  has_outro?: boolean;
  logo_public_path?: string | null;
  outro_public_path?: string | null;
  outro_duration_s: number;
  outro_frames: number;
  outro_start_s: number;
  outro_bg_color: string;
  watermark_position: 'top-left' | 'top-right' | 'bottom-left';
  watermark_opacity: number;
  watermark_max_width_px: number;
  safe_top_y_px: number;
}

export interface ComicCardSpec {
  id: string;
  start_s: number;
  end_s: number;
  headline: string;
  subline?: string;
  bg_primary?: string;
  bg_secondary?: string;
  accent_color?: string;
  icon?: 'hooded' | 'bolt' | 'money' | 'lock' | 'skull' | 'chart' | 'none';
}

export interface StyleConfig {
  style_id: string;
  colors: {
    background: string;
    surface: string;
    surface_light?: string;
    interstitial_bg?: string;
    accent: string;
    accent_secondary?: string;
    accents?: string[];
    speakers: Record<string, string>;
    stroke: string;
    text_muted?: string;
    ink_dark?: string;
    ink_muted?: string;
    pill_bg?: string;
    pill_text?: string;
    brand_navy?: string;
    brand_lime?: string;
  };
  typography: {
    font_family: string;
    card_font_family?: string;
    mono_font_family?: string;
    caption_font_size_px: number;
    caption_pill_font_size_px?: number;
    banner_font_size_px: number;
    stroke_width_px: number;
    emphasis_font_boost: number;
    uppercase_captions?: boolean;
  };
  banner_mode: 'bicolor-2line' | 'pill-tag' | 'headline-box' | 'none';
  caption_mode: CaptionMode;
  caption_backing?: {
    enabled?: boolean;
    color?: string;
    border_radius_px?: number;
    padding_x_px?: number;
    padding_y_px?: number;
  };
  card_style?: string;
  safe_zone: {
    top_px: number;
    bottom_px: number;
    symmetric_x_padding_px: number;
    right_rail_x_px: number;
    banner_y_px: number;
    caption_y_px: number;
    caption_y_multiline_px?: number;
    caption_y_split_seam_px?: number;
    caption_max_y_px: number;
  };
}

export interface ResolvedClipSpec extends Record<string, unknown> {
  clip_id: string;
  campaign_id: string;
  width: number;
  height: number;
  fps: number;
  content_frames?: number;
  content_duration_s?: number;
  duration_frames: number;
  duration_s: number;
  style: StyleConfig;
  banner: BannerSpec;
  captions: CaptionCue[];
  cards: CardSpec[];
  lower_thirds?: LowerThirdSpec[];
  interstitials?: InterstitialSpec[];
  chevron_lists?: ChevronListSpec[];
  comic_cards?: ComicCardSpec[];
  brand?: BrandSpec;
}

export const DEFAULT_CLIP_SPEC: ResolvedClipSpec = {
  clip_id: 'preview',
  campaign_id: '_template',
  width: 1080,
  height: 1920,
  fps: 30,
  duration_frames: 180,
  duration_s: 6.0,
  style: {
    style_id: 'default',
    colors: {
      background: '#0B0D10',
      surface: '#141820',
      accent: '#EF4444',
      speakers: { host: '#38BDF8', guest: '#FFFFFF' },
      stroke: '#000000',
      text_muted: '#CBD5E1',
    },
    typography: {
      font_family: '"Arial Black", "Impact", "Inter", sans-serif',
      card_font_family: '"Arial", "Inter", sans-serif',
      mono_font_family: '"Consolas", "JetBrains Mono", monospace',
      caption_font_size_px: 44,
      banner_font_size_px: 48,
      stroke_width_px: 10,
      emphasis_font_boost: 1.15,
      uppercase_captions: true,
    },
    banner_mode: 'bicolor-2line',
    caption_mode: 'clean-block',
    safe_zone: {
      top_px: 180,
      bottom_px: 440,
      symmetric_x_padding_px: 164,
      right_rail_x_px: 920,
      banner_y_px: 285,
      caption_y_px: 1220,
      caption_y_multiline_px: 1190,
      caption_max_y_px: 1480,
    },
  },
  banner: { enabled: false },
  captions: [],
  cards: [],
  lower_thirds: [],
  interstitials: [],
  chevron_lists: [],
  comic_cards: [],
};
