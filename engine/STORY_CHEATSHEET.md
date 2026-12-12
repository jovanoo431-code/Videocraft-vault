# STORY_CHEATSHEET v6.0
Pipe: script.md->voice_pipeline.py->storyboard.json->sanitize_story.py->render_story.py --precheck->--render.
Captions: auto(words.tsv+script.md, digits 10/$3/31/24/5G, min 0.25s, +0.4s tail); NEVER write captions[].
6-Beat(45-52s,135-160w): B1 0-4s->B2 4-12s->B3 12-21s->B4 ReHook 21-29s(48-58%)->B5 29-41s->B6 41-50s.
Rules:
- HOOK_MUST_BE_CINEMATIC: S01<=1.8s+dyn cam; no room+actor+% TV; use space_orbit,macro_device,street_traffic,city_skyline+blackout_wave,comic_2d, or action.
- BILLBOARD_MONOTONY: <=2 consec actor+screen, <=45% total; alternate cinema sets, macro_device, reaction.
- BINARY_EVENT_PERCENT_BUG: no %/progress_upgrade/error_404_wall on DECLINED/OFFLINE/LOCKED/DEAD/FROZEN/NO CASH; use status_alert/phone_screen_ui/system_grid_offline.
- MAX_SCREEN_TEMPLATE_REUSE: <=2x/tpl; WRONG_ENV_FOR_TOPIC: no factory_exterior on flights/banks, no warehouse_giant on markets/cards.
- Pacing: 0-15s<=2.5s, rest<=3s; rehook_drop_s 42-62% frontal; <=1 comic_2d(Dark Tech); <=4x/env, <=2 consec (env,cam).
- Faces: no deadpan on shock/`?` (shocked,worried,confused,intense); no happy/celebrate on loss; hands_on_head_panic=temples; auto margin/occlusion guards.
- Audio: music_track:"auto" (music/ or auto tension bed+drop); SFX: boom,click,pop,riser,thud,whoosh.

## Catalog
- style: hybrid_textured|cel_comic, slots: center_hero,left_actor,right_actor,bg_screen,hero_prop
- env: space_orbit(orbit_wide,orbit_closeup,env_fx:"satellites_fail"), street_traffic, macro_device(macro_hero,device_type:"phone"|"pos_terminal"|"atm"), city_skyline(rooftop_hang,env_fx:"blackout_wave"), bedroom_desk(desk_chair,window_peek), suburban_street(curb_seat), retail_store, tech_lab_vault, warehouse_giant, factory_exterior
- cam_view: hero_med,closeup_reaction,two_shot,wide_establish,over_shoulder,screen_closeup,low_dramatic,drone_high,orbit_wide,orbit_closeup,macro_hero
- cam_move: static_breathe,push_in,pull_back,orbit_left,orbit_right,crane_up,pan_reveal,drone_flyover,dutch_punch,impact_shake
- light: bright_day,dramatic_lab,moody_overcast,neon_hype,cold_freeze
- pose: stand_idle,talk_gesturing,point_up,arms_raised_celebrate,sit_desk_lean,sit_curb_sad,hands_on_head_panic,window_peek,pull_lever,hold_megaphone
- expr: neutral,smug,shocked,angry,happy,worried,deadpan,manic_grin,sad_curb,confused,intense,tired
- cast: hair(short_neat,spiky,side_part,curly_top,hooded_none,bald,bob) outfit(knit_sweater,hoodie,shirt_tie,hivis_vest,flannel,mystery_hood,tshirt) acc(headphones,hard_hat,beanie,glasses,megaphone,lanyard_badge,hood_shadow,smartphone)
- screen: status_alert,stock_crash_chart,phone_screen_ui,system_grid_offline,video_grid_vanish(theme,tiles[]),error_404_wall(badge_text,bar_label),counter_hero,progress_upgrade,task_manager,stadium_flipboard,live_feed_wall,price_sign,hang_tag,countdown_clock,desk_calendar,breaking_ticker,timeline_wipe
- prop/fx: object_pile,giant_padlock,quantum_chandelier,truck_stage,freeze_console,pallet_stacks | coin_river_rain,money_burn_down,electric_arcs,shockwave_ring,freeze_beam
