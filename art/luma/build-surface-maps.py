"""Make seamless color, tangent-space normal, and roughness tiles for LUMA."""

from json import loads
from pathlib import Path
from struct import pack
from zlib import compress, crc32

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'public' / 'luma-materials'
CATALOG = ROOT / 'src' / 'shared' / 'luma-surface-materials.json'
RESOLUTION = 512
V, U = np.mgrid[0:RESOLUTION, 0:RESOLUTION] / RESOLUTION
TAU = 2*np.pi


def noise(random, columns, rows):
    grid = random.uniform(-1,1,(rows,columns))
    ix = U*columns
    iy = V*rows
    x,y = ix.astype(int),iy.astype(int)
    fx,fy = ix-x,iy-y
    fx = fx*fx*(3-2*fx)
    fy = fy*fy*(3-2*fy)
    a = grid[y,x]*(1-fx) + grid[y,(x+1)%columns]*fx
    b = grid[(y+1)%rows,x]*(1-fx) + grid[(y+1)%rows,(x+1)%columns]*fx
    return a*(1-fy)+b*fy


def ash_timber(random):
    grain_offset = .018*noise(random,8,4) + .008*noise(random,15,7)
    knot_depth = np.zeros_like(U)
    for x0,y0,radius in ((.266,.36,.18),(.701,.78,.13)):
        x = (U-x0+.5)%1-.5
        y = (V-y0+.5)%1-.5
        knot = np.exp(-((x/radius)**2+(y/(radius*.79))**2)*2.14)
        grain_offset += x*knot*.63
        knot_depth += knot**2.8
    grain = U + grain_offset
    rings = (.5+.5*np.cos(grain*18*TAU))**7
    narrow = (.5+.5*np.cos(grain*67*TAU + 1.2*noise(random,83,15)))**6
    pores = np.maximum(noise(random,181,47),0)**2
    wash = noise(random,5,3)
    height = .015*wash - .039*rings - .028*narrow - .028*knot_depth - .033*pores
    shade = .92 + .055*wash - .22*rings - .15*narrow - .20*knot_depth - .12*pores
    return shade,height,.51 + .12*rings + .075*pores + .075*knot_depth


def limestone(random):
    broad = noise(random,8,8)*.57 + noise(random,20,15)*.43
    fleck = noise(random,91,89)*.47 + noise(random,154,142)*.53
    pits = np.maximum(noise(random,106,121),0)**4
    mineral = (.5+.5*np.sin(U*3*TAU+V*2*TAU + broad*3.1))**5
    height = broad*.018 + fleck*.024 - .077*pits
    shade = .907 + .072*broad + .049*fleck - .30*pits - .034*mineral
    return shade,height,.76 + .065*broad + .13*pits + .032*mineral


def porcelain(random):
    orange_peel = noise(random,91,93)*.55 + noise(random,139,143)*.45
    kiln = noise(random,12,10)*.57 + noise(random,27,25)*.43
    pinholes = np.maximum(0,noise(random,130,127))**10
    height = orange_peel*.013 + kiln*.008 - .042*pinholes
    shade = .97 + .029*kiln + .019*orange_peel - .13*pinholes
    return shade,height,.31 + .053*kiln + .08*pinholes


def alder_bark(random):
    drift = .034*noise(random,7,3) + .015*noise(random,19,11)
    fiber = noise(random,55,11)*.46 + noise(random,117,25)*.21
    fissures = (.5+.5*np.sin((U+drift)*18*TAU + noise(random,25,12)*1.82))**7
    splits = np.maximum(0, noise(random,36,13) + fiber - .24)**1.7
    lenticels = np.maximum(0, noise(random,36,105)*.52 + noise(random,59,137)*.48 - .32)**1.25
    lichen = np.maximum(0, noise(random,17,25)*.64 + noise(random,88,122)*.36)**1.9
    fine = noise(random,161,197)
    shade = .79 + .11*fiber + .095*lichen + .025*fine - .20*fissures - .15*splits - .12*lenticels
    height = .035*fiber + .018*fine - .094*fissures - .075*splits - .016*lenticels + .028*lichen
    return shade,height,.79 + .11*splits + .078*fissures - .07*lichen


def brushed_metal(random):
    brushed = noise(random,174,11)*.58 + noise(random,230,25)*.42
    wide = noise(random,35,5)
    tool_marks = np.maximum(0,noise(random,130,9)-.32)**2
    height = .008*brushed + .004*wide - .023*tool_marks
    shade = .942 + .072*brushed + .019*wide - .12*tool_marks
    return shade,height,.35 + .11*brushed + .038*wide + .11*tool_marks


def rgb(values):
    return np.repeat(values[:,:,None],3,axis=2)


def tangent_normal(height):
    dx = (np.roll(height,-1,axis=1)-np.roll(height,1,axis=1))*9.3
    dy = (np.roll(height,1,axis=0)-np.roll(height,-1,axis=0))*9.3
    normal = np.stack((-dx,-dy,np.ones_like(dx)),axis=2)
    normal /= np.linalg.norm(normal,axis=2,keepdims=True)
    return normal*.5+.5


def encode_color(linear):
    linear = np.clip(linear,0,1)
    return np.where(linear<=.0031308,12.92*linear,1.055*linear**(1/2.4)-.055)


def save_png(path, values):
    pixels = np.round(np.clip(values,0,1)*255).astype('uint8')
    def chunk(name, data):
        return pack('!I',len(data)) + name + data + pack('!I',crc32(name+data))
    scan = b''.join(b'\0'+row.tobytes() for row in pixels)
    size = pack('!2I5B',RESOLUTION,RESOLUTION,8,2,0,0,0)
    path.write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',size)+chunk(b'IDAT',compress(scan,9))+chunk(b'IEND',b''))


if __name__ == '__main__':
    maps = {'ash-timber': ash_timber, 'limestone': limestone, 'porcelain': porcelain, 'alder-bark': alder_bark,
            'brushed-metal': brushed_metal}
    assert maps.keys() == loads(CATALOG.read_text()).keys()
    OUT.mkdir(parents=True, exist_ok=True)
    for seed,(name,author) in enumerate(maps.items(),303):
        color,height,roughness = author(np.random.default_rng(seed))
        save_png(OUT/(name+'-color.png'),rgb(encode_color(color)))
        save_png(OUT/(name+'-normal.png'),tangent_normal(height))
        save_png(OUT/(name+'-roughness.png'),rgb(roughness))
