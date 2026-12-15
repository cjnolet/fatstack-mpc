#!/usr/bin/env python3
"""Build the supplied FreqHeads design as live MPC controls, not a flat screenshot."""
import argparse
from functools import lru_cache
import json
import math
from pathlib import Path
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT / 'plugins/Fatstack'
SKINS = PROJECT / 'skins'
ARTWORK = ROOT / 'artwork-input/freqheads'
FRAMES = 127
CANVAS = (1280, 628)
BACKGROUND = 'artwork-background.png'
OUTPUT_MIN_DB, OUTPUT_MAX_DB = -24, 12
OUTPUT_UNITY = -OUTPUT_MIN_DB / (OUTPUT_MAX_DB - OUTPUT_MIN_DB)
OUTPUT_BOUNDS = (1130, 218, 148, 230)
OUTPUT_THUMB_HEIGHT, OUTPUT_TRAVEL = 38, 192
KNOB_SIZE = 244
MAIN_KNOBS = ((206, 'FATNESS', 1, False), (470, 'COLOR', 2, False), (729, 'GAIN', 3, True))
MAIN_Y = 185
METER_MIN_DB, METER_MAX_DB = -60, 6
METER_TICKS_DB = (-60, -48, -36, -24, -18, -12, -6, 0, 6)
METER_BARS, METER_BAR_STEP, METER_SIZE, METER_Y = 32, 7, (24, 226), 244
METER_TICK_STEP = 27
METERS = ((90, 7), (129, 8), (1058, 9), (1093, 10))
OS_BOUNDS = (326, 535, 184, 59)
AUTO_BOUNDS = (783, 542, 85, 44)
MIX_BOUNDS = (1062, 540, 161, 49)
YELLOW = (255, 237, 0, 255)
RED = (255, 35, 25, 255)


def font(size):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', size)


@lru_cache(maxsize=1)
def knob_body():
    # Asset slicing only: imagegen supplied the transparent isolated face.
    source = Image.open(ARTWORK/'knob-face.png').convert('RGBA')
    return source.crop((365, 110, 1163, 908)).resize((522, 522), Image.Resampling.LANCZOS)


def knob_frame(value, bipolar=False):
    """Imagegen metal face beneath native, parameter-driven LED arc and needle."""
    # Supersample the native graphics to keep circles and diagonals smooth.
    scale = 3
    size = KNOB_SIZE*scale
    c = size/2
    image = Image.new('RGBA', (size, size))
    end = 135+270*value
    glow = Image.new('RGBA', image.size)
    gd = ImageDraw.Draw(glow)
    gd.arc((c-111*scale, c-111*scale, c+111*scale, c+111*scale), 135, 405,
           fill=(154, 21, 225, 100), width=15*scale)
    image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4*scale)))
    draw = ImageDraw.Draw(image)
    def arc(radius, start, stop, color, width):
        draw.arc((c-radius*scale, c-radius*scale, c+radius*scale, c+radius*scale), start, stop,
                 fill=color, width=width*scale)
    arc(118, 135, 405, (168, 84, 183, 255), 2)
    arc(115, 135, 405, (31, 9, 39, 255), 17)
    arc(112, 135, 405, (129, 35, 177, 255), 12)
    for angle in np.arange(137, 405, 9):
        a = math.radians(angle)
        draw.line((c+101*scale*math.cos(a), c+101*scale*math.sin(a),
                   c+115*scale*math.cos(a), c+115*scale*math.sin(a)), fill=(23, 5, 31, 255), width=2*scale)
    lit = Image.new('RGBA', image.size)
    ImageDraw.Draw(lit).arc((c-112*scale, c-112*scale, c+112*scale, c+112*scale), 135, end,
                           fill=(255, 186, 0, 220), width=12*scale)
    image.alpha_composite(lit.filter(ImageFilter.GaussianBlur(3*scale)))
    draw = ImageDraw.Draw(image)
    for a in np.arange(135, max(135, end), .6):
        fraction = min(1, max(0, (a-135)/120))
        color = (255, round(65+183*fraction), round(236*(1-fraction)), 255)
        arc(112, float(a), float(min(end, a+1.1)), color, 12)
    image.alpha_composite(knob_body(), (105, 105))
    draw = ImageDraw.Draw(image)
    theta = math.radians(135+270*value)
    start = (c+36*scale*math.cos(theta), c+36*scale*math.sin(theta))
    stop = (c+79*scale*math.cos(theta), c+79*scale*math.sin(theta))
    draw.line((start, stop), fill=(13, 12, 17, 240), width=9*scale)
    draw.line((start, stop), fill=(212, 211, 221, 255), width=6*scale)
    draw.line((start, stop), fill='white', width=3*scale)
    for x, y in (start, stop):
        draw.ellipse((x-2*scale, y-2*scale, x+2*scale, y+2*scale), fill='white')
    return image.resize((KNOB_SIZE, KNOB_SIZE), Image.Resampling.LANCZOS)


