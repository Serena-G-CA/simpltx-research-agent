"""Matched conditional energy/score fields; synthetic, not fitted policy data."""
import math
from . import _svg as svg
from .policy_geometry import energy, score, mode_squared

GRID = 25
SIZE = 112
PALE = (239, 245, 250)
DARK = (28, 78, 126)


def color(value):
    t = min(1, max(0, value / 10))
    return '#%02x%02x%02x' % tuple(round(a + t * (b - a)) for a, b in zip(PALE, DARK))


def render():
    p = svg.document(178, '<defs><marker id="score" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="4" markerHeight="4" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#496A8A"/></marker></defs>')

    def label(x, y, value, size=9):
        svg.text(p, x, y, value, size)

    def plot(x, title, kind):
        y = 22
        def xy(o, a):
            return x + SIZE*(o+1)/2, y + SIZE*(1-a)/2
        label(x+SIZE/2, 13, title, 11)
        svg.rect(p, x, y, SIZE, SIZE, 'white', '#676D70', radius=0)
        if kind == 'energy':
            step = SIZE / GRID
            for i in range(GRID):
                o = -1 + (2*i+1)/GRID
                for j in range(GRID):
                    a = 1 - (2*j+1)/GRID
                    p.append(f'<rect x="{x+i*step:.4f}" y="{y+j*step:.4f}" width="{step+.01:.4f}" height="{step+.01:.4f}" fill="{color(energy(a,o))}"/>')
        else:
            for i in range(9):
                o = -0.9 + i*0.225
                for j in range(10):
                    a = -0.9 + j*0.2
                    s = score(a,o)
                    if abs(s) < 1e-9:
                        continue
                    u,v = xy(o,a)
                    length = 1.4 + 3.6*min(1,abs(s)/20)
                    end = v-math.copysign(length,s)
                    p.append(f'<path data-o="{o:.4f}" data-a="{a:.4f}" data-score="{s:.8f}" d="M{u:.4f} {v:.4f} V{end:.4f}" fill="none" stroke="#496A8A" stroke-width="0.75" marker-end="url(#score)"/>')
        for sign in (-1,1):
            points = [xy(o,sign*math.sqrt(mode_squared(o))) for o in (-1+2*k/80 for k in range(81))]
            d = 'M' + ' L'.join(f'{u:.3f} {v:.3f}' for u,v in points)
            svg.path(p,d,False,width=1.15,color='#25282B')
        for t in (-1,0,1):
            u,v = xy(t,t)
            label(u,145,str(t),8)
            svg.text(p,x-4,v+3,str(t),8,anchor='end')
        label(x+SIZE/2,157,'Observation o',8)
        svg.text(p,x-18,y+SIZE/2,'a',9)

    label(72,13,'Explicit representations',11)
    for y, name in ((39,'Scalar regression'),(80,'Gaussian mixture'),(121,'Categorical')):
        label(72,y-9,name,9)
        svg.path(p,f'M25 {y+13} H119',False,width=.6)
    svg.path(p,'M72 52 V34',False,width=1.6,color='#496A8A')
    points = [(x, 93-17*sum(math.exp(-((x-c)/10)**2) for c in (49,95))) for x in range(25,120)]
    svg.path(p,'M'+' L'.join(f'{u} {v:.2f}' for u,v in points),False,color='#496A8A')
    for i,h in enumerate((3,12,20,7,4,15,10)):
        svg.rect(p,30+12*i,134-h,8,h,'#A9C4DB','#496A8A',radius=0)
    plot(185,'Implicit: energy','energy')
    plot(350,'Diffusion: action score','score')
    label(241,166,'Energy: light = low, dark = high (clipped at 10)',8)
    label(406,166,'Arrow length: scaled, clipped',8)
    label(240,175,'Synthetic conditional example; curves mark energy minima, not trajectories.',8)
    return svg.finish(p)


if __name__ == '__main__':
    svg.run_cli(render, __doc__)
