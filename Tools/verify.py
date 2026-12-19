"""Automated project audit for VR_Showcase (UE 5.8):
- Verifies zero missing /Game dependencies and zero leftover ObjectRedirectors across all assets
- Compiles all Blueprints and checks zero on-screen debug PrintString/PrintText nodes
- Audits VIVE Cosmos / OpenXR input bindings across IMC_Gaze, IMC_Runes, IMC_Weapon_Right
- Step 6.8: Level 4 shoot + arrow switch (left trigger) bound on every OpenXR profile SteamVR uses for VIVE Cosmos
- Verifies all 5 playable maps (/Game/Maps/L_Hub, L_Range, L_Runes, L_Cliff, L_Hunt) + replaceable art sublevels (L_Hub_Art, L_Range_Art)
- L_Hunt is only loaded while it has no L_Hunt_Art sublevel (Fab art); after that its assets are checked without loading it
- Runs 8-case unit verification on Cliff vanishing-platform safe respawn logic
"""
from pathlib import Path
import math
import unreal as u

root = Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))
out = (root / 'Saved/verify.txt').open('w', encoding='utf8')
def log(*args): print(*args, file=out, flush=True)

B = u.BlueprintEditorLibrary
S = u.get_editor_subsystem(u.EditorActorSubsystem)
E = u.EditorLoadingAndSavingUtils
ar = u.AssetRegistryHelpers.get_asset_registry()
ar.search_all_assets(True)

# Fab content that the AI must never load or read (see CLAUDE.md), plus the level-4 art
# sublevel built from it. These packages are skipped entirely, and references into them
# are not reported as missing (other clones do not have the Fab folder).
EXCLUDED = ('/Game/Inferno_World_Free', '/Game/Maps/L_Hunt_Art')
def excluded(p): return any(p == e or p.startswith(e + '/') for e in EXCLUDED)

