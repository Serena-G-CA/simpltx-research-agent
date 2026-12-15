"""Editable paired conditioning schematic and reusable causal-mask geometry."""
from functools import partial
if __package__:
    from . import _svg as svg
else:
    import _svg as svg


def causal_mask(n):
    """Rows are queries, columns are keys, including an optional prefix token."""
    if type(n) is not int or not 2 <= n <= 6:
        raise ValueError('token count must be an integer in 2..6')
    return [[j <= i for j in range(n)] for i in range(n)]


def render(n=5):
    mask = causal_mask(n)
    p = svg.document(218, svg.arrow_marker(5))
    text, rect, path = (partial(fn, p) for fn in (svg.text, svg.rect, svg.path))
    def box(x,y,w,h,s,fill='#F7F7F5',stroke='#676D70'):
        rect(x,y,w,h,fill,stroke); text(x+w/2,y+h/2+3,s)
    blue=('#E3ECF5','#496A8A'); purple=('#ECE5F1','#765C88'); green=('#E3EDE5','#4A7458')
    text(8,13,'(a) CNN: channel-wise conditioning',11,'start','bold')
    text(248,13,'(b) Transformer: token-wise conditioning',11,'start','bold')
    path('M239 8 V195',False)
    # CNN: same observation and step condition feeds each convolutional stage.
    box(15,23,94,20,'Noisy actions Aᵏ',*green)
    box(133,23,91,20,'Observation O, k',*blue)
    box(133,54,91,22,'Linear → (a, b)',*purple)
    path('M62 43 V54'); box(15,54,94,22,'Temporal Conv1D')
    path('M178 43 V54'); path('M62 76 V87')
    box(15,87,94,22,'a ⊙ x + b',*purple); path('M178 76 V98 H110')
    text(177,111,'per channel',8)
    path('M62 109 V120'); box(15,120,94,22,'Conv1D + FiLM')
    box(133,120,91,22,'Linear → (a′, b′)',*purple)
    path('M133 131 H110'); text(178,153,'stage-specific a, b',8)
    path('M224 33 H230 V131 H225')
    path('M62 142 V153'); text(62,163,'⋮',12); path('M62 167 V177'); box(15,177,94,19,'Predicted noise ε',*green)
    text(173,181,'Condition every',8); text(173,191,'convolution stage',8)
    # Transformer: token k precedes action tokens; observations are separate cross-attention memory.
    text(297,28,'Decoder input',8); text(420,28,'Observation embeddings',8)
    tokenw=16; x0=250
    labels=['k']+[str(i) for i in range(1,n)]
    for i,s in enumerate(labels):
        rect(x0+i*tokenw,34,14,14,*(purple if i==0 else green),attrs=f'data-token="{i}"')
        text(x0+i*tokenw+7,44,s,8)
    for i in range(3):
        rect(393+i*18,34,16,14,*blue); text(401+i*18,44,'o',8)
    cx=x0+(n*tokenw-2)/2
    path(f'M{cx} 48 V53 H298 V59'); box(250,59,96,22,'Causal self-attn')
    path('M346 70 H361',False,True)
    # Matrix legend: allowed keys j <= query i. No observations are in this matrix.
    text(414,65,'Causal mask',9,weight='bold'); text(414,75,'key →',8)
    s=12; mx=414-n*s/2; my=88
    for i,label in enumerate(labels):
        text(mx+i*s+s/2,85,label,8); text(mx-6,my+i*s+9,label,8)
        for j,allowed in enumerate(mask[i]):
            rect(mx+j*s,my+i*s,s-1,s-1,*(green if allowed else ('white','#AEB4B5')),attrs=f'data-query="{i}" data-key="{j}" data-allowed="{str(allowed).lower()}"')
            if not allowed: text(mx+j*s+(s-1)/2,my+i*s+8,'×',8)
    p.append(f'<text x="359" y="{my+n*s/2}" font-size="8" text-anchor="middle" transform="rotate(90 359 {my+n*s/2})">query →</text>')
    path('M298 81 V94'); box(250,94,96,22,'Cross-attention',*blue)
    path('M446 48 V53 H351 V105 H347')
    path('M298 116 V128'); box(250,128,96,22,'Feed-forward')
    path('M298 150 V160'); text(298,169,'⋮',12); path('M298 172 V177'); box(250,177,96,19,'Predicted noise ε',*green)
    text(414,174,'Filled: accessible',8); text(414,186,'×: masked future key',8)
    text(240,210,'One denoising-network call; token counts and layer depth are illustrative.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, tokens=True)

if __name__=='__main__': main()
