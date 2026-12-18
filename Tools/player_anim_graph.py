"""Shared forward, airborne and gesture graph for the field operator."""


def graph(clip, tracks, sprint=None):
    nodes=[]
    def emit(key,expr):
        nodes.append(f'(bind {key} {expr})')
    def take(node,time,asset=clip):
        emit(node,f'(`SequenceEvaluator` :`Sequence` "{asset.get_path_name()}" :`ExplicitTime` {time} :`bShouldLoop` false :`bTeleportToExplicitTime` true)')
    def sequence(key,timer):
        take(key,f'(+ {tracks[key][0]:.7f} (`self.{timer}`))')
    def blend(key,a,b,weight):
        emit(key,f'(`TwoWayBlend` :`A` {a} :`B` {b} :`Alpha` (`self.{weight}Alpha`))')
    def save(key,source):
        emit('Save'+key,f'(`SaveCachedPose` :`Pose` {source} :`CacheName` "{key}")')
    def use(key,source):
        emit(key,f'(`UseCachedPose` :`Cache` "{source}")')
    for key in ('Idle','LowIdle'):sequence(key,'BreathTime')
    for key in ('Air','AirRun','AirRunRight'):sequence(key,'AirPhase')
    blend('Leap','AirRun','AirRunRight','LeadRight')
    blend('Flight','Air','Leap','JumpDrive')
    sequence('Land','LandPhase')
    take('Settle','%.7f'%(tracks['Land'][0]+.202))
    for key in ('TurnLeft','TurnRight'):sequence(key,'TurnPhase')
    for forward,prefix in [('Walk',''),('Run','Fast'),('LowWalk','Low')]:
        sequence(forward,'StepPhase')
        longitudinal=forward
        if forward=='Run' and sprint is not None:
            take('Sprint','(`self.StepPhase`)',sprint)
            blend('ForwardRun','Run','Sprint','Sprint')
            longitudinal='ForwardRun'
        for aim in ('Back','Left','Right'):sequence(prefix+aim,'StepPhase')
        blend(forward+'Y',prefix+'Left',prefix+'Right','Right')
        blend(forward+'X',longitudinal,prefix+'Back','Back')
        blend(forward+'Travel',forward+'X',forward+'Y','Side')
    blend('Pivot','TurnLeft','TurnRight','TurnRight')
    blend('Still','Idle','Pivot','Turn')
    blend('TravelSpeed','WalkTravel','RunTravel','Run')
    blend('Upright','Still','TravelSpeed','Move')
    blend('Duck','LowIdle','LowWalkTravel','Move')
    blend('Locomotion','Upright','Duck','Low')
    blend('Arrive','Locomotion','Land','Land')
    blend('Ground','Arrive','Settle','Gather')
    save('Travel','Ground')
    # Keep each action paired with its low stance. A new command starts from
    # the outgoing pose, even when the previous gesture has not finished yet.
    offset=tracks['LowWave'][0]-tracks['Wave'][0]
    for key in ('Previous','Action'):
        take(key,f'(`self.{key}Time`)')
        take(key+'Low',f'(+ {offset:.7f} (`self.{key}Time`))')
        blend(key+'Pose',key,key+'Low','Low')
    blend('Crossfade','ActionPose','PreviousPose','Previous')
    save('Gesture','Crossfade')
    for branch in ('Body','Arm'):
        use(branch+'Travel','Travel')
        use(branch+'Pose','Gesture')
        blend(branch+'Mix',branch+'Travel',branch+'Pose','Action' if branch=='Arm' else 'Body')
    use('Feet','Travel')
    # The unoccupied arm keeps swinging. The vest and gaze can respond to a
    # gesture without suppressing the pelvis or replacing the support step.
    branches='(struct :`BoneName` "vest") (struct :`BoneName` "armL" :`BlendDepth` -1) (struct :`BoneName` "armR" :`BlendDepth` -1)'
    emit('Upper',f'(`LayeredBoneBlend` :`BasePose` Feet :`BlendPoses_0` BodyMix :`LayerSetup` [(struct :`BranchFilters` [{branches}])] :`BlendWeights` [1.0] :`bMeshSpaceRotationBlend` true)')
    emit('GestureLayer','(`LayeredBoneBlend` :`BasePose` Upper :`BlendPoses_0` ArmMix :`LayerSetup` [(struct :`BranchFilters` [(struct :`BoneName` "armR")])] :`BlendWeights` [1.0] :`bMeshSpaceRotationBlend` true)')
    blend('All','GestureLayer','Flight','Air')
    emit('Component','(`LocalToComponentSpace` :`LocalPose` All)')
    def bone(name):return '(struct :`bUseSocket` false :`BoneReference` (struct :`BoneName` "'+name+'"))'
    emit('Landing','(`ModifyBone` :`ComponentPose` Component :`BoneToModify` (struct :`BoneName` "root") :`TranslationMode` BMM_Additive :`TranslationSpace` BCS_ComponentSpace :`Translation` (`self.LandingOffset`))')
    emit('Support','(`ModifyBone` :`ComponentPose` Landing :`BoneToModify` (struct :`BoneName` "belt") :`TranslationMode` BMM_Additive :`TranslationSpace` BCS_ComponentSpace :`Translation` (`self.HipShift`))')
    previous='Support'
    for side in ('L','R'):
        guide='TurnFoot'+side
        emit(guide,f'(`ModifyBone` :`ComponentPose` {previous} :`BoneToModify` (struct :`BoneName` "footGoal{side}") '
             f':`TranslationMode` BMM_Additive :`TranslationSpace` BCS_ComponentSpace :`Translation` (`self.StepShift{side}`))')
        target='Place'+side
        emit(target,f'(`TwoBoneIK` :`ComponentPose` {guide} :`IKBone` (struct :`BoneName` "boot{side}") '
             f':`EffectorLocationSpace` BCS_BoneSpace :`EffectorTarget` {bone("footGoal"+side)} :`EffectorLocation` (0.0 0.0 0.0) '
             f':`JointTargetLocationSpace` BCS_BoneSpace :`JointTarget` {bone("kneeGuide"+side)} :`JointTargetLocation` (0.0 0.0 0.0) '
             ':`bAllowStretching` false :`bTakeRotationFromEffectorSpace` true :`bMaintainEffectorRelRot` false)')
        previous=target
    emit('Balance','(`ModifyBone` :`ComponentPose` PlaceR :`BoneToModify` (struct :`BoneName` "vest") :`RotationMode` BMM_Additive :`RotationSpace` BCS_ComponentSpace :`Rotation` (`self.BodyLean`))')
    emit('Look','(`ModifyBone` :`ComponentPose` Balance :`BoneToModify` (struct :`BoneName` "head") :`RotationMode` BMM_Additive :`RotationSpace` BCS_ComponentSpace :`Rotation` (`self.LookBias`))')
    emit('Aim','(`ModifyBone` :`ComponentPose` Look :`BoneToModify` (struct :`BoneName` "armR") :`RotationMode` BMM_Additive :`RotationSpace` BCS_ComponentSpace :`Rotation` (`self.PointAim`) :`Alpha` (`self.AimAlpha`))')
    emit('Touch','(`TwoBoneIK` :`ComponentPose` Aim :`IKBone` (struct :`BoneName` "gloveR") :`EffectorLocationSpace` BCS_WorldSpace :`EffectorLocation` (`self.WristTarget`) :`JointTargetLocationSpace` BCS_ComponentSpace :`JointTargetLocation` (18.0 47.0 93.0) :`bAllowStretching` false :`Alpha` (`self.ReachAlpha`))')
    emit('Local','(`ComponentToLocalSpace` :`ComponentPose` Touch)')
    return '(animgraph `AnimGraph`\n  '+'\n  '.join(nodes)+'\n  (bind Output (`Root` :`Result` Local)))'
