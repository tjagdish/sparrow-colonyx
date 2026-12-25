"""Build a Blender Video Sequencer project from the silent shot files and original audio."""
import argparse, json, sys, os
from pathlib import Path
import bpy
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

ROOT = Path(__file__).resolve().parent
def make(output, replace):
    if output.exists():
        raise SystemExit(f'{output.name} exists. Choose a new filename to keep your edits.')
    bpy.ops.wm.read_factory_settings(use_empty=True, app_template='Video_Editing')
    s=bpy.context.scene
    s.name='Sparrow'
    r=s.render
    r.resolution_x,r.resolution_y,r.resolution_percentage=3840,2160,100
    r.fps,r.fps_base=24,1
    r.pixel_aspect_x=r.pixel_aspect_y=1
    r.use_sequencer=True
    r.use_compositing=False
    r.use_file_extension=True
    r.image_settings.media_type='VIDEO'
    r.image_settings.file_format='FFMPEG'
    r.ffmpeg.format='MPEG4'
    r.ffmpeg.codec='H264'
    r.ffmpeg.constant_rate_factor='HIGH'
    r.ffmpeg.audio_codec='AAC'
    r.ffmpeg.audio_bitrate=320
    r.ffmpeg.audio_mixrate=48000
    r.filepath='//renders/Sparrow-'
    s.view_settings.view_transform='Standard'
    s.view_settings.look='None'
    s.view_settings.exposure=0
    s.view_settings.gamma=1
    s.sequencer_colorspace_settings.name='sRGB'
    s.frame_start,s.frame_end=0,2303
    ed=s.sequence_editor_create()
    def rel(p):return '//'+str(p.relative_to(ROOT))
    for channel,stem in [(1,'mix'),(2,'music'),(3,'effects')]:
        src=ROOT/'film/audio'/(stem+'.wav')
        st=ed.strips.new_sound(stem,str(src),channel,0)
        st.sound.filepath=rel(src)
        st.mute=channel!=1
        if st.frame_final_duration!=2304:raise ValueError((stem,st.frame_final_duration))
    names=json.loads((ROOT/'shots.json').read_text())
    for i,name in enumerate(names):
        a=int(name[:4])
        b=int(names[i+1][:4]) if i+1<len(names) else 2304
        shot=name[5:-4]
        new=ROOT/'out/rebuild/parts'/name
        src=new if replace and new.is_file() else ROOT/'out/reprise/parts'/name
        print(name,flush=True)
        st=ed.strips.new_movie(shot,str(src),4,a)
        st.filepath=rel(src)
        if st.frame_final_start!=a or st.frame_final_end!=b:raise ValueError((name,a,b,st.frame_final_duration))
        s.timeline_markers.new(shot,frame=a)
    for a,label in [(173,'Grow beds'),(930,'Flash'),(941,'Shock'),(992,'Rabbit'),(2111,'Emblem')]:
        s.timeline_markers.new(label,frame=a)
    s.frame_set(994)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(output),compress=not bool(os.getenv('UNCOMPRESSED')),relative_remap=False)
    print(f'Saved {output.name} with 25 movie strips, full mix and two muted stems.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path,help='A new .blend filename beside this script')
    p.add_argument('--rebuilt',action='store_true',help='Prefer replacements from out/rebuild/parts')
    a=p.parse_args()
    dst=a.output.resolve()
    if dst.parent!=ROOT or dst.suffix!='.blend':p.error('Use a .blend filename inside the production directory.')
    make(dst,a.rebuilt)
