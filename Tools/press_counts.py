"""Six-place stroke counters on the existing manual press cabinets.
CP-02 is out of production. Its original fixed display remains independent.
"""
# Counter load for this lot and formation time, in seconds on the Trace clip.
# The press completes one part, then returns to the initial lot on rollover.
METERS={'Count01':(9372,10.092),'Count03':(16829,10.305),'Count04':(2558,20.545)}

def cabinet(key):
    return 'Lesson_Badge'+key[-1]+'_P'+key[-2:]

def shader(key):
    first,stroke=METERS[key]
    # Encode each digit before shader compilation. Floating point division
    # and remainder can truncate the least significant active digit on SM5.
    codes=(63,6,91,79,102,109,125,7,127,111)
    def masks(number):
        bars=[str(codes[int(d)])+'u' for d in f'{number:06d}']
        return '('+''.join(f'column<{i}.5?{v}:' for i,v in enumerate(bars[:-1]))+bars[-1]+')'
    # The separate chamfered bars, cover glass, frame and ID plate all stay
    # in place. Use the original badge-relative spacing from lesson_model.
    return """
if (RG.x>.02 && RG.y<.40) return float3(RG.xy,BQ.x);
float2 face=(P.yz-Pivot.yz)-float2(-44.,.11);
float column=clamp(round((5.04-face.x)/2.016),0.,5.);
float y=face.x-5.04+2.016*column;
float z=face.y;
uint bits=Clock>=STROKE_TIME?AFTER_MASK:BEFORE_MASK;
// Top, top right, bottom right, bottom, bottom left, top left, middle.
uint strip=abs(z)<.092?6u:z>=1.298?0u:z<=-1.298?3u:
           (y<0.?(z>0.?1u:2u):(z>0.?5u:4u));
return ((bits>>strip)&1u)!=0u?float3(.075,.571,.173):float3(.007,.014,.014);
""".replace('STROKE_TIME',str(stroke)).replace('BEFORE_MASK',masks(first)).replace('AFTER_MASK',masks(first+1))

def fit(actors,screens):
    import unreal as u
    for key in METERS:
        actor=actors[cabinet(key)]
        c=actor.get_component_by_class(u.StaticMeshComponent)
        assert str(c.get_material_slot_names()[0])=='PanelCoat'
        actor.modify()
        c.modify()
        c.set_material(0,screens[key])
        tags=list(map(str,actor.get_editor_property('tags')))
        actor.set_editor_property('tags',list(dict.fromkeys(tags+['Station_Read'+key])))
