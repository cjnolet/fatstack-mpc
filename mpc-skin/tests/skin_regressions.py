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

def binding(entry):
    return {m['key']: m['value'] for m in entry['handle remapping']['map']}

assert binding(children['Oversampling']) == {'Data': 'Parameter 4'}
options = defs['os selector']['componentsData']
buttons = [e['componentData']['data'] for e in options if e['componentData']['type'] == 'Button']
labels = [e['componentData']['data']['text'] for e in options if e['componentData']['type'] == 'Label']
assert labels == ['1x', '2x', '4x', '8x']
assert [b['buttonId'] for b in buttons] == [0, 1, 2, 3]
assert all(b['numButtonsInGroup'] == 4 and b['handleName'] == 'Data' for b in buttons)
assert not any(e['componentData']['type'] == 'MenuOverlay' for d in defs.values() for e in d['componentsData'])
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
print(f'PASS all {frames} Mix frames: opaque coverage, padded thumbs, correct bounds; four labelled Oversampling buttons; meter bindings')
