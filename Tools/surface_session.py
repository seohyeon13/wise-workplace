from pathlib import Path
import unreal as u, traceback, time, runpy
base=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
flag=base/'Saved/surface.request'
log=base/'Saved/flow-session.log'
def note(line):
    with log.open('a', encoding='utf8') as f: f.write(line+'\n')
note('ready')
u.SystemLibrary.execute_console_command(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),'t.MaxFPS 16')
u.EditorPythonScripting.set_keep_python_script_alive(True)
start=time.monotonic()
def tick(dt):
    global start
    if not flag.is_file():
        if time.monotonic()-start<2700:return
        # A long capture still writes progress on machines where rendering
        # and saving screenshots are slower than the simulation clock.
        if u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world():
            for name in ('worker-reel.log','dock-reel.log','dock-play.log'):
                p=base/'Saved'/name
                if p.exists() and time.time()-p.stat().st_mtime<120.:return
    job=flag.read_text(encoding='utf8').strip() if flag.is_file() else 'done'
    if not job:return
    flag.unlink(missing_ok=True)
    if job=='done':
        u.unregister_slate_post_tick_callback(handle)
        u.EditorPythonScripting.set_keep_python_script_alive(False)
        note('closed')
        return
    if job not in ('check_press','photo_press','capture_press','test_press','inspect_photo','fit_press','patina_press','install_stores','install_flow','verify_flow_world','flow_play','flow_refine','flow_tune','lesson_capture','lesson_install','lesson_probe','training_press','stock_capture','stock_install','crew_probe','crew_install','crew_capture','drive_install','drive_probe','drive_audio','crew_reload',
                   'shift_profile','shift_lods','sound_probe','sound_install','drive_controls','test_controls','shift_contacts','shift_scene','shift_live','shot_shift',
                   'test_passage','read_surface','lighting_pass','workbench_live','workday_install','workday_probe','workday_capture','workday_detail','control_images',
                   'sample_inputs','demo_line','verify_signals','crew_focus','sync_tools','material_probe','texture_study','station_gallery',
                   'shift_install','shift_review','workcell_review','worker_reel','worker_probe','workcell_stage','cast_test','player_install','player_test','player_shots','player_reel','player_clarity','motion_series',
                   'dock_install','dock_view','dock_pass','dock_test','dock_reel','dock_detail','dock_sound','dock_probe','dock_play','dock_control','dock_validate',
                   'campus_install','campus_view','campus_detail','campus_walk','campus_flight','campus_control','campus_live',
                   'campus_validate','campus_pass','campus_probe','campus_reel','campus_hud','campus_inspect','campus_material_pass','campus_preview',
                   'campus_access','campus_input','campus_open','campus_close','campus_noise','campus_fix','campus_study','campus_staff','campus_performance',
                   'campus_radar','campus_map','campus_dial','campus_hud_probe','campus_preview_map','campus_plan'): return
    note('start '+job)
    try:
        runpy.run_path(str(base/'Tools'/(job+'.py')))
        note('OK '+job)
    except Exception: note(traceback.format_exc())
    start=time.monotonic()
handle=u.register_slate_post_tick_callback(tick)
