# STORY_CHEATSHEET v5.4
Pipe: `script.md`->`voice_pipeline.py`->`storyboard.json`->`sanitize_story.py`->`render_story.py --precheck`->`--render`.
Captions: auto-compiled (`words.tsv`+`script.md`, `80%` kept, min 0.25s, +0.40s tail); NEVER write `captions[]`.
6-Beat(45-52s,135-160w): B1 0-4s->B2 4-12s->B3 12-21s->B4 ReHook 21-29s(48-58%)->B5 29-41s->B6 41-50s.
Rules: S01<=1.8s+dyn cam; 0-15s<=2.5s; rest<=3s; `rehook_drop_s` 42-62% frontal; max 1 `comic_2d`(audio-synced); max 4x/env & 2 consec `(env,cam)`; `MOOD_MISMATCH`(no happy/celebrate on loss/wiped); `SCREEN_DIRECTION_BUG`(WIPED/LOST rises 0->80); no dup screens; `price_sign` `start!=end`; `coin_river_rain`=gains, loss=`money_burn_down`; `retail_store`=shops, `tech_lab_vault`=servers/code; `video_grid_vanish` `tiles[]`; screens>=32% inside `[4..96%]`; offset `center_hero` before screens; 8smp+OIDN+Bloom; check `_precheck`+`_precheck_hd`; 0 XYZ.

## Catalog
- style: hybrid_textured|cel_comic (`render_style_override`), `music_track`: "auto"
- slots: center_hero,left_actor,right_actor,bg_screen,hero_prop
- env(+extra): warehouse_giant(desk_chair),bedroom_desk(desk_chair,window_peek),tech_lab_vault(desk_chair),suburban_street(curb_seat),retail_store(desk_chair),city_skyline(rooftop_hang),factory_exterior
- cam_view: hero_med,closeup_reaction,two_shot,wide_establish,over_shoulder,screen_closeup,low_dramatic,drone_high
- cam_move: static_breathe,push_in,pull_back,orbit_left,orbit_right,crane_up,pan_reveal,drone_flyover,dutch_punch,impact_shake
- light: bright_day,dramatic_lab,moody_overcast,neon_hype,cold_freeze
- pose: stand_idle,talk_gesturing,point_up,arms_raised_celebrate,sit_desk_lean,sit_curb_sad,hands_on_head_panic,window_peek,pull_lever,hold_megaphone
- expr: neutral,smug,shocked,angry,happy,worried,deadpan,manic_grin,sad_curb
- hair: short_neat,spiky,side_part,curly_top,hooded_none,bald,bob
- outfit: knit_sweater,hoodie,shirt_tie,hivis_vest,flannel,mystery_hood,tshirt
- acc: headphones,hard_hat,beanie,glasses,megaphone,lanyard_badge,hood_shadow,smartphone
- screen: counter_hero,progress_upgrade,task_manager,stadium_flipboard,live_feed_wall,price_sign,hang_tag,countdown_clock,desk_calendar,video_grid_vanish(`tiles[]`),error_404_wall,breaking_ticker,timeline_wipe
- prop: object_pile(ram/coins/boxes/cash),giant_padlock,quantum_chandelier,truck_stage,freeze_console,pallet_stacks
- fx: coin_river_rain,money_burn_down,electric_arcs,shockwave_ring,freeze_beam
- sfx: whoosh,pop,thud,boom,coin_cascade,zap,tick,riser,alarm,freeze,click,lever,cash_register,glimmer
