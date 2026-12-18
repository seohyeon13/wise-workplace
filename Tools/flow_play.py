"""Play-in-editor controller test. Normal Input.+key events drive the unassisted traverse."""
import math,json,unreal as u
class Walker:
    def __init__(self,root,pawn,pc,hud,run,spec):
        self.root=root;self.pawn=pawn;self.pc=pc;self.hud=hud;self.run=run;self.spec=spec
        self.move=pawn.get_editor_property('character_movement')
        self.status=root/'Saved/walk-test.txt'
        self.status.write_text('Start input test\n','utf8')
        self.steps=0;self.mode='setup';self.start=0
        self.evidence=[];self.poses=[];self.keys=set()
        self.warn=False
    def status_line(self,line):
        with self.status.open('a',encoding='utf8') as f:f.write(str(line)+'\n')
    def press(self,key):
        self.keys.add(key); self.run('Input.+key '+key)
    def release(self,key):
        self.keys.discard(key);self.run('Input.-key '+key)
    def switch(self,mode):
        self.status_line((self.steps,self.mode,'to',mode,self.poses[-1]))
        self.start=self.steps
        self.mode=mode
    def step(self):
        self.steps+=1; elapsed=self.steps-self.start
        loc=self.pawn.get_actor_location();vel=self.pawn.get_velocity()
        self.poses.append([self.steps,self.mode,round(loc.x,3),round(loc.y,3),round(loc.z,3),round(math.hypot(vel.x,vel.y),3)])
        assert self.steps<592,('timeout',self.mode,self.poses[-1])
        if self.mode=='setup':
            self.pawn.set_actor_location(u.Vector(*self.spec['spawn']),False,True)
            self.pc.set_control_rotation(u.Rotator(pitch=21.,yaw=-90.756,roll=0.))
            self.move.set_movement_mode(u.MovementMode.MOVE_WALKING)
            self.switch('settle')
        elif self.mode=='settle' and elapsed>=10:
            self.press('W');self.switch('normal')
        elif self.mode=='normal':
            if loc.y<743:
                self.press('LeftShift');self.switch('faster')
            else:assert elapsed<115,('did not walk',self.poses[-1])
        elif self.mode=='faster':
            if loc.y<253:
                self.release('LeftShift');self.switch('decelerate')
            else:assert elapsed<148,('shift',self.poses[-1])
        elif self.mode=='decelerate':
            if loc.y<100:
                self.press('Up');self.release('W')
                self.pc.set_control_rotation(u.Rotator(pitch=-19.,yaw=-90.756,roll=0.))
                self.switch('arrow')
        elif self.mode=='arrow':
            if loc.y<-270:
                self.release('Up');self.switch('stop')
            else:assert elapsed<162,('arrow',self.poses[-1])
        elif self.mode=='stop' and elapsed>=10:
            self.release('LeftShift') if 'LeftShift' in self.keys else None
            self.pc.set_control_rotation(u.MathLibrary.find_look_at_rotation(loc,u.Vector(-635,-400,95)))
            self.press('One');self.switch('lesson')
        elif self.mode=='lesson':
            if elapsed==1:self.release('One')
            if elapsed>=7:
                step=self.hud.get_editor_property('Progress')
                assert step==1,('near lesson',step,loc)
                self.press('R');self.switch('reset')
        elif self.mode=='reset':
            if elapsed==1:self.release('R')
            if elapsed>=9:
                samples=[p for p in self.poses if p[1] in ('normal','faster','decelerate','arrow','stop')]
                z=[s[4] for s in samples]
                speeds={k:max(p[-1] for p in samples if p[1]==k) for k in ('normal','faster','arrow')}
                length=math.hypot(samples[-1][2]-samples[0][2],samples[-1][3]-samples[0][3])
                test={'controller':self.pawn.get_class().get_name(),'length_m':round(length/100,2),
                      'start_cm':samples[0][2:5],'stop_cm':samples[-1][2:5],
                      'height_range_cm':[min(z),max(z)],'max_speed_cm_s':speeds,'keys':['W','LeftShift','Up','One','R'],
                      'after_reset':self.hud.get_editor_property('Progress'),'pitch_deg':[21,-19]}
                self.status_line(test)
                assert 1200<length<1420 and max(z)-min(z)<3.5
                assert abs(speeds['normal']-self.spec['walk'])<5 and abs(speeds['faster']-self.spec['fast'])<5
                assert speeds['arrow']>100 and test['after_reset']==0
                assert not self.keys,self.keys
                (self.root/'Review/walk-test.json').write_text(json.dumps(test,indent=1),'utf8')
                (self.root/'Saved/walk-path.json').write_text(json.dumps(self.poses),'utf8')
                self.status_line('PASSED')
                return True
        return False
