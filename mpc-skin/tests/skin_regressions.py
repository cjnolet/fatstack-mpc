"""Check live FreqHeads controls, uncluttered touch targets and peak-meter geometry."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

root = Path(__file__).resolve().parents[1]
skins = root/'plugins/Fatstack/skins'
page = json.loads((skins/'TUI.json').read_text())['pageData']
defs = {d['key']: d['value'] for d in page['componentDefinitions']['localComponentDefinitions']}
root_entries = page['tabs'][0]['componentDefinition']['componentsData']
children = {e['componentData']['name']: e for e in root_entries}


def bounds(entry):
    return tuple(map(int, entry['bounds']['bounds'].split()))


def binding(entry):
    return {m['key']: m['value'] for m in entry['handle remapping']['map']}


def intersects(a, b):
    x,y,w,h = a
    xx,yy,ww,hh = b
    return x < xx+ww and xx < x+w and y < yy+hh and yy < y+h


def check_custom_data(node):
    if isinstance(node, dict):
        component = node.get('componentData', {})
        if component.get('type') in defs:
            assert component.get('data', {}).get('version') == 1
            assert component['data'].get('handleName') == 'Data', 'Custom component missing its required Data handle'
        for value in node.values():
            check_custom_data(value)
    elif isinstance(node, list):
        for value in node:
            check_custom_data(value)


check_custom_data(page)
try:
    check_custom_data({'componentData': {'type': 'main FATNESS', 'data': {'version': 1}}})
except AssertionError:
    pass
else:
    raise AssertionError('Blank-screen guard accepted a missing custom-component handle')

# Exactly seven live user controls; monitor overlays must never take focus.
controls = {'Output': 0, 'FATNESS': 1, 'COLOR': 2, 'GAIN': 3, 'Oversampling': 4, 'Auto Gain': 5, 'Mix': 6}
assert {n for n,e in children.items() if e['bounds']['acceptsHWFocus']=='Yes'} == set(controls)
for name, parameter in controls.items():
    e = children[name]
    assert binding(e) == {'Data': f'Parameter {parameter}'}
    x,y,w,h = bounds(e)
    assert x>=0 and y>=0 and x+w<=1280 and y+h<=628
    for later in root_entries[root_entries.index(e)+1:]:
        assert not intersects(bounds(e), bounds(later)), f'A later widget covers {name}'
for name, e in children.items():
    x,y,w,h = bounds(e)
    assert x>=0 and y>=0 and w>0 and h>0 and x+w<=1280 and y+h<=628, name

# A native MenuOverlay enumerates the VST's choices. ComboBox has no VST list.
os = children['Oversampling']
osdef = defs[os['componentData']['type']]
replacements = {x['key']: x['value'] for x in page['replacementStrings']}
assert replacements['Parameter 4'] == ['1x', '2x', '4x', '8x']
assert any(a['onAction']=='Mouse Down' and a['handler']=='Show Overlay' and a['additionalData']=='menu overlay' for a in osdef['actions'])
assert any(a['onAction']=='Enter Pressed' and a['handler']=='Show Overlay' for a in osdef['actions'])
assert defs['menu overlay']['componentsData'][0]['componentData']['type']=='MenuOverlay'
assert not any(e['componentData']['type']=='ComboBox' for d in defs.values() for e in d['componentsData'])
assert any(e['componentData']['data'].get('type')=='Value' for e in osdef['componentsData'])
auto = children['Auto Gain']
assert auto['componentData']['type']=='Button'
button = auto['componentData']['data']
assert button['buttonId']==1 and button['numButtonsInGroup']==1 and button['handleName']=='Data'
for key in ('onImage','offImage'):
    assert Image.open(skins/button[key]).size==bounds(auto)[2:]
assert (skins/button['onImage']).read_bytes() != (skins/button['offImage']).read_bytes()

# Knobs have independently animated arcs/needles and the supplied dark metal face.
for name in ('FATNESS','COLOR','GAIN'):
    d = defs[children[name]['componentData']['type']]
    k = d['componentsData'][0]
    assert k['componentData']['type']=='Knob'
    data = k['componentData']['data']
    w,h = bounds(k)[2:]
    sheet = Image.open(skins/data['filmStrip']).convert('RGBA')
    assert sheet.size==(w,h*data['numFrames']) and data['numFrames']==127
    frames = np.asarray(sheet).reshape(127,h,w,4)
    assert frames[:,0,0,3].max()==0, 'Opaque knob square covers the panel'
    yy,xx = np.mgrid[:h,:w]
    radius = np.hypot(xx-w/2,yy-h/2)
    ring = (radius>97)&(radius<117)
    counts = [np.count_nonzero((f[...,0]>210)&(f[...,1]>150)&(f[...,2]<90)&ring) for f in frames[[0,63,126]]]
    assert counts[0]<counts[1]<counts[2], 'LED ring does not track its parameter'
    assert np.median(frames[0,h//2,80:100,:3])<110, 'Dark brushed-metal face is missing'
    points=[]
    for frame in (0,126):
        ys,xs = np.where((frames[frame,:,:,:3]>245).all(axis=2)&(radius<82)&(radius>30))
        assert len(xs)>15, 'White knob pointer missing'
        points.append(xs.mean())
    assert points[0]<w/2<points[1], 'Pointer does not move from minimum to maximum'
    for side in ('focussed','unfocussed'):
        assert d['backgroundData'][side]['colour'].startswith('00')

# The reference has no extra OUTPUT title or fader number scale. Unnumbered
# guide ticks share the OUT meter rows; the readout still shows actual gain.
assert 'Output header' not in children and not (skins/'output-header.png').exists()
output = children['Output']
assert output['componentData']['type']=='Knob'
data = output['componentData']['data']
assert data['knobType']=='FilmStrip' and data.get('dragOrientation','Vertical')=='Vertical'
ox,oy,ow,oh = bounds(output)
sheet = Image.open(skins/data['filmStrip']).convert('RGBA')
assert sheet.size==(ow,oh*127)
frames = np.asarray(sheet).reshape(127,oh,ow,4)
assert frames[...,3].min()==0, 'Output backing hides the artwork'
positions=[]
for frame in (0,126):
    ys,xs = np.where((frames[frame,:,:72,:3]==(255,255,88)).all(axis=2))
    assert len(xs)>20 and xs.min()>0 and xs.max()<ow-1
    assert ys.min()>0 and ys.max()<oh-1
    positions.append(ys.mean())
assert positions[0]>positions[1]
scale = frames[0]
assert not scale[:,95:,3].any(), 'Numbered fader captions returned'
rows = np.flatnonzero((scale[:,85,:3]==(218,190,228)).all(axis=1)&(scale[:,85,3]>0))
groups = np.split(rows,np.where(np.diff(rows)>1)[0]+1)
centres = np.array([g.min() for g in groups if len(g)])
assert len(centres)==8 and np.all(np.diff(centres)==27), 'Fader guide marks are not equally spaced'
assert np.array_equal(centres+oy,np.arange(248,438,27)), 'Fader marks do not align with the OUT meter rows'
# Min/max and unity still use the unchanged -24..+12 dB gain mapping.
for db in (-24,-18,-12,-6,0,6,12):
    frame=round((db+24)/36*126)
    ys,xs=np.where((frames[frame,:,:72,:3]==(255,255,88)).all(axis=2))
    assert abs(ys.mean()-(19+(1-(db+24)/36)*192))<=2
assert binding(children['Output value'])==binding(output)

# Red overlays are conditional on each channel's flag; they retain normal colors below zero.
normal = np.asarray(Image.open(skins/'meter-live.png').convert('RGBA')).reshape(127,226,24,4)
clipped = np.asarray(Image.open(skins/'meter-clip.png').convert('RGBA')).reshape(127,226,24,4)
changed = np.any(normal!=clipped,axis=3)
assert np.count_nonzero(changed)>100
assert np.all(clipped[changed]==(255,35,25,255))
assert np.array_equal(normal[:,34:],clipped[:,34:]), 'Clipping recolors cells below 0 dB'
red_counts=[]
for db in (0,1.5,3,6):
    frame = round((db+60)/66*126)
    red_counts.append(np.count_nonzero((clipped[frame]==(255,35,25,255)).all(axis=2)))
assert red_counts[0]<red_counts[1]<red_counts[2]<red_counts[3], 'Clip height does not distinguish overload magnitude'
assert red_counts[-1]<=5*22*5, 'Too much of the meter turns red'
for parameter in range(7,11):
    live = children[f'live meter {parameter}']
    red = children[f'clip meter {parameter}']
    assert binding(live)==binding(red)=={'Data':f'Parameter {parameter}'}
    assert live['bounds']['acceptsHWFocus']==red['bounds']['acceptsHWFocus']=='No'
    assert bounds(live)==bounds(red) and bounds(live)[2:]==(24,226)
    assert red['bounds']['showWhenDataModelInvalid']=='Hide'
    assert red['bounds']['additionalInvalidatingHandles']==[f'IndexedEnabling/1/2/Parameter {parameter+4}']
    assert root_entries.index(red)>root_entries.index(live)
for name in ('meter scale 31','meter scale 999'):
    assert bounds(children[name])[2:]==Image.open(skins/'meter-scale.png').size==(43,240)

# Mix is a live draggable numeric pill, with no fixed number in its sprite.
mix = defs[children['Mix']['componentData']['type']]
assert mix['componentsData'][0]['componentData']['type']=='Knob'
assert mix['componentsData'][0]['componentData']['data']['dragOrientation']=='Horizontal'
assert mix['componentsData'][1]['componentData']['data']['type']=='Value'
assert Image.open(skins/'mix-live.png').getchannel('A').getextrema()==(0,0)
for name in ('value-box.png','output-value.png','mix-value.png'):
    assert Image.open(skins/name).getchannel('A').getextrema()==(0,0)
qlinks = json.loads((skins/'Q-Links.json').read_text())
mapping = qlinks['Screen Mode Q-Links']['map'][0]
assert mapping['Bank Direction']=='RowTopDown'
assert [mapping['Q-Links'][f'Q-Link {q}'] for q in (13,14,15,16,9,10,11)]==[1,2,3,0,4,5,6]
background = Image.open(skins/'artwork-background.png').convert('RGBA')
assert background.size==(1280,628)
reference = Image.open(root/'artwork-input/freqheads/user-reference.png').convert('RGBA').resize((1280,628),Image.Resampling.LANCZOS)
assert np.array_equal(np.asarray(reference)[:185],np.asarray(background)[:185]), 'Supplied header/brand artwork changed'
# Endpoints for human review: same live value position, no baked slider remnants.
contact = Image.new('RGBA',(300,5*70),'#160c1d')
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',31)
for row,percent in enumerate((0,25,50,75,100)):
    crop=background.crop((950,525,1250,595))
    ImageDraw.Draw(crop).text((192,39),f'{percent}%',font=f,anchor='mm',fill='#ffed00')
    contact.alpha_composite(crop,(0,row*70))
contact.save(root/'mix-regression-preview.png')
print('PASS FreqHeads live controls, 4-choice tap menu, dark-metal animated knobs, meter-aligned unnumbered fader marks, +6 dB peak-only red overlays, Q-Links and original branding')
