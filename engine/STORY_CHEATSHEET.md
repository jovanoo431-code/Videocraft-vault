# STORY_CHEATSHEET v5.3
Pipe: `script.md`->`voice_pipeline.py`->`storyboard.json`->`sanitize_story.py`->`render_story.py --precheck`->`--render`(`READY_FOR_YOUTUBE`).
Captions: NEVER write `captions[]`; auto-compiled from `words.tsv`(`viral-3d-pop`, hidden on `comic_2d`).
6-Beat(45-52s,135-160w): B1 Hook 0-4s->B2 Impact 4-12s->B3 Dialog 12-21s->B4 Escalate+ReHook 21-29s(`rehook_drop_s` 48-58%)->B5 Mechanism 29-41s->B6 Paradox 41-50s.
Rules: S01<=1.8s(err>2s)+dynamic `cam_move`(push_in/dutch_punch/crane_up/orbit_left/orbit_right/impact_shake); 0-15s<=2.5s; rest<=3s(warn>2.6s); `rehook_drop_s` 42-62%(err>62%) frontal; max 1 `comic_2d`; max 5x/env & 2 consec `(env,cam_view)`; no dup screens; `price_sign` `start!=end`; `coin_river_rain`=money ONLY; screens>=32% width & <=3w/label; offset `center_hero` before screens; 8smp+OIDN+Bloom; inspect `_precheck`+`_precheck_hd`; 0 XYZ.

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
- screen: counter_hero,progress_upgrade,task_manager,stadium_flipboard,live_feed_wall,price_sign,hang_tag,countdown_clock,desk_calendar,video_grid_vanish(2x3 DELETED),error_404_wall(404+bar),breaking_ticker(NEWS+stat),timeline_wipe(era wipe)
- prop: object_pile(ram/coins/boxes/cash),giant_padlock,quantum_chandelier,truck_stage,freeze_console,pallet_stacks
- fx: coin_river_rain,electric_arcs,shockwave_ring,freeze_beam
- sfx: whoosh,pop,thud,boom,coin_cascade,zap,tick,riser,alarm,freeze,click,lever,cash_register,glimmer
