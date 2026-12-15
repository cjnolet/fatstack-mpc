"""Check real asset coverage and MPC button bindings; render Mix endpoints."""
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[1]
skins = root / 'plugins/Fatstack/skins'
page = json.loads((skins / 'TUI.json').read_text())['pageData']
defs = {d['key']: d['value'] for d in page['componentDefinitions']['localComponentDefinitions']}
children = {e['componentData']['name']: e for e in page['tabs'][0]['componentDefinition']['componentsData']}

def check_custom_data(node):
    if isinstance(node,dict):
        component=node.get('componentData',{})
        if component.get('type') in defs:
            assert component.get('data',{}).get('version')==1
            assert component['data'].get('handleName')=='Data', 'Custom component is missing its required Data handle'
        for value in node.values():check_custom_data(value)
    elif isinstance(node,list):
        for value in node:check_custom_data(value)
check_custom_data(page)
try:
    check_custom_data({'componentData':{'type':'main FATNESS','data':{'version':1}}})
except AssertionError:
    pass
else:
    raise AssertionError('The blank-screen regression guard accepted a missing custom-component handle')

def binding(entry):
    return {m['key']: m['value'] for m in entry['handle remapping']['map']}

options = [children['Oversampling '+choice] for choice in ('1x','2x','4x','8x')]
buttons = [e['componentData']['data'] for e in options]
assert [b['buttonId'] for b in buttons] == [0, 1, 2, 3]
assert all(b['numButtonsInGroup'] == 4 and b['handleName'] == 'Data' for b in buttons)
root_entries = page['tabs'][0]['componentDefinition']['componentsData']
def bounds(entry): return tuple(map(int, entry['bounds']['bounds'].split()))
def intersects(a,b):
    x,y,w,h = a; xx,yy,ww,hh = b
    return x < xx+ww and xx < x+w and y < yy+hh and yy < y+h
for option in options:
    assert option['componentData']['type'] == 'Button'
    assert option['bounds']['acceptsHWFocus'] == 'Yes'
    assert binding(option) == {'Data': 'Parameter 4'}
    for later in root_entries[root_entries.index(option)+1:]:
        assert not intersects(bounds(option),bounds(later)), 'A later widget covers an Oversampling touch target'
    for key in ('onImage','offImage'):
        image=Image.open(skins/option['componentData']['data'][key]).convert('RGBA')
        assert image.size == bounds(option)[2:]
        assert np.count_nonzero((np.asarray(image)[...,:3] == (255,255,255)).all(axis=2)) > 20, 'Missing baked button caption'
assert not any(e['componentData']['type'] == 'MenuOverlay' for d in defs.values() for e in d['componentsData'])
output=children['Output']
assert output['componentData']['type']=='Knob'
assert output['componentData']['data']['knobType']=='FilmStrip'
assert output['componentData']['data'].get('dragOrientation','Vertical')=='Vertical'
output_sheet=Image.open(skins/output['componentData']['data']['filmStrip']).convert('RGBA')
ox,oy,ow,oh=bounds(output)
assert output_sheet.size==(ow,oh*output['componentData']['data']['numFrames'])
assert output_sheet.getchannel('A').getextrema()==(255,255)
positions=[]
for frame in (0,126):
    pixels=np.asarray(output_sheet.crop((0,frame*oh,ow,(frame+1)*oh)))
    ys,xs=np.where((pixels[...,:3]==(153,139,142)).all(axis=2))
    assert xs.size and xs.min()>0 and xs.max()<ow-1
    assert ys.min()>0 and ys.max()<oh-1
    positions.append(float(ys.mean()))
assert positions[0]>positions[1], 'Output fader must move up as gain increases'
scale=np.asarray(output_sheet.crop((0,0,ow,oh)))
for db in (10,6,0,-6,-12,-18,-24):
    y=round(12+(1-(db+24)/34)*(267-24))
    expected=(255,211,0) if db==0 else (218,204,184)
    label=scale[max(0,y-7):min(oh,y+8),2:28,:3]
    assert np.count_nonzero((label==expected).all(axis=2))>3, f'Missing Output level tick caption {db} dB'
assert output['bounds']['acceptsHWFocus']=='Yes'
assert binding(output)==binding(children['Output value'])=={'Data':'Parameter 0'}
for i in (9,10): assert not intersects(bounds(output),bounds(children[f'live meter {i}']))
for later in root_entries[root_entries.index(output)+1:]:
    assert not intersects(bounds(output),bounds(later)), 'A later widget covers the Output fader'
assert binding(children['Mix']) == {'Data': 'Parameter 6'}
for i in range(7, 11):
    e = children[f'live meter {i}']
    assert binding(e) == {'Data': f'Parameter {i}'}
    assert e['bounds']['acceptsHWFocus'] == 'No'

sheet = Image.open(skins / 'mix-live.png').convert('RGBA')
knob = defs['mix control']['componentsData'][0]
frames = knob['componentData']['data']['numFrames']
_, _, width, height = map(int, knob['bounds']['bounds'].split())
assert sheet.size == (width, height * frames)
assert np.asarray(sheet)[..., 3].min() == 255, 'Baked artwork can show through the live slider'
assert Image.open(skins / 'mix-value.png').getchannel('A').getextrema() == (255, 255)
for n in range(frames):
    frame = np.asarray(sheet.crop((0, n * height, width, (n + 1) * height)))
    ys, xs = np.where((frame[..., :3] == (185, 171, 176)).all(axis=2))
    assert xs.size and xs.min() > 0 and xs.max() < width - 1, 'Thumb clips at an endpoint'
    assert ys.min() > 0 and ys.max() < height - 1

font = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 24)
background = Image.open(skins / 'approved-content.png').convert('RGBA')
contact = Image.new('RGBA', (570, 5 * 85), '#1c1820')
for row, percent in enumerate((0, 25, 50, 75, 100)):
    preview = background.copy()
    index = round(percent * (frames - 1) / 100)
    preview.alpha_composite(sheet.crop((0, index * height, width, (index + 1) * height)), (800, 530))
    preview.alpha_composite(Image.open(skins / 'mix-value.png'), (1096, 530))
    ImageDraw.Draw(preview).text((1162, 557), f'{percent} %', font=font, anchor='mm', fill='white')
    contact.alpha_composite(preview.crop((720, 521, 1235, 590)), (50, row * 85 + 8))
    ImageDraw.Draw(contact).text((6, row * 85 + 30), str(percent), font=font, fill='white')
contact.save(root / 'mix-regression-preview.png')
print(f'PASS custom-component required handles; {frames} Mix frames; direct Oversampling buttons; opaque Output film-strip fader bounds/orientation and parameter-0 readout')