def check():
    all_assets = ar.get_assets_by_path('/Game', recursive=True)
    redirectors = [str(a.package_name) for a in all_assets if str(a.asset_class_path.asset_name) == 'ObjectRedirector']
    assert not redirectors, f'Leftover redirectors: {redirectors}'

    paths = sorted({str(a.package_name) for a in all_assets if not excluded(str(a.package_name))})
    deps_opt = u.AssetRegistryDependencyOptions(True, True, False, False, False)
    bp_count = 0
    missing = []
    screen_debug = []

    for p in paths:
        for d in ar.get_dependencies(p, deps_opt) or []:
            ds = str(d)
            if ds.startswith('/Game/') and ds not in paths and not excluded(ds):
                missing.append((p, ds))
                log('MISSING', p, ds)
        leaf = p.split('/')[-1]
        if leaf.startswith(('BP_', 'AC_', 'WBP_')):
            bp = u.load_asset(p)
            if isinstance(bp, u.Blueprint):
                B.compile_blueprint(bp)
                bp_count += 1
                for gg in B.list_graphs(bp):
                    g = u.BlueprintGraphEditor.get_graph_editor(gg)
                    if not g: continue
                    for node in g.list_all_nodes():
                        if 'Print' not in str(node.get_node_title()):
                            continue
                        pin = node.find_input_pin('bPrintToScreen')
                        if pin and pin.get_pin_value() == 'true':
                            screen_debug.append((p, gg.get_name(), str(node.get_node_title())))
        if '/IMC_' in p:
            for m in u.load_asset(p).default_key_mappings.mappings:
                act = m.action.get_name() if m.action else ''
                if act in ('IA_Draw', 'IA_RuneDraw', 'IA_RuneMove', 'IA_Shoot_Right'):
                    log('INPUT', p, act, m.key.export_text())

    log('debug_on_screen', screen_debug)
    assert not missing, f'Missing dependencies: {missing}'
    assert not screen_debug, f'On-screen debug nodes still active: {screen_debug}'
    log('compiled_blueprints', bp_count, 'total_packages', len(paths))

    # Verify all 5 playable maps
    expected_maps = ['/Game/Maps/L_Hub', '/Game/Maps/L_Range', '/Game/Maps/L_Runes', '/Game/Maps/L_Cliff', '/Game/Maps/L_Hunt']
    for mp in expected_maps:
        assert mp in paths, f'Missing map {mp}'
        if mp == '/Game/Maps/L_Hunt':
            check_hunt_assets()
            hunt_deps = [str(d) for d in ar.get_dependencies(mp, deps_opt) or []]
            if any(excluded(d) for d in hunt_deps):
                log('WORLD', mp, 'not loaded (uses L_Hunt_Art / Fab art): asset checks only')
                continue
        E.load_map(mp)
        actors = S.get_all_level_actors()
        log('WORLD', mp, 'actors', len(actors))

        if mp == '/Game/Maps/L_Hub':
            art = [a for a in actors if a.get_actor_label().startswith('HubArt_')]
            assert len(art) == 12, f'Expected 12 HubArt actors, got {len(art)}'
            for a in art:
                c = a.static_mesh_component
                assert c.static_mesh and c.get_material(0) and str(c.get_collision_profile_name()) == 'NoCollision'
                assert '/Game/Maps/L_Hub_Art' in a.get_path_name()
            gates = {str(a.get_editor_property('Destination')) for a in actors if a.get_class().get_name() == 'BP_TravelGate_C'}
            assert gates == {'/Game/Maps/L_Range', '/Game/Maps/L_Runes', '/Game/Maps/L_Cliff', '/Game/Maps/L_Hunt'}, f'Bad hub gates: {gates}'
            log('  hub_gates', sorted(gates))
            # Step 6.9: village elder near the spawn, one clear mark per gate, tagged lanterns
            start = next(a for a in actors if a.get_actor_label() == 'Start_Hub')
            elders = [a for a in actors if a.get_class().get_name() == 'BP_VillageElder_C']
            assert len(elders) == 1, f'Expected 1 village elder, got {len(elders)}'
            assert str(elders[0].get_editor_property('DebugDriverPath')) == '', 'Elder debug driver hook must be empty'
            off = elders[0].get_actor_location() - start.get_actor_location()
            dist = (off.x ** 2 + off.y ** 2) ** 0.5
            ang = abs(math.degrees(math.atan2(off.y, off.x)) - start.get_actor_rotation().yaw)
            assert 200 <= dist <= 300 and ang <= 40, f'Elder must be 2-3 m from spawn within 40 deg: {dist:.0f} cm {ang:.1f} deg'
            marks = sorted(a.get_editor_property('TrialIndex') for a in actors if a.get_class().get_name() == 'BP_GateClearMark_C')
            assert marks == [1, 2, 3, 4], f'Bad gate clear marks: {marks}'
            lanterns = [a for a in actors if 'HubLantern' in [str(t) for t in a.get_editor_property('tags')]]
            assert len(lanterns) == 1 and lanterns[0].get_actor_label() == 'HubArt_Lantern', 'HubArt_Lantern needs tag HubLantern'
            log('  hub_elder', round(dist), 'cm', round(ang, 1), 'deg  marks', marks)

        elif mp == '/Game/Maps/L_Range':
            art = [a for a in actors if a.get_actor_label().startswith('RangeArt_')]
            assert len(art) == 10, f'Expected 10 RangeArt actors, got {len(art)}'
            for a in art:
                c = a.static_mesh_component
                assert c.static_mesh and c.get_material(0) and str(c.get_collision_profile_name()) == 'NoCollision'
                assert '/Game/Maps/L_Range_Art' in a.get_path_name()
            formations = [a for a in actors if a.get_class().get_name() == 'BP_Formation_C']
            assert len(formations) == 4, f'Expected 4 formations, got {len(formations)}'
            gates = [str(a.get_editor_property('Destination')) for a in actors if a.get_class().get_name() == 'BP_TravelGate_C']
            assert gates == ['/Game/Maps/L_Hub'], f'Bad range return gate: {gates}'
            gm = u.load_asset('/Game/Range/Blueprints/BP_RangeGameMode')
            hub_lvl = str(u.get_default_object(gm.generated_class()).get_editor_property('HubLevelName'))
            assert hub_lvl == '/Game/Maps/L_Hub', f'Bad BP_RangeGameMode HubLevelName: {hub_lvl}'
            log('  range_formations', len(formations), 'return_gate', gates[0], 'gm_hub', hub_lvl)

        elif mp == '/Game/Maps/L_Runes':
            pads = [a for a in actors if a.get_class().get_name() == 'BP_RuneExitPad_C']
            assert len(pads) == 1
            dest = str(pads[0].get_editor_property('DestinationLevel'))
            assert dest == '/Game/Maps/L_Hub', f'Bad rune pad dest: {dest}'
            assert pads[0].get_component_by_class(u.BoxComponent) is None, 'Rune exit pad must be gaze-only (no trigger box)'
            secs = pads[0].get_editor_property('GazeSeconds')
            rng = pads[0].get_editor_property('GazeRange')
            assert abs(secs - 2.0) < 0.01 and rng >= 1000, f'Bad rune pad gaze settings: {secs} s, {rng} cm'
            bar = [c for c in pads[0].get_components_by_class(u.WidgetComponent) if c.get_name() == 'GazeBarUI']
            assert bar and bar[0].get_editor_property('space') == u.WidgetSpace.WORLD, 'Rune exit pad needs a World Space gaze bar (VR)'
            log('  runes_exit_pad', dest, 'gaze', secs, 's range', rng, 'world_gaze_bar', True)

        elif mp == '/Game/Maps/L_Cliff':
            mgr = next(a for a in actors if a.get_class().get_name() == 'BP_CliffManager_C')
            hub_name = str(mgr.get_editor_property('HubMapName'))
            assert hub_name == '/Game/Maps/L_Hub', f'Bad cliff HubMapName: {hub_name}'
            # 8-case vanishing platform safe respawn unit check
            route = list(mgr.get_editor_property('RoutePlatforms'))
            pawn = S.spawn_actor_from_class(u.StaticMeshActor, u.Vector(0, 0, 0))
            pawn.static_mesh_component.set_mobility(u.ComponentMobility.MOVABLE)
            for idx, hidden, expect in [(1,[],1),(2,[],2),(3,[],3),(4,[3],3),(5,[4],4),(5,[4,3],3),(5,[3],5),(4,[],4)]:
                mgr.set_editor_property('NextRouteIndex', idx)
                mgr.set_editor_property('LastSafePlatform', route[idx - 1])
                for j in (3, 4):
                    route[j].set_editor_property('bAvailable', j not in hidden)
                mgr.call_method('RespawnPlayer', args=(pawn,))
                last = mgr.get_editor_property('LastSafePlatform')
                got = mgr.get_editor_property('NextRouteIndex')
                v = pawn.get_actor_location() - last.get_actor_location()
                assert got == expect and last == route[expect - 1] and abs(v.x) + abs(v.y) < 1 and last.get_editor_property('bAvailable')
            S.destroy_actor(pawn)
            log('  cliff_hub', hub_name, 'respawn_8_cases PASS')

        elif mp == '/Game/Maps/L_Hunt':
            def of(cls): return [a for a in actors if a.get_class().get_name() == cls]
            gm = u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world().get_world_settings().get_editor_property('default_game_mode')
            assert gm and gm.get_name() == 'BP_HuntGameMode_C', f'Bad L_Hunt game mode: {gm}'
            assert len(of('BP_HuntGuardian_C')) == 1 and len(of('BP_HuntBanner_C')) == 1 and len(of('PlayerStart')) == 1
            roles = len(of('BP_HuntExit_C'))
            assert roles == 1, f'L_Hunt needs exactly one BP_HuntExit: {roles}'
            assert 'HuntStart' in [str(t) for t in of('PlayerStart')[0].get_editor_property('tags')]
            assert len(of('BP_RangeHUD_C')) == 0, 'L_Hunt must not keep the Level-1 scoreboard'
            own = [a for a in actors if '/Game/Maps/L_Hunt.' in a.get_path_name()]
            assert not [a for a in own if a.get_class().get_name() == 'DirectionalLight'], 'L_Hunt must not add a DirectionalLight'
            assert len([a for a in own if a.get_class().get_name() == 'ExponentialHeightFog']) == 1
            ppv = [a for a in own if a.get_class().get_name() == 'PostProcessVolume']
            assert len(ppv) == 1 and ppv[0].get_editor_property('unbound')
            fx = [str(a.get_component_by_class(u.NiagaraComponent).get_asset().get_path_name()) for a in own if a.get_class().get_name() == 'NiagaraActor']
            assert fx == ['/Game/Hunt/FX/NS_HuntEmbers.NS_HuntEmbers'], f'Bad hunt FX: {fx}'
            log('  hunt_gm', gm.get_name(), 'exits', roles, 'fx', len(fx))

