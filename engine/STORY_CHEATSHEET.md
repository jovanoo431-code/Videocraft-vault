# STORY_CHEATSHEET v5.2
Pipe: `script.md`->`voice_pipeline.py`->`storyboard.json`->`sanitize_story.py`->`render_story.py --precheck`->`--render` (`READY_FOR_YOUTUBE`).
Captions: NEVER write `captions[]`; auto-compiled from `words.tsv` (`viral-3d-pop`, hidden on `comic_2d`).
7-Beat(60-72s): Hook 0-6s->Fact 7-15s->Dialog 15-26s->Scale 26-40s->Drop 40-54s(`rehook_drop_s`)->Reveal 54-62s->Paradox 62-70s.
Rules: shot 1.5-2.8s(max 3.5s); max 1 `comic_2d`; max 5x/env & 2 consec `(env,cam_view)`; no dup screens; `price_sign` `start!=end`; `rehook_drop_s`->`closeup_reaction`/`hero_med`; `coin_river_rain`=money ONLY; screens max 3-4w; offset `center_hero` before screens; zero XYZ.

## Catalog
- style: hybrid_textured|cel_comic (`render_style_override`)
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
- screen: counter_hero,progress_upgrade,task_manager,stadium_flipboard,live_feed_wall,price_sign,hang_tag,countdown_clock,desk_calendar
- prop: object_pile(ram/coins/boxes/cash),giant_padlock,quantum_chandelier,truck_stage,freeze_console,pallet_stacks
- fx: coin_river_rain,electric_arcs,shockwave_ring,freeze_beam
- sfx: whoosh,pop,thud,boom,coin_cascade,zap,tick,riser,alarm,freeze,click,lever,cash_register,glimmer
