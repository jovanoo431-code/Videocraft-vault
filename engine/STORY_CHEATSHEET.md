# STORY_CHEATSHEET v7.0
Pipe: script.md->voice_pipeline.py(--draft-tts)->storyboard.json->sanitize_story.py->render_story.py --precheck->--render.
Captions: auto(words.tsv+script.md, digits 10/183/$100/DAY 10/5G, >=98% cov); NEVER write captions[].
`cartoon_diorama` auto-enables `cartoon-clean-bottom` (y=1530, white+6px black, #FDE047 active, 3-4w).

## Formats
- **v7.0 Living Cartoon 3-Act:** Shorts `55-75s` (150-210w) or Mini-Stories `90-165s` (240-440w), `--profile youtube_shorts_cartoon` (`45-178s`).
  - Act 1 `0-22%`: Tribal hook (`multi_town_aerial`+`brand_board_4`), visual rule (energy/money), `START` button, `WHO WINS?`
  - Act 2 `22-68%`: Gag escalation, deadpan remarks, 2-3w signs (`183 CRIMES`, `DAY 4`), fire/brawl/pinocchio nose.
  - Act 3 `68-100%`: Twist (`iron_gate_open`/`twist_drop_s`), zoom on 1 named hero (*Leo*,*Kade*,*Mia*)+`sad_story` punchline.
- **v6.0 Dark Tech 6-Beat:** `45-52s` (135-160w), `--profile youtube_shorts_3d`, B1 0-4s->B4 ReHook 48-58%->B6.

## Guardrails
- Cartoon: `CARTOON_NO_DASHBOARD_SLOP` (no `progress_upgrade`,`error_404_wall`,`task_manager`,`breaking_ticker`), `GAG_AND_CROWD_DENSITY` (>=65% 3D shots have `gags[]` or `crowd_count>=3`), `THREE_ACT_MUSIC_REQUIRED` (`meta.music_acts` >=2, rec 3: `curious`->`chaos`->`emotional`), `SIGN_WORD_LIMIT` (`street_sign_minimal` <=3 words).
- Pacing: S01<=1.8s+dyn cam; 0-15s<=2.5s; rest<=3.5s (v6<=3.0s); `transition_in`: `cut|whip_left|whip_right|zoom_punch`.
- v6.0: `HOOK_MUST_BE_CINEMATIC`, `BILLBOARD_MONOTONY` (<=2 consec,<=45%), `BINARY_EVENT_PERCENT_BUG`, `MAX_SCREEN_TEMPLATE_REUSE` (<=2x).
- Audio: `meta.music_acts` (0.8s xfade, -18dB duck, -28dB `rehook_drop_s`/`twist_drop_s`); VO tags `[excited]`,`[deadpan_joke]`,`[sad_story]`,`[whispering]`.
- SFX: `whoosh,pop,thud,boom,coin_cascade,zap,tick,riser,alarm,freeze,click,lever,cash_register,glimmer,punch,bell_ding,crowd_gasp,fire_crackle`.

## Catalog
- style: `cartoon_diorama` | `hybrid_textured` | `cel_comic`
- cartoon env: `town_diorama` (`faction_theme`: red/green/orange/cream/blue/mixed; `town_state`: thriving/chaotic/burning; `iron_gate`,`crowd_count` 0-10), `multi_town_aerial` (`district_labels`), `lab_chalkboard`, `stage_pitch`
- v6 env: `space_orbit`, `street_traffic`, `macro_device` (`device_type`: phone/pos_terminal/atm), `city_skyline`, `bedroom_desk`, `suburban_street`, `retail_store`, `tech_lab_vault`, `warehouse_giant`, `factory_exterior`
- cam_view: `wide_establishing,street_level,aerial_overview,board_closeup,hero_med,two_shot,closeup_reaction,over_shoulder,screen_closeup,low_dramatic,drone_high,orbit_wide,orbit_closeup,macro_hero`
- cam_move: `aerial_descend,snap_zoom_in,snap_zoom_out,diorama_orbit,whip_pan_entry,whip_pan_exit,static_breathe,push_in,pull_back,orbit_left,orbit_right,crane_up,pan_reveal,drone_flyover,dutch_punch,impact_shake`
- cartoon pose: `idle_alive,walk_cycle,talk_gesturing,cheer_jump,hammer_work,brawl_punch,slouch_chair,dead_flop,sneak_hide,press_button,carry_item,water_flowers,hold_torch`
- cartoon expr: `happy,excited,smug,angry_rage,shocked,sweating_nervous,dead_xx,gangster_shades,sad_broken,villain_glare`
- gags[]: `overhead_energy_bar,street_sign_minimal,cartoon_fire_smoke,comic_punch_burst,pinocchio_nose,carry_prop(money_bag|stolen_tv|hammer|torch|watering_can|red_rules_book|megaphone),start_button_pedestal,todo_board,brand_board_4,scoreboard_ranking,coin_pile_hide,iron_gate_open`
- cast: `faction_color,badge_text,antenna,outfit_style(hoodie|lab_coat|tshirt)` or v6 `skin,hair_style,hair_color,outfit_style,outfit_color,accessories`
