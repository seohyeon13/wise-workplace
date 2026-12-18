"""Drive a moving handler past the playable character with a real spring arm."""
from pathlib import Path
import json,math
import unreal as u

root=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir()))

def crossings(world,pawn,pc,cast,note):
    gs=u.GameplayStatics
    camera=gs.get_player_camera_manager(world,0)
    movement=pawn.character_movement
    movement.set_movement_mode(u.MovementMode.MOVE_WALKING)
    def cmd(s):u.SystemLibrary.execute_console_command(world,s,pc)
    def xy(p):return [round(p.x,3),round(p.y,3)]
    def xyz(p):return xy(p)+[round(p.z,3)]
    def check(name,role,at,where,fps,seconds,yaw=-90.,walk=False,reference=None):
        actor=cast[role]
        part=cast['Trace']
        cmd('t.OverrideFPS '+str(fps))
        movement.stop_movement_immediately()
        for m in cast.values():
            m.set_play_rate(0.)
            m.set_position(at,False)
        pc.set_control_rotation(u.Rotator(yaw=yaw,pitch=-10.))
        pawn.set_actor_location(u.Vector(*where,90.15),False,True)
        pawn.set_actor_rotation(u.Rotator(yaw=yaw),True)
        for _ in range(12):yield
        start=pawn.get_actor_location()
        post=actor.get_post_process_instance()
        linked=part.get_post_process_instance()
        assert post and linked,(role,post,linked)
        samples=[]
        actor.set_play_rate(1.)
        part.set_play_rate(1.)
        commands={round(fps*.54):('Input.+key D',),round(fps*1.5):('Input.-key D','Input.+key S'),
                  round(fps*2.36):('Input.-key S',)} if walk else {}
        for index in range(round(fps*seconds)):
            for key in commands.get(index,()):cmd(key)
            yield
            here=pawn.get_actor_location()
            eye=camera.get_camera_location()
            belt=actor.get_socket_location('belt')
            joints={k:xyz(actor.get_socket_location(k)) for k in ('bootL','bootR','gloveL','gloveR','vest','head')}
            samples.append(dict(i=index,t=round(actor.get_position(),6),p=xyz(here),eye=xyz(eye),worker=xyz(belt),
                                dt=round(part.get_position()-actor.get_position(),6),
                                aim=round(post.get_editor_property('FootHeadingL').yaw,3),joints=joints,
                                ankles=[xyz(post.get_editor_property('Sole'+k)) for k in 'LR'],
                                offset=xyz(post.get_editor_property('PassOffset')),carry=xyz(linked.get_editor_property('PassOffset')),
                                item=xyz(part.get_socket_location('formed')),
                                dz=round(here.z-start.z,4),d=round(math.dist(xy(here),xy(belt)),3),
                                distance=round((eye-here).length(),3),fall=movement.is_falling()))
        actor.set_play_rate(0.)
        part.set_play_rate(0.)
        if walk and not reference:return None,samples
        # Moving cases replay the same keys twice, first with handler collision
        # off for a baseline, then on. Only excess motion counts as pushing.
        def difference(i,key):
            target=reference[i][key] if reference else samples[i]['p']
            return [a-b for a,b in zip(samples[i][key],target)]
        def displacement(i):return difference(i,'p')[:2] if reference else samples[i]['p'][:2]
        step=lambda i:math.dist(displacement(i),displacement(i+1))
        offset=lambda i:difference(i,'eye')
        item=dict(route=name,role=role,rate=fps,walking=walk,start=xyz(start),initialTime=at,frames=len(samples),
                  minBeltGapCm=min(s['d'] for s in samples),maxLiftCm=max(abs(s['dz']) for s in samples),
                  maxYieldCm=round(max(math.hypot(*s['offset']) for s in samples),3),
                  airborneFrames=sum(s['fall'] for s in samples),
                  maxCameraStepCm=round(max(math.dist(offset(i),offset(i+1)) for i in range(len(samples)-1)),3),
                  closestCameraCm=min(s['distance'] for s in samples),
                  maxPushPerFrameCm=round(max(map(step,range(len(samples)-1))),3),
                  totalPushCm=round(math.dist(displacement(-1),[0.,0.] if walk else xy(start)),3))
        if walk:
            item['maxPathErrorCm']=round(max(math.hypot(*displacement(i)) for i in range(len(samples))),3)
            item['travelCm']=round(sum(math.dist(a['p'],b['p']) for a,b in zip(samples,samples[1:])),3)
        note(name,item)
        return item,samples
    scenarios=[
        ('corner','Runner',59.5,(-209.5,977.8),17,2.0),
        ('approach','Runner',59.5,(-240.,978.),14,2.15),
        ('dispatch','Dispatch',80.,(383.,91.),30,2.1),
        ('north','Runner',28.1,(-230.,478.),17,4.6),
        ('bridge','Runner',35.,(71.,1012.),24,4.7,180.),
        ('south','Dispatch',79.,(361.,64.),14,4.6),
        ('front','Runner',35.2,(71.,1000.),30,4.6),
        ('open','Runner',28.1,(-346.,478.),17,4.6)]
    output=[]
    trace={}
    for scene in scenarios:
        row,frames=yield from check(*scene)
        output.append(row)
        trace[row['route']]=frames
    cmd('Input.+key V')
    yield
    cmd('Input.-key V')
    yield
    assert pawn.get_editor_property('FirstPerson')
    # Change the time at which the two paths intersect. In the late
    # case the carrier is already turning as the player approaches.
    encounters=[('turn',32.9,fps) for fps in (30,17,14)]
    encounters.extend([('late',33.15,17),('late',33.16,30),('late',33.33,14),('last',33.55,30)])
    for key,at,fps in encounters:
        scene=(key+str(fps),'Runner',at,(-328.,998.),fps,3.45)
        cast['Runner'].set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        _,base=yield from check(*scene,walk=True)
        cast['Runner'].set_collision_enabled(u.CollisionEnabled.QUERY_ONLY)
        row,frames=yield from check(*scene,walk=True,reference=base)
        output.append(row)
        trace[row['route']]=frames
    cmd('t.OverrideFPS 0')
    (root/'Saved/FlowData/crossing.json').write_text(json.dumps(dict(results=output,frames=trace)),'utf8')
    return output

