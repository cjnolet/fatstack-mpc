#!/usr/bin/env python3
"""Generate live MPC controls over the cleaned FATSTACK artwork."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / "plugins/Fatstack"
SKINS = PROJECT / "skins"
FRAMES = 127
BACKGROUND = "artwork-background.png"
PANEL = (13, 11, 16, 255)
OUTPUT_MIN_DB, OUTPUT_MAX_DB = -24, 10
OUTPUT_UNITY = -OUTPUT_MIN_DB / (OUTPUT_MAX_DB - OUTPUT_MIN_DB)
OUTPUT_TICKS_DB = (10, 6, 0, -6, -12, -18, -24)
KNOB_SIZE = 236
MAIN_KNOBS = ((197,"FATNESS",1,False),(437,"COLOR",2,False),(682,"GAIN",3,True))
MAIN_Y, MAIN_WIDTH, MAIN_HEIGHT = 196, 236, 301
OUTPUT_BOUNDS = (966,172,182,284)
OUTPUT_THUMB_HEIGHT = 32
OUTPUT_TICK_STEP = 42


def font(size):
    for path in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Helvetica.ttc"):
        if Path(path).exists(): return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def knob_frame(value, bipolar=False):
    size = 264
    image = Image.new("RGBA", (size, size), (0,0,0,0))
    draw = ImageDraw.Draw(image)
    center = size / 2
    yy, xx = np.mgrid[:size, :size]
    radius = np.sqrt((xx-center)**2 + (yy-center)**2)
    angle = np.arctan2(yy-center, xx-center)
    shade = np.clip(145 + 65*(.5+.5*np.cos(4*angle+.6)) + 4*np.cos(radius*2.2) - .15*radius, 80, 230)
    pixels = np.asarray(image).copy()
    mask = radius <= 90
    for channel,tint in enumerate((1.04,.99,1.02)):
        pixels[...,channel][mask] = np.clip(shade[mask]*tint,0,255)
    pixels[...,3][mask] = 255
    image = Image.fromarray(pixels)
    draw = ImageDraw.Draw(image)
    draw.ellipse((42, 42, 222, 222), outline=(172, 108, 35, 255), width=3)
    draw.ellipse((44, 44, 220, 220), outline=(53, 38, 28, 255), width=2)
    theta = math.radians(135 + 270*value)
    start = (center+26*math.cos(theta), center+26*math.sin(theta))
    end = (center+80*math.cos(theta), center+80*math.sin(theta))
    draw.line((start, end), fill=(185, 77, 0, 255), width=12)
    draw.line((start, end), fill=(255, 218, 0, 255), width=8)
    draw.line((start, end), fill=(255, 255, 210, 255), width=2)
    return image.resize((KNOB_SIZE,KNOB_SIZE),Image.Resampling.LANCZOS)


def fader_frame(value):
    # Erase the artwork's baked fader, including its glow and fixed thumb.
    # Keep the live thumb entirely inside the strip at both ends.
    image = Image.new("RGBA", (290, 54), (3, 3, 5, 255))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 14, 275, 37), 11, fill=(53, 29, 7), outline=(155, 74, 8), width=2)
    end = 22 + round(245*value)
    draw.rounded_rectangle((20, 20, max(24, end), 31), 5, fill=(255, 220, 0))
    draw.ellipse((end-17, 9, end+17, 43), fill=(185, 171, 176), outline=(255, 221, 199), width=2)
    draw.line((end, 12, end, 40), fill=(91, 65, 73), width=2)
    return image


def meter_frame(value, clipped=False):
    image = Image.new("RGBA", (20, 267), (10, 8, 5, 255))
    draw = ImageDraw.Draw(image)
    count = 25
    # Match the artwork's denser 6 dB divisions above -24 dB and 12 dB below.
    displayed = float(np.interp(-60+60*value, [-60,-48,-36,-24,-18,-12,-6,0], np.linspace(0,1,8)))
    for step in range(count):
        y = 267 - (step+1)*10
        fraction = step / (count-1)
        lit = displayed >= (step+1)/count
        colour = ((255, 35, 25, 255) if clipped else (255, int(248-123*fraction), 0, 255)) if lit else (55, 28, 4, 255)
        draw.rectangle((1, y, 18, y+7), fill=colour)
    return image


def strip(name, render):
    first = render(0)
    sheet = Image.new("RGBA", (first.width, first.height*FRAMES))
    for frame in range(FRAMES): sheet.paste(render(frame/(FRAMES-1)), (0, frame*first.height))
    sheet.save(SKINS/name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sdk", type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sdk/"tools"))
    import gen_ui as ui
    obj = ui.obj
    SKINS.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT/"artwork-input/background-controls-cleared-v2.png", SKINS/BACKGROUND)
    strip("main-uni.png", knob_frame)
    strip("main-bi.png", lambda v: knob_frame(v, True))
    strip("mix-live.png", fader_frame)
    strip("meter-live.png", meter_frame)
    strip("meter-clip.png", lambda value: meter_frame(value, True))
    for on in (False, True):
        image = Image.new("RGBA", (50, 50), (0,0,0,0))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((4, 4, 46, 46), 8, fill=(23, 16, 3), outline=(255, 204, 0) if on else (104, 67, 15), width=3)
        if on: draw.line(((12, 25), (21, 34), (39, 13)), fill=(255, 245, 0), width=5)
        image.save(SKINS/("auto-on.png" if on else "auto-off.png"))
    for name,size in (("value-box.png",(157,41)),("mix-value.png",(132,54))):
        image=Image.new("RGBA",size,(3,3,5,255) if name=="mix-value.png" else (0,0,0,0));draw=ImageDraw.Draw(image)
        if name=="mix-value.png":
            draw.rounded_rectangle((7,7,size[0]-8,size[1]-8),12,fill=(9,7,9,255),outline=(229,119,9,255),width=2)
        image.save(SKINS/name)
    for choice in ("1x","2x","4x","8x"):
        for on in (False,True):
            image=Image.new("RGBA",(50,42),(3,3,5,255));draw=ImageDraw.Draw(image)
            draw.rounded_rectangle((1,1,48,40),7,fill=(92,46,2,255) if on else (13,10,8,255),outline=(255,205,0,255) if on else (128,72,14,255),width=2)
            draw.text((25,21),choice,font=font(21),anchor="mm",fill="white")
            image.save(SKINS/(f"os-{choice}-"+("on.png" if on else "off.png")))
    # Use the same film-strip Knob parser as the working main knobs and Mix.
    track=Image.new("RGBA",OUTPUT_BOUNDS[2:],(0,0,0,0));draw=ImageDraw.Draw(track)
    travel=OUTPUT_TICK_STEP*(len(OUTPUT_TICKS_DB)-1)
    assert OUTPUT_BOUNDS[3]==travel+OUTPUT_THUMB_HEIGHT
    draw.rounded_rectangle((54,16,62,16+travel),4,fill=(12,8,10,240),outline=(229,119,9,255),width=2)
    for index,tick in enumerate(OUTPUT_TICKS_DB):
        y=16+index*OUTPUT_TICK_STEP
        colour=(255,211,0) if tick==0 else (218,204,184)
        draw.text((112,y),f"+{tick}" if tick>0 else str(tick),font=font(22),anchor="lm",fill=colour)
        draw.line((62,y,107,y),fill=colour,width=2)
    thumb=Image.new("RGBA",(90,OUTPUT_THUMB_HEIGHT),(0,0,0,0));draw=ImageDraw.Draw(thumb)
    draw.rounded_rectangle((1,1,88,30),6,fill=(153,139,142),outline=(255,223,193),width=2)
    draw.line((12,16,77,16),fill=(255,215,0),width=2)
    def output_frame(value):
        frame=track.copy()
        db_value=OUTPUT_MIN_DB+value*(OUTPUT_MAX_DB-OUTPUT_MIN_DB)
        visual=float(np.interp(db_value,list(reversed(OUTPUT_TICKS_DB)),np.linspace(0,1,len(OUTPUT_TICKS_DB))))
        frame.alpha_composite(thumb,(13,round((1-visual)*travel)))
        return frame
    strip("output-live.png",output_frame)
    Image.new("RGBA",(206,42),(3,3,5,255)).save(SKINS/"os-panel.png")
    output_value=Image.new("RGBA",(182,28),(0,0,0,0))
    output_value.save(SKINS/"output-value.png")
    output_header=Image.new("RGBA",(182,39),(0,0,0,0));draw=ImageDraw.Draw(output_header)
    draw.text((125,20),"OUTPUT",font=font(21),anchor="mm",fill="white")
    output_header.save(SKINS/"output-header.png")
    for obsolete in ("selector-bg.png","down-arrow.png","os-on.png","os-off.png","output-track.png","output-thumb.png","control-bed.png","approved-content.png"):
        (SKINS/obsolete).unlink(missing_ok=True)
    defs = []
    style = {"background":"ff0d0b10", "text":"ffffed00", "muted":"ffffffff", "accent":"ffff9b16"}
    for name, bipolar in (("knob overlay",False),("knob overlay bipolar",True)):
        defs.append(obj(("key",name),("value",ui.overlay_component("KnobOverlay",ui.knob_overlay_data(bipolar),style["background"]))))
    def entry(name, kind, data, bounds, parameter=None, focus="No"):
        mapping=[] if parameter is None else [("Data",f"Parameter {parameter}")]
        return ui.entry(name,kind,data," ".join(map(str,bounds)),focus,"Show","Always",mapping)
    def label(kind,bounds,parameter=None,text=None,height=28,colour="ffffec00"):
        return entry("label","Label",ui.label_data(kind,colour,height,"horizontallyCentred verticallyCentred",text),bounds,parameter)
    defs.append(obj(("key","value box"),("value",ui.component_definition([], [label("Value",(0,0,157,41),height=29)], "00000000",bg_image="value-box.png"))))
    children=[]
    for x,name,index,bipolar in MAIN_KNOBS:
        members=[entry("live knob","Knob",ui.knob_filmstrip_data("main-bi.png" if bipolar else "main-uni.png",FRAMES),(0,6,KNOB_SIZE,KNOB_SIZE)),
                 label("Text",(0,232,MAIN_WIDTH,31),text=name,height=27,colour="ffffffff"),
                 entry("value","value box",obj(("version",1),("handleName","Data")),(40,260,157,41))]
        definition="main "+name
        defs.append(obj(("key",definition),("value",ui.component_definition(ui.control_actions("knob overlay bipolar" if bipolar else "knob overlay"),members,"00000000"))))
        children.append(entry(name,definition,obj(("version",1), ("handleName","Data")),(x,MAIN_Y,MAIN_WIDTH,MAIN_HEIGHT),index,"Yes"))
    for x,index in ((39,7),(64,8),(1170,9),(1195,10)):
        meter=obj(("version",2),("imageType","FilmStrip"),("colour","0"),("image","meter-live.png"),("numFrames",FRAMES),("handleName","Data"))
        children.append(entry(f"live meter {index}","Image",meter,(x,181,20,267),index))
        red_meter=obj(("version",2),("imageType","FilmStrip"),("colour","0"),("image","meter-clip.png"),("numFrames",FRAMES),("handleName","Data"))
        children.append(ui.entry(f"clip meter {index}","Image",red_meter,f"{x} 181 20 267","No","Hide","Always",
                                 [("Data",f"Parameter {index}")],invalidating=[f"IndexedEnabling/1/2/Parameter {index+4}"]))
    # Native buttons bind directly to the parameter. Captions are baked into
    # their PNGs, with no focusable container or label over their touch targets.
    panel_data=obj(("version",2),("imageType","Regular"),("colour","0"),("image","os-panel.png"))
    children.append(entry("Oversampling background","Image",panel_data,(126,545,206,42)))
    for index,text in enumerate(("1x","2x","4x","8x")):
        children.append(entry("Oversampling "+text,"Button",ui.button_data(f"os-{text}-on.png",f"os-{text}-off.png",index,4),(126+index*52,545,50,42),4,"Yes"))
    defs.append(obj(("key","auto toggle"),("value",ui.component_definition([ui.action("Mouse Down","Q-Link","Data","")],
        [entry("check","Button",ui.button_data("auto-on.png","auto-off.png",1,1),(0,0,50,50))],"00000000"))))
    children.append(entry("Auto Gain","auto toggle",obj(("version",1),("handleName","Data")),(562,531,50,50),5,"Yes"))
    defs.append(obj(("key","mix control"),("value",ui.component_definition(ui.control_actions("knob overlay"),[
        entry("Mix","Knob",ui.knob_filmstrip_data("mix-live.png",FRAMES,"Horizontal"),(0,0,290,54))],"ff030305"))))
    children.append(entry("Mix","mix control",obj(("version",1),("handleName","Data")),(800,530,290,54),6,"Yes"))
    mix_value=ui.component_definition([], [label("Value",(0,0,132,54),height=26,colour="ffffffff")], "ff030305",bg_image="mix-value.png")
    defs.append(obj(("key","mix value"),("value",mix_value)))
    children.append(entry("Mix value","mix value",obj(("version",1),("handleName","Data")),(1096,530,132,54),6))
    output_fader=ui.knob_filmstrip_data("output-live.png",FRAMES)
    header_data=obj(("version",2),("imageType","Regular"),("colour","0"),("image","output-header.png"))
    children.append(entry("Output header","Image",header_data,(966,133,182,39)))
    children.append(entry("Output","Knob",output_fader,OUTPUT_BOUNDS,0,"Yes"))
    defs.append(obj(("key","output value"),("value",ui.component_definition([], [label("Value",(0,0,116,28),height=24,colour="ffffffff")],"00000000",bg_image="output-value.png"))))
    children.append(entry("Output value","output value",obj(("version",1),("handleName","Data")),(966,456,182,28),0))
    root=ui.component_definition([],children,"ff0d0b10",bg_image=BACKGROUND)
    page=obj(("version",1),("componentDefinitions",obj(("version",2),("importFiles",[]),("localComponentDefinitions",defs))),
             ("replacementStrings",[obj(("key","Parameter 4"),("value",["1x","2x","4x","8x"])),obj(("key","Parameter 5"),("value",["Off","On"]))]+
              [obj(("key",f"Parameter {i}"),("value",["Off","On"])) for i in range(11,15)]),
             ("info",obj(("version",1),("type","CompleteDescription"))),
             ("tabs",[obj(("version",1),("tabName","FATSTACK"),("fnKeyIndex",0),("fnKeySubIndex",0),("componentDefinition",root),("qlinkBoundsData",[]))]))
    (SKINS/"TUI.json").write_text(ui.dump_json(obj(("pageData",page)))+"\n")
    mapping={str(q):-1 for q in range(1,17)}
    mapping.update({"13":1,"14":2,"15":3,"16":0,"9":4,"10":5,"11":6})
    qlinks={f"Q-Link {q}":mapping[str(q)] for q in range(1,17)}
    q={"version":4,"info":{"version":1,"type":"CompleteDescription"},"Screen Mode Q-Links":{"version":4,"map":[{"Tab":1,"SubTab":1,"Bank Direction":"RowTopDown","Q-Links":qlinks}]},
       "Program Mode Q-Links":{f"Q-Link {i+1}":p for i,p in enumerate([0,1,2,3,4,5,6]+[-1]*9)}}
    (SKINS/"Q-Links.json").write_text(json.dumps(q,indent=2)+"\n")
    # Render the same layers at example settings as a build-time layout preview.
    preview=Image.open(SKINS/BACKGROUND).convert("RGBA")
    draw=ImageDraw.Draw(preview)
    example_values={"FATNESS":(.8,"80 %"),"COLOR":(.65,"65 %"),"GAIN":(19/48,"-5.0 dB")}
    for x,name,index,bipolar in MAIN_KNOBS:
        value,text=example_values[name]
        preview.alpha_composite(knob_frame(value,bipolar),(x,MAIN_Y+6))
        draw=ImageDraw.Draw(preview)
        draw.text((x+MAIN_WIDTH/2,443.5),name,font=font(26),anchor="mm",fill="white")
        preview.alpha_composite(Image.open(SKINS/"value-box.png"),(x+40,456));draw=ImageDraw.Draw(preview)
        draw.text((x+118.5,476.5),text,font=font(28),anchor="mm",fill="#ffed00")
    for x,level in ((39,.78),(64,.7),(1170,.73),(1195,.68)):preview.alpha_composite(meter_frame(level),(x,181))
    preview.alpha_composite(Image.open(SKINS/"auto-off.png"),(562,531));preview.alpha_composite(fader_frame(1),(800,530))
    draw=ImageDraw.Draw(preview);draw.rectangle((126,545,331,586),fill=(3,3,5,255))
    for index,text in enumerate(("1x","2x","4x","8x")):
        x=126+index*52
        preview.alpha_composite(Image.open(SKINS/(f"os-{text}-"+("on.png" if index==2 else "off.png"))),(x,545))
    preview.alpha_composite(Image.open(SKINS/"mix-value.png"),(1096,530));draw=ImageDraw.Draw(preview);draw.text((1162,557),"100 %",font=font(25),anchor="mm",fill="white")
    preview.alpha_composite(output_header,(966,133))
    preview.alpha_composite(output_frame(OUTPUT_UNITY),OUTPUT_BOUNDS[:2])
    preview.alpha_composite(output_value,(966,456))
    draw=ImageDraw.Draw(preview);draw.text((1024,470),"0.0 dB",font=font(23),anchor="mm",fill="white")
    preview.save(ROOT/"skin-preview.png")
    print("Generated live skin assets and TUI over the cleaned artwork copy")


if __name__ == "__main__": main()