def check_hunt_assets():
    def bp(name): return u.load_asset('/Game/Hunt/Blueprints/' + name)
    def range_cls(name): return u.load_asset('/Game/Range/Blueprints/' + name).generated_class()
    # Level 4 reuses Level 1: the weak point is a BP_Target, the game mode a BP_RangeGameMode
    assert u.MathLibrary.class_is_child_of(bp('BP_HuntWeakPoint').generated_class(), range_cls('BP_Target'))
    gmbp = bp('BP_HuntGameMode')
    assert u.MathLibrary.class_is_child_of(gmbp.generated_class(), range_cls('BP_RangeGameMode'))
    cdo = u.get_default_object(gmbp.generated_class())
    hub, retry = str(cdo.get_editor_property('HubLevelName')), str(cdo.get_editor_property('RetryLevelName'))
    assert hub == '/Game/Maps/L_Hub' and retry == '/Game/Maps/L_Hunt', f'Bad hunt levels: {hub} {retry}'
    assert cdo.get_editor_property('TimeLimit') == 120, 'Hunt total time must be 120 s'
    assert str(cdo.get_editor_property('DebugDriverPath')) == '', 'Hunt debug driver hook must be empty'
    # Step 6.6: proposal gameplay assets (director + HUD spawned at runtime, exit gate); old spots removed
    assert not u.EditorAssetLibrary.does_asset_exist('/Game/Hunt/Blueprints/BP_HuntSpot'), 'BP_HuntSpot should be gone'
    for name in ('BP_HuntDirector', 'BP_HuntExit'):
        assert bp(name), f'Missing {name}'
    assert u.load_asset('/Game/Hunt/UI/WBP_HuntHUD'), 'Missing WBP_HuntHUD'
    d = u.get_default_object(bp('BP_HuntDirector').generated_class())
    assert abs(d.get_editor_property('GazeAngle') - 25) < 0.01 and abs(d.get_editor_property('GazeDrainTime') - 6) < 0.01
    x = u.get_default_object(bp('BP_HuntExit').generated_class())
    assert abs(x.get_editor_property('GazeSeconds') - 2) < 0.01
    g = u.get_default_object(bp('BP_HuntGuardian').generated_class())
    assert g.get_editor_property('Speed') > 0 and g.get_editor_property('StunTime') == 3 and g.get_editor_property('CatchRadius') > 0
    assert g.get_editor_property('StartDelay') == 4, 'Guardian sleeps 4 s'
    for fx in ('NS_HuntEmbers', 'NS_HuntWeakPointBurst', 'NS_HuntExitMotes'):
        assert u.load_asset('/Game/Hunt/FX/' + fx), f'Missing {fx}'
    # Step 6.7: visible exit (cyan widget label + gaze bar, fog-free beam, HUD exit pointer)
    for w in ('WBP_HuntExitLabel', 'WBP_HuntExitPointer'):
        assert u.load_asset('/Game/Hunt/UI/' + w), f'Missing {w}'
    for m in ('M_HuntExitFrame', 'M_HuntExitGlow', 'M_HuntExitPortal'):
        assert u.load_asset('/Game/Hunt/Materials/' + m), f'Missing {m}'
    beam = u.load_asset('/Game/Hunt/Materials/M_HuntExitBeam')
    assert beam and beam.get_editor_property('shading_model') == u.MaterialShadingModel.MSM_UNLIT, 'Exit beam must be unlit'
    assert not beam.get_editor_property('use_translucency_vertex_fog'), 'Exit beam must not apply fogging'
    # Step 6.13: unstuck / clear end state / arrow mode clarity
    dpath = '/Game/Hunt/Blueprints/BP_HuntDirector'
    for fn in ('FindSpot', 'FitsAt', 'StuckTick', 'Rescue', 'PlaceEndPortal', 'InGuardian', 'CheckArrowHits', 'Flash'):
        assert u.find_object(None, f'{dpath}.BP_HuntDirector:{fn}'), f'BP_HuntDirector missing {fn}'
    assert u.load_asset('/Game/Hunt/UI/WBP_HuntFlash'), 'Missing WBP_HuntFlash'
    for w in ('ResultText', 'ResultFail', 'ArrowText', 'ArrowTextTP'):
        assert u.find_object(None, f'/Game/Hunt/UI/WBP_HuntHUD.WBP_HuntHUD:WidgetTree.{w}'), f'WBP_HuntHUD missing {w}'
    log('  hunt_assets PASS hub', hub, 'retry', retry)