def meter_frame(value, clipped=False):
    image = Image.new('RGBA', METER_SIZE, (8, 9, 8, 255))
    draw = ImageDraw.Draw(image)
    level = METER_MIN_DB + (METER_MAX_DB-METER_MIN_DB)*value
    positions = np.linspace(0, 1, len(METER_TICKS_DB))
    visual = float(np.interp(level, METER_TICKS_DB, positions))
    lit_count = min(METER_BARS, max(0, int(math.floor(visual*METER_BARS+.5))))
    for step in range(METER_BARS):
        y = (METER_BARS-1-step)*METER_BAR_STEP+1
        db = float(np.interp((step+1)/METER_BARS, positions, METER_TICKS_DB))
        lit = step < lit_count or (clipped and db == 0)
        if not lit:
            color = (25, 27, 22, 255)
        elif clipped and db >= 0:
            color = RED
        else:
            # Green through yellow; an overload changes only the >=0 dB cells.
            t = np.clip((step-9)/10, 0, 1)
            color = (round(26+229*t), 255 if step < 26 else 237, 0, 255)
        draw.rectangle((1, y, 22, y+4), fill=color)
    return image


def meter_scale():
    image = Image.new('RGBA', (43, 240))
    draw = ImageDraw.Draw(image)
    for index, tick in enumerate(METER_TICKS_DB):
        y = 223 - index*METER_TICK_STEP
        draw.text((40, y), f'+{tick}' if tick > 0 else str(tick), font=font(16), anchor='rm',
                  fill=(255, 90, 80) if tick > 0 else 'white', stroke_width=1, stroke_fill='black')
    return image


def output_frame(value):
    image = Image.new('RGBA', OUTPUT_BOUNDS[2:])
    draw = ImageDraw.Draw(image)
    travel = OUTPUT_TRAVEL
    center = OUTPUT_THUMB_HEIGHT//2
    draw.rounded_rectangle((38, 1, 62, image.height-2), 12, fill=(8, 5, 12, 255), outline=(175, 119, 187, 255), width=2)
    draw.rounded_rectangle((44, 7, 56, image.height-9), 6, fill=(24, 8, 33, 255), outline=(66, 35, 80, 255), width=1)
    # Unnumbered reference-style guide marks use the OUT meter's exact rows.
    # The -60 row is below the physical fader, beside its readout, so it is
    # outside this rail. These are shared visual guides, not a gain scale:
    # the live dB readout remains the authoritative Output-gain indication.
    meter_rows = [METER_Y-3+223-index*METER_TICK_STEP for index in range(len(METER_TICKS_DB))]
    for global_y in sorted(meter_rows):
        y = global_y-OUTPUT_BOUNDS[1]
        if center <= y < image.height-2:
            draw.line((12, y, 27, y), fill=(190, 153, 205, 255), width=2)
            draw.line((75, y, 90, y), fill=(218, 190, 228, 255), width=2)
    top = round((1-value)*travel)
    thumb = Image.new('RGBA', (54, OUTPUT_THUMB_HEIGHT))
    td = ImageDraw.Draw(thumb)
    td.rounded_rectangle((0, 0, 53, OUTPUT_THUMB_HEIGHT-1), 12, fill=(48, 35, 58, 255))
    for y in range(2, OUTPUT_THUMB_HEIGHT-2):
        shade = round(np.interp(y, [2, 8, 17, 24, 35], [212, 161, 62, 43, 66]))
        td.line((3, y, 50, y), fill=(shade, max(0, shade-8), min(255, shade+9), 255))
    td.rounded_rectangle((1, 1, 52, OUTPUT_THUMB_HEIGHT-2), 10, outline=(152, 131, 161, 255), width=2)
    td.rounded_rectangle((4, center-4, 49, center+4), 4, fill=(255, 178, 0, 255))
    td.line((6, center, 47, center), fill=(255, 255, 88, 255), width=3)
    image.alpha_composite(thumb, (23, top))
    return image


