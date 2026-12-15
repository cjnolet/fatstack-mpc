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
assert output_sheet.getchannel('A').getextrema()==(0,255), 'Output must preserve artwork outside its track, marks and thumb'
assert ow>=180 and oh==284, 'Output touch target was not enlarged'
positions=[]
for frame in (0,126):
    pixels=np.asarray(output_sheet.crop((0,frame*oh,ow,(frame+1)*oh)))
    ys,xs=np.where((pixels[...,:3]==(153,139,142)).all(axis=2))
    assert xs.size and xs.min()>0 and xs.max()<ow-1
    assert ys.min()>0 and ys.max()<oh-1
    positions.append(float(ys.mean()))
assert positions[0]>positions[1], 'Output fader must move up as gain increases'
scale=np.asarray(output_sheet.crop((0,0,ow,oh)))
for index,db in enumerate((10,6,0,-6,-12,-18,-24)):
    y=16+42*index
    expected=(255,211,0) if db==0 else (218,204,184)
    label=scale[max(0,y-11):min(oh,y+12),112:ow,:3]
    assert np.count_nonzero((label==expected).all(axis=2))>3, f'Missing Output level tick caption {db} dB'
    frame=round((db+24)/34*126)
    pixels=np.asarray(output_sheet.crop((0,frame*oh,ow,(frame+1)*oh)))
    thumb_y,thumb_x=np.where((pixels[...,:3]==(153,139,142)).all(axis=2))
    assert abs(thumb_y.mean()-y)<=2, f'Output thumb disagrees with {db} dB mark'
# The right end of each tick lies outside the moving thumb at every level.
rows=np.flatnonzero(((scale[:,105,:3]==(255,211,0)).all(axis=1)|(scale[:,105,:3]==(218,204,184)).all(axis=1))&(scale[:,105,3]>0))
groups=np.split(rows,np.where(np.diff(rows)>1)[0]+1)
centres=np.array([g.mean() for g in groups if len(g)])
assert len(centres)==7 and np.all(np.diff(centres)==42), 'Output marks must be exactly equally spaced'
assert bounds(children['Output header'])[1]==133
assert bounds(children['Output value'])[1]+bounds(children['Output value'])[3]==484
assert oy+16==bounds(children['live meter 9'])[1]+7
assert oy+16+6*42==bounds(children['live meter 9'])[1]+bounds(children['live meter 9'])[3]-8
assert output['bounds']['acceptsHWFocus']=='Yes'
assert binding(output)==binding(children['Output value'])=={'Data':'Parameter 0'}
for i in (9,10): assert not intersects(bounds(output),bounds(children[f'live meter {i}']))
for later in root_entries[root_entries.index(output)+1:]:
    assert not intersects(bounds(output),bounds(later)), 'A later widget covers the Output fader'
assert binding(children['Mix']) == {'Data': 'Parameter 6'}
assert bounds(children['Mix'])==(800,530,290,54), 'Mix must keep its existing place'
for name,index in (('FATNESS',1),('COLOR',2),('GAIN',3)):
    group=children[name]
    assert binding(group)=={'Data':f'Parameter {index}'}
    assert not intersects(bounds(group),bounds(output)), 'A knob group overlaps the enlarged Output touch target'
    image=defs['main '+name]['componentsData'][0]
    assert bounds(image)[2:]==(236,236)
    sheet_image=Image.open(skins/image['componentData']['data']['filmStrip']).convert('RGBA')
    assert sheet_image.size==(236,236*127)
    pixels=np.asarray(sheet_image).reshape(127,236,236,4)
    yy,xx=np.mgrid[:236,:236];radius=np.sqrt((xx-118)**2+(yy-118)**2)*264/236
    assert pixels[...,3][:,radius>99].max()==0, 'A ring/backplate remains outside a knob face'
    assert np.median(pixels[0,118,65:100,:3])>100, 'Approved silver knob reverted to a dark face'
    for side in ('focussed','unfocussed'):
        assert defs['main '+name]['backgroundData'][side]['colour'].startswith('00'), 'Knob container covers artwork'
assert 'Control background' not in children, 'An opaque control panel must not cover the artwork'
for name in ('value-box.png','output-value.png'):
    assert Image.open(skins/name).convert('RGBA').getchannel('A').getextrema()==(0,0), 'A readout background hides the artwork'
for name in ('value box','output value'):
    for side in ('focussed','unfocussed'):
        assert defs[name]['backgroundData'][side]['colour'].startswith('00'), 'A component background hides the artwork'
header=np.asarray(Image.open(skins/'output-header.png').convert('RGBA'))
assert header[0,0,3]==0 and not np.any((header[...,:3]==0).all(axis=2)&(header[...,3]>0)), 'OUTPUT title has black backing/shadow'
for i in range(7, 11):
    e = children[f'live meter {i}']
    assert binding(e) == {'Data': f'Parameter {i}'}
    assert e['bounds']['acceptsHWFocus'] == 'No'
    red=children[f'clip meter {i}']
    assert binding(red)==binding(e) and bounds(red)==bounds(e)
    assert red['bounds']['version']==2 and red['bounds']['showWhenDataModelInvalid']=='Hide'
    assert red['bounds']['additionalInvalidatingHandles']==[f'IndexedEnabling/1/2/Parameter {i+4}']
    assert red['bounds']['acceptsHWFocus']=='No'
    assert root_entries.index(red)>root_entries.index(e)
    red_sheet=Image.open(skins/'meter-clip.png').convert('RGBA')
    normal_sheet=Image.open(skins/'meter-live.png').convert('RGBA')
    assert red_sheet.size==normal_sheet.size==(20,267*127)
    normal=np.asarray(normal_sheet);clipped=np.asarray(red_sheet)
    changed=np.any(normal!=clipped,axis=2)
    assert np.all(clipped[changed]==(255,35,25,255)), 'Clip overlay changes more than lit bar colors'
    assert np.count_nonzero(changed)>100, 'No red clipping bars'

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
background_name=page['tabs'][0]['componentDefinition']['backgroundData']['unfocussed']['image']
background = Image.open(skins/background_name).convert('RGBA')
assert background.size==(1280,628)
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
print(f'PASS required handles; {frames} Mix frames; direct buttons; larger Output target aligned to OUT meter; seven marks exactly 42px apart; transparent knob/fader backgrounds')