def check_progress_assets():
    # Step 6.9: trial progress in BP_EndfieldGameInstance (memory only), elder NPC assets
    gi_path = '/Game/Shared/Progress/BP_EndfieldGameInstance.BP_EndfieldGameInstance_C'
    gi_cls = str(u.get_default_object(u.GameMapsSettings).get_editor_property('game_instance_class').export_text())
    assert gi_path in gi_cls, f'GameInstanceClass must be BP_EndfieldGameInstance: {gi_cls}'
    for p in ('/Game/Shared/Progress/BP_EndfieldGameInstance', '/Game/Shared/Progress/BP_GateClearMark',
              '/Game/Shared/Progress/WBP_VillageTitle', '/Game/Shared/Progress/M_ClearMark',
              '/Game/Shared/NPC/BP_VillageElder', '/Game/Shared/NPC/WBP_ElderDialog', '/Game/Shared/NPC/WBP_ElderGaze',
              '/Game/Shared/NPC/M_WarmLanternGlow', '/Game/Shared/NPC/NS_ElderCelebrate'):
        assert u.load_asset(p), f'Missing {p}'
    elder = u.get_default_object(u.load_asset('/Game/Shared/NPC/BP_VillageElder').generated_class())
    assert abs(elder.get_editor_property('GazeSeconds') - 1.5) < 0.01, 'Elder gaze must be 1.5 s'
    assert str(elder.get_editor_property('DebugDriverPath')) == '', 'Elder debug driver hook must be empty'
    # each level records its clear through one function; the call site is the moment of clearing
    for bp_path, fn in (('/Game/Range/Blueprints/BP_RangeGameMode', 'RecordTrialClear'),
                        ('/Game/Runes/Blueprints/BP_RuneExitPad', 'RecordTrialClear'),
                        ('/Game/Cliff/Blueprints/BP_CliffManager', 'RecordTrialClear'),
                        ('/Game/Hunt/Blueprints/BP_HuntGameMode', 'RecordHuntClear')):
        u.load_asset(bp_path)
        name = bp_path.split('/')[-1]
        assert u.find_object(None, f'{bp_path}.{name}:{fn}'), f'{name} missing {fn}'
    log('  progress_assets PASS', gi_cls)