def auto_image(on):
    image = Image.new('RGBA', AUTO_BOUNDS[2:])
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 83, 42), 21, fill=(15, 10, 19, 255), outline=(108, 62, 120, 255), width=2)
    x = 63 if on else 22
    if on:
        glow = Image.new('RGBA', image.size)
        ImageDraw.Draw(glow).ellipse((x-19, 3, x+19, 41), fill=(255, 203, 0, 180))
        image.alpha_composite(glow.filter(ImageFilter.GaussianBlur(4)))
        draw = ImageDraw.Draw(image)
    draw.ellipse((x-18, 4, x+18, 40), fill=(255, 225, 0, 255) if on else (67, 55, 76, 255),
                 outline=(255, 243, 117, 255) if on else (130, 106, 141, 255), width=1)
    return image


def strip(name, render):
    first = render(0)
    sheet = Image.new('RGBA', (first.width, first.height*FRAMES))
    for i in range(FRAMES):
        sheet.paste(render(i/(FRAMES-1)), (0, i*first.height))
    sheet.save(SKINS/name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--sdk', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sdk/'tools'))
    import gen_ui as ui
    obj = ui.obj
    SKINS.mkdir(parents=True, exist_ok=True)
    background = Image.open(ARTWORK/'clean-plate.png').convert('RGBA')
    # Static asset slicing preserves the supplied branding exactly.
    original = Image.open(ARTWORK/'user-reference.png').convert('RGBA')
    background.paste(original.crop((0, 0, original.width, 270)), (0, 0))
    background = background.resize(CANVAS, Image.Resampling.LANCZOS)
    background.save(SKINS/BACKGROUND)
    strip('main-uni.png', knob_frame)
    strip('main-bi.png', lambda value: knob_frame(value, True))
    strip('meter-live.png', meter_frame)
    strip('meter-clip.png', lambda value: meter_frame(value, True))
    strip('output-live.png', output_frame)
    meter_scale().save(SKINS/'meter-scale.png')
    for on in (False, True):
        auto_image(on).save(SKINS/('auto-on.png' if on else 'auto-off.png'))
    # Transparent native layers reveal the reference's own pill housings.
    for name, size in (('value-box.png', (157, 43)), ('mix-value.png', MIX_BOUNDS[2:]),
                       ('output-value.png', (100, 32))):
        Image.new('RGBA', size).save(SKINS/name)
    mix_idle = Image.new('RGBA', MIX_BOUNDS[2:])
    strip('mix-live.png', lambda value: mix_idle)
    arrow = Image.new('RGBA', (28, 24))
    ImageDraw.Draw(arrow).polygon(((4, 7), (24, 7), (14, 19)), fill=YELLOW)
    arrow.save(SKINS/'down-arrow.png')
    # Remove obsolete live assets from the previous, unrelated layout.
    for name in ('os-panel.png', 'selector-bg.png', 'os-on.png', 'os-off.png', 'output-track.png',
                 'output-thumb.png', 'control-bed.png', 'approved-content.png', 'output-header.png'):
        (SKINS/name).unlink(missing_ok=True)
    for choice in ('1x', '2x', '4x', '8x'):
        for state in ('on', 'off'):
            (SKINS/f'os-{choice}-{state}.png').unlink(missing_ok=True)
    definitions = []
    def define(name, value):
        definitions.append(obj(('key', name), ('value', value)))
    def entry(name, kind, data, bounds, parameter=None, focus='No'):
        mapping = [] if parameter is None else [('Data', f'Parameter {parameter}')]
        return ui.entry(name, kind, data, ' '.join(map(str, bounds)), focus, 'Show', 'Always', mapping)
    def image_entry(name, path, bounds):
        return entry(name, 'Image', obj(('version', 2), ('imageType', 'Regular'), ('colour', '0'), ('image', path)), bounds)
    def custom(name, kind, bounds, parameter, focus='No'):
        return entry(name, kind, obj(('version', 1), ('handleName', 'Data')), bounds, parameter, focus)
    def value_label(bounds, height):
        return entry('value', 'Label', obj(('version', 1), ('textStyle', obj(('version', 1),
            ('font', obj(('version', 1), ('name', 'Roboto'), ('style', 'Bold'), ('height', float(height)))),
            ('colour', 'ffffed00'), ('justification', 'horizontallyCentred verticallyCentred'), ('case', 'Original'))),
            ('type', 'Value'), ('handleName', 'Data')), bounds)
    for name, bipolar in (('knob overlay', False), ('knob overlay bipolar', True)):
        define(name, ui.overlay_component('KnobOverlay', ui.knob_overlay_data(bipolar), 'ff100b15'))
    define('menu overlay', ui.overlay_component('MenuOverlay', ui.menu_overlay_data(), 'ff100b15'))
    define('value box', ui.component_definition([], [value_label((0, 0, 157, 43), 30)], '00000000'))
    children = []
    for x, name, parameter, bipolar in MAIN_KNOBS:
        members = [entry('live knob', 'Knob', ui.knob_filmstrip_data('main-bi.png' if bipolar else 'main-uni.png', FRAMES),
                         (0, 0, KNOB_SIZE, KNOB_SIZE)),
                   custom('value', 'value box', (44, 263, 157, 43), None)]
        define('main '+name, ui.component_definition(ui.control_actions('knob overlay bipolar' if bipolar else 'knob overlay'), members, '00000000'))
        children.append(custom(name, 'main '+name, (x, MAIN_Y, KNOB_SIZE, 310), parameter, 'Yes'))
    for x, parameter in METERS:
        for clipped in (False, True):
            data = obj(('version', 2), ('imageType', 'FilmStrip'), ('colour', '0'),
                       ('image', 'meter-clip.png' if clipped else 'meter-live.png'), ('numFrames', FRAMES), ('handleName', 'Data'))
            if clipped:
                children.append(ui.entry(f'clip meter {parameter}', 'Image', data, f'{x} {METER_Y} 24 226', 'No', 'Hide', 'Always',
                                         [('Data', f'Parameter {parameter}')], invalidating=[f'IndexedEnabling/1/2/Parameter {parameter+4}']))
            else:
                children.append(entry(f'live meter {parameter}', 'Image', data, (x, METER_Y, *METER_SIZE), parameter))
    for x in (31, 999):
        children.append(image_entry(f'meter scale {x}', 'meter-scale.png', (x, METER_Y-3, 43, 240)))
    os_members = [value_label((0, 0, 135, 59), 32), image_entry('arrow', 'down-arrow.png', (132, 18, 28, 24))]
    os_actions = [ui.action('Mouse Down', 'Show Overlay', 'Data', 'menu overlay'),
                  ui.action('Enter Pressed', 'Show Overlay', 'Data', 'menu overlay')]
    define('oversampling menu', ui.component_definition(os_actions, os_members, '00000000'))
    children.append(custom('Oversampling', 'oversampling menu', OS_BOUNDS, 4, 'Yes'))
    # Direct native Button consumes taps; no label or transparent control overlays it.
    children.append(entry('Auto Gain', 'Button', ui.button_data('auto-on.png', 'auto-off.png', 1, 1), AUTO_BOUNDS, 5, 'Yes'))
    define('mix control', ui.component_definition(ui.control_actions('knob overlay'), [
        entry('drag value', 'Knob', ui.knob_filmstrip_data('mix-live.png', FRAMES, 'Horizontal'), (0, 0, *MIX_BOUNDS[2:])),
        value_label((0, 0, *MIX_BOUNDS[2:]), 31)], '00000000'))
    children.append(custom('Mix', 'mix control', MIX_BOUNDS, 6, 'Yes'))
    # Film-strip Knob is the known working MPC vertical-fader implementation.
    children.append(entry('Output', 'Knob', ui.knob_filmstrip_data('output-live.png', FRAMES), OUTPUT_BOUNDS, 0, 'Yes'))
    define('output value', ui.component_definition([], [value_label((0, 0, 100, 32), 22)], '00000000'))
    children.append(custom('Output value', 'output value', (1133, 451, 100, 32), 0))
    root = ui.component_definition([], children, 'ff100b15', bg_image=BACKGROUND)
    replacement = [obj(('key', 'Parameter 4'), ('value', ['1x', '2x', '4x', '8x'])),
                   obj(('key', 'Parameter 5'), ('value', ['Off', 'On']))]
    replacement += [obj(('key', f'Parameter {i}'), ('value', ['Off', 'On'])) for i in range(11, 15)]
    page = obj(('version', 1), ('componentDefinitions', obj(('version', 2), ('importFiles', []), ('localComponentDefinitions', definitions))),
               ('replacementStrings', replacement), ('info', obj(('version', 1), ('type', 'CompleteDescription'))),
               ('tabs', [obj(('version', 1), ('tabName', 'FATSTACK'), ('fnKeyIndex', 0), ('fnKeySubIndex', 0),
                             ('componentDefinition', root), ('qlinkBoundsData', []))]))
    (SKINS/'TUI.json').write_text(ui.dump_json(obj(('pageData', page)))+'\n')
    mapping = {str(q): -1 for q in range(1, 17)}
    mapping.update({'13': 1, '14': 2, '15': 3, '16': 0, '9': 4, '10': 5, '11': 6})
    qlinks = {f'Q-Link {q}': mapping[str(q)] for q in range(1, 17)}
    q = {'version': 4, 'info': {'version': 1, 'type': 'CompleteDescription'},
         'Screen Mode Q-Links': {'version': 4, 'map': [{'Tab': 1, 'SubTab': 1, 'Bank Direction': 'RowTopDown', 'Q-Links': qlinks}]},
         'Program Mode Q-Links': {f'Q-Link {i+1}': p for i, p in enumerate([0, 1, 2, 3, 4, 5, 6]+[-1]*9)}}
    (SKINS/'Q-Links.json').write_text(json.dumps(q, indent=2)+'\n')
    # Build-time preview uses these same assets and positions, at reference settings.
    preview = background.copy()
    for (x, name, _, bipolar), (value, text) in zip(MAIN_KNOBS, ((.8, '80%'), (.65, '65%'), (19/48, '-5.0 dB'))):
        preview.alpha_composite(knob_frame(value, bipolar), (x, MAIN_Y))
        ImageDraw.Draw(preview).text((x+122, 470), text, font=font(30), anchor='mm', fill=YELLOW)
    for x, _ in METERS:
        preview.alpha_composite(meter_frame((60-12)/66), (x, METER_Y))
    for x in (31, 999):
        preview.alpha_composite(meter_scale(), (x, METER_Y-3))
    preview.alpha_composite(output_frame(OUTPUT_UNITY), OUTPUT_BOUNDS[:2])
    preview.alpha_composite(auto_image(True), AUTO_BOUNDS[:2])
    preview.alpha_composite(arrow, (OS_BOUNDS[0]+132, OS_BOUNDS[1]+18))
    draw = ImageDraw.Draw(preview)
    draw.text((OS_BOUNDS[0]+67, OS_BOUNDS[1]+29), '4x', font=font(32), anchor='mm', fill=YELLOW)
    draw.text((MIX_BOUNDS[0]+80, MIX_BOUNDS[1]+24), '100%', font=font(31), anchor='mm', fill=YELLOW)
    draw.text((1183, 467), '0.0 dB', font=font(22), anchor='mm', fill=YELLOW)
    preview.save(ROOT/'skin-preview.png')
    for x, level in ((90, 1.5), (1093, 6)):
        preview.alpha_composite(meter_frame((60+level)/66, True), (x, METER_Y))
    preview.save(ROOT/'clipping-preview.png')
    print('Generated FreqHeads reference skin: live knobs/rings, +6 dB meters, +12 dB Output, menu, toggle and Mix')


if __name__ == '__main__':
    main()
