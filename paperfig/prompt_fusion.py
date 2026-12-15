"""Editable promptable segmentation schematic with explicit input provenance."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg
from xml.sax.saxutils import escape


def render(candidates=3):
    if type(candidates) is not int or not 1 <= candidates <= 4:
        raise ValueError('candidates must be an integer in 1..4')
    p = svg.document(212, '<defs><marker id="tip" markerWidth="6" markerHeight="6" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#676D70"/></marker></defs>')
    def text(x,y,s,size=9,bold=False):
        p.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>')
    def box(x,y,w,h,s,role='neutral',ident=''):
        fill,stroke={'neutral':('#F7F7F5','#676D70'),'image':('#E3ECF5','#496A8A'),'prompt':('#ECE5F1','#765C88'),'decoder':('#F8EBD7','#89652F'),'output':('#E3EDE5','#4A7458')}[role]
        p.append(f'<rect id="{ident}" data-role="{role}" x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="0.7"/>')
        text(x+w/2,y+h/2+3,s)
    def edge(source,target,d,color='#676D70'):
        p.append(f'<path data-source="{source}" data-target="{target}" d="{d}" stroke="{color}" stroke-width="0.8" fill="none" marker-end="url(#tip)"/>')
    text(111,13,'Image path (cached)',11,True); text(337,13,'Prompt-conditioned decoding',11,True)
    box(10,34,60,26,'Image','image','image'); box(82,26,72,42,'Image encoder','image','encoder')
    edge('image','encoder','M70 47H81','#496A8A'); box(166,34,46,26,'Cache','image','cache'); edge('encoder','cache','M154 47H165','#496A8A')
    text(189,25,'Embedding',8); text(189,74,'reuse',8)
    text(80,96,'Prompt paths (per prompt)',9,True); box(10,106,60,24,'Mask','prompt','mask'); box(82,106,72,24,'Mask conv','prompt','conv'); edge('mask','conv','M70 118H81','#765C88')
    box(10,152,60,24,'Point / box' ,'prompt','sparse'); box(82,152,88,24,'Prompt encoder','prompt','prompt'); edge('sparse','prompt','M70 164H81','#765C88'); text(40,187,'or text*',8)
    # Dense mask is added to image embedding; sparse prompts enter decoder separately.
    p.append('<circle id="add" cx="240" cy="47" r="8" fill="white" stroke="#676D70" stroke-width="0.8"/>'); text(240,50,'+',11)
    edge('cache','add','M212 47H231','#496A8A'); edge('conv','add','M154 118H240V56','#765C88')
    box(272,77,83,66,'Mask decoder','decoder','decoder'); edge('add','decoder','M248 47H313V76'); edge('prompt','decoder','M170 164H313V144','#765C88')
    text(270,155,'Sparse tokens',8); text(273,37,'Dense sum',8)
    # Synthetic mask glyphs, not model outputs. Each candidate has a matching score.
    shapes=['M0 11Q6 0 17 4Q26 9 20 20Q10 25 0 11Z','M5 8Q13 1 21 9L18 18L8 19Z','M8 10Q13 5 19 11L15 17Z','M3 13Q11 2 19 7L22 19L7 21Z']
    p.append('<path d="M355 110H374" stroke="#676D70" stroke-width="0.8" fill="none"/>')
    for i in range(candidates):
        y=35+i*39
        p.append(f'<rect id="mask{i}" data-candidate="{i}" x="394" y="{y}" width="28" height="28" fill="#F7F7F5" stroke="#676D70" stroke-width="0.7"/>')
        p.append(f'<path d="{shapes[i]}" transform="translate(397 {y+2})" fill="#E3EDE5" stroke="#4A7458" stroke-width="0.7"/>')
        edge('decoder',f'mask{i}',f'M374 110V{y+14}H393'); text(449,y+17,f'score {i+1}',8)
    text(420,25,'Candidate masks',9,True); text(240,204,'*Text: exploratory prompt mode. Masks and score labels are schematic.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, candidates=3)

if __name__=='__main__': main()
