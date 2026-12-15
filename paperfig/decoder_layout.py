"""Editable two-stream decoder detail with explicit query and update ownership."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg
from xml.sax.saxutils import escape

BLOCK = (('self', 'token', 'token'), ('cross', 'token', 'image'),
         ('mlp', 'token', None), ('cross', 'image', 'token'))


def operations(repeats=2):
    if type(repeats) is not int or not 1 <= repeats <= 8:
        raise ValueError('repeats must be an integer in 1..8')
    return BLOCK * repeats + (('cross', 'token', 'image'),)


def render(repeats=2):
    operations(repeats)
    p = svg.document(246)
    colors={'token':('#ECE5F1','#765C88'),'image':('#E3ECF5','#496A8A'),'head':('#F8EBD7','#89652F')}
    p.append('<defs>')
    for role,(_,stroke) in colors.items():
        p.append(f'<marker id="{role}" viewBox="0 0 6 6" markerWidth="5" markerHeight="5" refX="5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="{stroke}"/></marker>')
    p.append('</defs>')
    def text(x,y,s,size=9,bold=False):
        p.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{size}" font-weight="{"bold" if bold else "normal"}">{escape(s)}</text>')
    def box(x,y,w,h,s,role):
        fill,stroke=colors[role]
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{fill}" stroke="{stroke}" stroke-width="0.7"/>'); text(x+w/2,y+h/2+3,s)
    def edge(d,role,tip=True):
        marker=f' marker-end="url(#{role})"' if tip else ''
        p.append(f'<path d="{d}" fill="none" stroke="{colors[role][1]}" stroke-width="0.85"{marker}/>')
    text(118,13,'(a) Two-way transformer',11,True); text(361,13,'(b) Mask and quality heads',11,True)
    box(9,22,104,22,'Output + prompt tokens','token'); box(150,22,88,22,'Image embedding','image')
    p.append(f'<rect x="7" y="53" width="235" height="126" fill="none" stroke="#89652F" stroke-width="0.8" stroke-dasharray="3 2" data-repeat="{repeats}"/>')
    text(124,64,f'Repeat ×{repeats}',9,True)
    centers={'token':61,'image':194}; labels=('Token self-attn','Token ← image','Token MLP','Image ← token')
    for i,((kind,q,kv),label) in enumerate(zip(BLOCK,labels)):
        y=70+i*26; x=centers[q]; other='image' if q=='token' else 'token'; z=centers[other]
        start=44 if i==0 else y-8
        edge(f'M{x} {start}V{y-1}',q); edge(f'M{z} {start}V{y+18}',other,False)
        box(x-47,y,94,18,label,q)
        if kind=='cross':
            a=x+48 if q=='token' else x-48; edge(f'M{z} {y-5}V{y+9}H{a}',kv); text((a+z)/2,y+6,'K,V',8)
        p.append(f'<g data-step="{i}" data-op="{kind}" data-query="{q}" data-kv="{kv or ""}" data-update="{q}"/>')
    # Repeat applies to the complete state pair, not to an individual arrow.
    edge('M61 166V190','token'); edge('M194 166V212','image',False)
    box(14,190,94,18,'Final token ← image','token'); edge('M194 185H124V199H109','image'); text(163,196,'K,V',8)
    text(61,221,'Updated tokens',8); text(194,221,'Updated image',8)
    p.append('<path d="M248 20V225" stroke="#D3D5D5" stroke-width="0.7"/>')
    box(256,27,103,22,'Updated tokens','token'); box(375,27,98,22,'Updated image','image')
    edge('M307 49V61H280V73','token'); edge('M307 61H333V126','token')
    text(309,70,'Mask tokens',8); text(307,122,'IoU token',8)
    box(257,74,46,22,'MLP','token'); box(310,127,46,22,'MLP','token'); box(375,74,98,22,'Upsample ×4','image'); edge('M424 49V73','image')
    edge('M280 96V106H369V110','token'); edge('M424 96V119H381','image')
    p.append('<circle cx="369" cy="119" r="10" fill="#F8EBD7" stroke="#89652F" stroke-width="0.8"/>'); text(369,122,'·',15,True)
    box(376,163,96,24,'Mask logits','head'); edge('M369 129V156H424V162','head'); edge('M333 149V163','token'); box(257,164,105,24,'IoU predictions','head')
    text(362,202,'Per-mask dot product',8); text(240,239,'Q stream receives the update; K,V supply context. Residuals and positional encodings omitted.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, repeats=2)

if __name__=='__main__': main()
