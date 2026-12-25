"""Windborne dust strata registered in world space, backlit by the storm."""
from kit import *
def bank(x,y,z,wide,high,k,opacity,colour,vel=1):
    m=bpy.data.materials.new(f'dust front {x}')
    m.use_nodes=True;m.cycles.emission_sampling='NONE'
    nt=m.node_tree
    new=nt.nodes.new;join=nt.links.new
    out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
    co=new('ShaderNodeTexCoord')
    axes=new('ShaderNodeSeparateXYZ');join(co.outputs['UV'],axes.inputs[0])
    fade=new('ShaderNodeMapRange');fade.interpolation_type='SMOOTHSTEP'
    fade.inputs['From Min'].default_value=.13;fade.inputs['From Max'].default_value=1.
    fade.inputs['To Min'].default_value=1.;fade.inputs['To Max'].default_value=0.
    join(axes.outputs[1],fade.inputs[0])
    mp=new('ShaderNodeMapping');mp.inputs['Scale'].default_value=(10.25,1.9,1.)
    join(co.outputs['UV'],mp.inputs[0])
    for f in (0,56):
        mp.inputs['Location'].default_value=(k*7.3+vel*.023*f,k*1.75-.003*f,1.7*k)
        mp.inputs['Location'].keyframe_insert('default_value',frame=f)
    ns=new('ShaderNodeTexNoise');ns.inputs['Scale'].default_value=1.45
    ns.inputs['Detail'].default_value=6.5;ns.inputs['Roughness'].default_value=.65
    ns.inputs['Distortion'].default_value=.37;join(mp.outputs[0],ns.inputs[0])
    ff=new('ShaderNodeMapRange');ff.inputs['From Min'].default_value=.28;ff.inputs['From Max'].default_value=.70
    ff.inputs['To Min'].default_value=.12;ff.inputs['To Max'].default_value=opacity;join(ns.outputs[0],ff.inputs[0])
    bottom=new('ShaderNodeMapRange');bottom.interpolation_type='SMOOTHSTEP'
    bottom.inputs['From Min'].default_value=.02;bottom.inputs['From Max'].default_value=.39
    join(axes.outputs[1],bottom.inputs[0])
    al=math_node(nt,'MULTIPLY',ff.outputs[0],fade.outputs[0])
    if x<350:al=math_node(nt,'MULTIPLY',al,bottom.outputs[0])
    tilt=.16*math.sin(k*4.5) if x<220 else .026
    fog=new('ShaderNodeEmission');fog.inputs[0].default_value=(*colour,1)
    tr=new('ShaderNodeBsdfTransparent');mx=new('ShaderNodeMixShader')
    join(al,mx.inputs[0]);join(tr.outputs[0],mx.inputs[1]);join(fog.outputs[0],mx.inputs[2]);join(mx.outputs[0],out.inputs['Surface'])
    lin(nt)
    o=quads('drift',[([(x+tilt*wide,y+wide,z),(x-tilt*wide,y-wide,z),(x-tilt*wide,y-wide,z+high),(x+tilt*wide,y+wide,z+high)],(0,0,1,1))],m,'fx')
    o.visible_shadow=o.visible_glossy=o.visible_diffuse=o.visible_volume_scatter=False
def airborne():
    bank(720,0,-22,1170,211,9,.96,(.48,.258,.128),.38)
    bank(425,0,-12,705,86,7,.91,(.63,.35,.159),.5)
    bank(264,0,-7,394,45,17,.78,(.56,.324,.182),.7)
    bank(193,0,-2,300,16,21,.48,(.72,.39,.18),.87)
    for k,x in enumerate((95,122,152)):
        bank(x,0,-1.2,180,5.05+k*.74,k,.22,(.82,.485,.247),2.2)
