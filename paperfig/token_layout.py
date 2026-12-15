"""Editable, index-preserving token geometry for masked reconstruction schematics."""
from functools import partial
if __package__:
    from . import _svg as svg
else:
    import _svg as svg

COLORS = {'visible': ('#E3ECF5','#496A8A'), 'mask': ('#F7F7F5','#676D70'),
          'prediction': ('#E3EDE5','#4A7458')}


def render(rows, cols, visible):
    if type(rows) is not int or type(cols) is not int or not 2 <= rows <= 5 or not 2 <= cols <= 5:
        raise ValueError('rows and cols must be integers in 2..5')
    n = rows * cols
    if not isinstance(visible, list) or not 0 < len(visible) < n or any(type(i) is not int or not 0 <= i < n for i in visible) or len(set(visible)) != len(visible):
        raise ValueError('visible must contain unique valid indices and leave at least one mask')
    visible = sorted(visible)
    # Actual insertion width is 480 pt; all labels >= 8 pt.
    p = svg.document(158, svg.arrow_marker(), marker_first=True)
    label = partial(svg.text, p, weight=None)
    def cell(x, y, s, role, stage, i):
        fill, stroke = COLORS[role]
        dash = ' stroke-dasharray="2 1.5"' if role == 'mask' else ''
        p.append(f'<rect data-stage="{stage}" data-index="{i}" data-role="{role}" x="{x}" y="{y}" width="{s}" height="{s}" fill="{fill}" stroke="{stroke}" stroke-width="0.65"{dash}/>')
        label(x+s/2,y+s/2+3,str(i),8)
    def grid(cx, ids, stage, role_for):
        s = min(13, 68/max(rows,cols)); step = s+1
        x0 = cx-(cols*step-1)/2; y0 = 76-(rows*step-1)/2
        for i in ids:
            cell(x0+(i%cols)*step,y0+(i//cols)*step,s,role_for(i),stage,i)
    def arrow(a,b):
        svg.path(p, f"M{a} 76 H{b}")
    def module(x,w,h,title,detail):
        p.append(f'<rect x="{x}" y="{76-h/2}" width="{w}" height="{h}" rx="3" fill="#F7F7F5" stroke="#676D70" stroke-width="0.8"/>')
        label(x+w/2,73,title,10); label(x+w/2,85,detail,8)
    mask_role = lambda i: 'visible' if i in visible else 'mask'
    grid(42,range(n),'input',mask_role)
    label(42,121,'Masked input'); label(42,133,f'{len(visible)}/{n} visible',8)
    arrow(78,90)
    module(92,58,72,'Encoder','visible only')
    # Visible identities are compacted rather than padded with hidden positions.
    # Bound the illustrated strip length to preserve legibility.
    if len(visible) > 6:
        raise ValueError('at most six visible tokens for this fixed-width profile')
    s = 10; step = 11
    for k,i in enumerate(visible):
        cell(172-s/2,76-(len(visible)*step-1)/2+k*step,s,'visible','encoded',i)
    arrow(150,162); arrow(182,206)
    grid(246,range(n),'restored',mask_role)
    label(246,121,'Restore positions'); label(246,133,'+ learned mask tokens',8)
    arrow(283,300)
    module(302,64,42,'Decoder','lightweight')
    arrow(366,385)
    grid(428,range(n),'output',lambda i:'prediction')
    label(428,121,'Reconstruction')
    label(240,15,'Asymmetric masked reconstruction',11)
    label(240,151,'Indices are illustrative; module sizes are qualitative.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, spec=True)

if __name__ == '__main__':
    main()