def check_vr_input_and_ui():
    # Step 6.8: UE 5.8 OpenXR has no dedicated Vive Cosmos profile; SteamVR hands the Cosmos
    # controllers to the game through one of these profiles, so every one of them must carry
    # Level 4's shoot (IA_Draw, right trigger) and arrow switch (left trigger) bindings.
    # OpenXR only injects Input Actions (it never sends key events), so the arrow switch must be
    # bound through IA_HuntKeys, and the analog trigger threshold must live in the action itself.
    profiles = ('Vive', 'OculusTouch', 'ValveIndex', 'MixedReality', 'PICO')
    imcs = {n: [(m.action.get_name(), m.key.export_text()) for m in u.load_asset(p + n).default_key_mappings.mappings if m.action]
            for p, n in (('/Game/Shared/Player/', 'IMC_Gaze'), ('/Game/Runes/Input/', 'IMC_Runes'),
                         ('/Game/XRFramework/Input/', 'IMC_Default'), ('/Game/XRFramework/Input/', 'IMC_Hands'),
                         ('/Game/XRFramework/Input/', 'IMC_Menu'), ('/Game/XRFramework/Input/', 'IMC_Weapon_Left'),
                         ('/Game/XRFramework/Input/', 'IMC_Weapon_Right'))}
    def keys(imc, act): return [k for a, k in imcs[imc] if a == act]
    touch = [(n, a, k) for n, ms in imcs.items() for a, k in ms if 'Trigger_Touch' in k]
    assert not touch, f'Trigger Touch must not be bound: {touch}'
    shoot, switch = keys('IMC_Gaze', 'IA_Draw'), keys('IMC_Gaze', 'IA_HuntKeys')
    for pf in profiles:
        for imc, act in (('IMC_Gaze', 'IA_Draw'), ('IMC_Runes', 'IA_RuneDraw'), ('IMC_Weapon_Right', 'IA_Shoot_Right')):
            assert any(pf + '_Right_Trigger' in k for k in keys(imc, act)), f'{act} not bound for {pf}: {keys(imc, act)}'
        assert any(pf + '_Left_Trigger' in k for k in switch), f'Arrow switch (left trigger) not bound for {pf}: {switch}'
    for k in ('Vive_Right_Trackpad_Click', 'OculusTouch_Right_A_Click'):
        assert any(k in s for s in switch), f'Arrow switch lost key {k}: {switch}'
    move = keys('IMC_Runes', 'IA_RuneMove')
    for k in ('Vive_Left_Trackpad_2D', 'OculusTouch_Left_Thumbstick_2D'):
        assert any(k in s for s in move), f'Rune move lost {k}: {move}'
    turn = keys('IMC_Default', 'IA_Turn')
    for k in ('Vive_Left_Trackpad_X', 'OculusTouch_Left_Thumbstick_X'):
        assert any(k in s for s in turn), f'Turn lost {k}: {turn}'
    # Hold-to-lock: an InputTriggerDown keeps the action alive while held (Pressed would release after one frame)
    for path, trig in (('/Game/Shared/Player/IA_Draw', 'InputTriggerDown'), ('/Game/Runes/Input/IA_RuneDraw', 'InputTriggerDown'),
                       ('/Game/XRFramework/Input/Actions/IA_Shoot_Right', 'InputTriggerDown'),
                       ('/Game/Shared/Player/IA_HuntKeys', 'InputTriggerPressed')):
        act = u.load_asset(path)
        ts = list(act.get_editor_property('triggers'))
        assert act.get_editor_property('value_type') == u.InputActionValueType.AXIS1D, f'{path} must be Axis1D'
        assert len(ts) == 1 and ts[0].get_class().get_name() == trig and abs(ts[0].get_editor_property('actuation_threshold') - 0.5) < 0.01, f'Bad triggers on {path}: {ts}'
    switch_keys = set()
    director = u.load_asset('/Game/Hunt/Blueprints/BP_HuntDirector')
    for gg in B.list_graphs(director):
        if gg.get_name() != 'CheckSwitchInput':
            continue
        for node in u.BlueprintGraphEditor.get_graph_editor(gg).list_all_nodes():
            pin = next((p for p in node.list_input_pins() if str(p.get_pin_name()) == 'Key'), None)
            if pin:
                switch_keys.add(str(pin.get_pin_value()))
    for k in ('Q', 'RightMouseButton'):
        assert any(k in s for s in switch_keys), f'Arrow switch lost desktop key {k}: {sorted(switch_keys)}'
    assert u.load_asset('/Game/Shared/Player/BP_InputDebug') and u.load_asset('/Game/Shared/Player/WBP_InputDebug'), 'Missing VR input debug panel'
    # Step 6.12: Level 4 HUD is a World Space widget the director keeps in front of the camera
    hud = u.load_asset('/Game/Hunt/Blueprints/BP_HuntDirector').generated_class()
    d = u.get_default_object(hud)
    assert 150 <= d.get_editor_property('HUDDistance') <= 200 and d.get_editor_property('HUDDown') > 0, 'Hunt HUD must sit 1.5-2 m ahead, below centre'
    log('  vr_input_ui PASS shoot', len(shoot), 'switch', len(switch))

check_progress_assets()
check_vr_input_and_ui()
check()
log('VERIFY_ALL_PASS')
