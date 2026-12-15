#!/usr/bin/env python3
"""Build custom MPC skin from the original approved 1648x928 mockup.
Run with SDK checkout and original PNG. No generic grid or static readouts.
"""
import argparse, sys, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
p=argparse.ArgumentParser()
p.add_argument("mockup",type=Path)
p.add_argument("sdk",type=Path)
a=p.parse_args()
sys.path.insert(0,str(a.sdk.resolve()/"tools"))
import gen_ui as u
root=Path(__file__).resolve().parent
out=root/"skins"; out.mkdir(exist_ok=True)
im=Image.open(a.mockup).convert("RGB").resize((1648,928),Image.Resampling.LANCZOS)
# Preserve original logo, mascot and textured artwork; host owns outer chrome.
bg=im.crop((0,90,1648,815)).resize((1280,563),Image.Resampling.LANCZOS)
canvas=Image.new("RGB",(1280,628),(15,12,19)); canvas.paste(bg,(0,0))
d=ImageDraw.Draw(canvas)
# Cover mockup's static meters and numeric values; never present them as live.
for x in (0,1150):
    d.rectangle((x,128,x+130,563),fill=(15,12,19))
for x in (250,557,866):
    d.rounded_rectangle((x,497,x+160,548),radius=12,fill=(12,9,8),outline=(160,82,12),width=2)
d.rounded_rectangle((10,565,1270,622),radius=15,fill=(20,16,23),outline=(116,68,28),width=2)
canvas.save(out/"background.png")
# Original metal face sampled from Gain knob; reconstruct pointer and ring for each frame.
face=im.crop((1124,455,1332,663)).resize((164,164),Image.Resampling.LANCZOS)
# Remove the original fixed pointer by mirroring the lower half into the upper half.
face.paste(face.crop((0,82,164,164)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(0,0))
mask=Image.new("L",(164,164)); ImageDraw.Draw(mask).ellipse((0,0,163,163),fill=255)
N=101; S=264
strip=Image.new("RGBA",(S,S*N))
for i in range(N):
    frame=Image.new("RGBA",(S,S)); dr=ImageDraw.Draw(frame)
    dr.ellipse((1,1,S-2,S-2),fill=(26,15,8,255),outline=(220,133,47,255),width=3)
    dr.ellipse((22,22,S-23,S-23),fill=(12,9,8,255),outline=(106,56,19,255),width=2)
    for j in range(19):
        start=135+j*270/19
        dr.arc((12,12,S-13,S-13),start,start+270/19-2,fill=(255,192,12,255) if j/18<=i/100 else (92,48,12,255),width=16)
    frame.paste(face,(50,50),mask)
    theta=math.radians(135+270*i/100)
    xy=lambda r:(S/2+r*math.cos(theta),S/2+r*math.sin(theta))
    dr=ImageDraw.Draw(frame); dr.line([xy(34),xy(78)],fill=(255,209,35,255),width=7)
    strip.paste(frame,(0,i*S))
strip.save(out/"knob.png")
style=dict(u.DEFAULT_STYLE,background="ff100c13",accent="ffffa012",text="ffffdf35",muted="fff5eee6")
obj=u.obj
def knob():
    children=[u.entry("knob","Knob",u.knob_filmstrip_data("knob.png",N),"0 0 264 264","No","Show","Always"),
              u.entry("value","Label",u.label_data("Value",style["text"],29,"horizontallyCentred verticallyCentred"),"52 264 160 42","No","Show","Always")]
    return u.component_definition(u.control_actions("knob overlay"),children,"00000000")
defs=[("large knob",knob()),("knob overlay",u.overlay_component("KnobOverlay",u.knob_overlay_data(False),style["background"]))]
children=[]
for name,index,x in [("Fatness",1,200),("Color",2,508),("Gain",3,817)]:
    children.append(u.entry(name,"large knob",obj(("version",1),("handleName","Data")),f"{x} 234 264 306","Yes","Hide","Always",remap=[("Data",f"Parameter {index}")]))
# Output remains accessible, with a real value instead of the mockup's unsupported controls.
children.append(u.entry("Output","Slider",u.slider_data(),"440 571 400 44","Yes","Hide","Always",remap=[("Data","Parameter 0")]))
tab=obj(("version",1),("tabName","FATSTACK"),("fnKeyIndex",0),("fnKeySubIndex",0),("componentDefinition",u.component_definition([],children,style["background"],bg_image="background.png")),("qlinkBoundsData",["190 224 901 398"]))
tui=obj(("pageData",obj(("version",1),("componentDefinitions",obj(("version",2),("importFiles",[]),("localComponentDefinitions",[obj(("key",k),("value",v)) for k,v in defs]))),("replacementStrings",[]),("info",obj(("version",1),("type","CompleteDescription"))),("tabs",[tab]))))
qmap=obj(*[(f"Q-Link {i}",{13:1,14:2,15:3,16:0}.get(i,-1)) for i in range(1,17)])
q=obj(("version",4),("info",obj(("version",1),("type","CompleteDescription"))),("Screen Mode Q-Links",obj(("version",4),("map",[obj(("Tab",1),("SubTab",1),("Bank Direction","RowTopDown"),("Q-Links",qmap))]))),("Program Mode Q-Links",obj(*[(f"Q-Link {i}",i-1 if i<=4 else -1) for i in range(1,17)])))
for name,data in [("TUI.json",tui),("Q-Links.json",q)]:
    (out/name).write_text(u.dump_json(data)+"\n")
print("Generated custom skin:",out)
