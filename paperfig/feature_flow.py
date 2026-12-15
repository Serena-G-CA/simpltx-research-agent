"""Editable cumulative feature provenance: concat states and new feature groups."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg

PALETTE = [('#E3ECF5','#496A8A'),('#E3EDE5','#4A7458'),('#ECE5F1','#765C88'),('#F8EBD7','#89652F'),('#DDEDEC','#457575'),('#F5E4E2','#A05250')]


def render(layers=4):
    if type(layers) is not int or not 2 <= layers <= 5:
        raise ValueError('layers must be an integer in 2..5; split larger panels')
    dx = 356/layers
    x = [32+i*dx for i in range(layers+1)]
    p = svg.document(172, '<defs>', width=420)
    for i,(_,stroke) in enumerate(PALETTE):
        p.append(f'<marker id="a{i}" viewBox="0 0 6 6" markerWidth="5" markerHeight="5" refX="5.7" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="{stroke}"/></marker>')
    p.append('<marker id="neutral" viewBox="0 0 6 6" markerWidth="5" markerHeight="5" refX="5.7" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#676D70"/></marker></defs>')
    def text(a,b,s,size=9):
        p.append(f'<text x="{a:.2f}" y="{b:.2f}" text-anchor="middle" font-size="{size}">{s}</text>')
    def path(d,role='neutral',attr=''):
        stroke='#676D70' if role=='neutral' else PALETTE[int(role[1:])][1]
        p.append(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="0.8" marker-end="url(#{role})" {attr}/>')
    def sub(i): return chr(8320+i)
    for i,xx in enumerate(x):
        y=55-(i+1)*10/2
        text(xx,16,'C'+sub(i),10)
        for j in range(i+1):
            fill,stroke=PALETTE[j]
            p.append(f'<rect data-state="{i}" data-feature="{j}" x="{xx-17:.2f}" y="{y+j*10:.2f}" width="34" height="10" fill="{fill}" stroke="{stroke}" stroke-width="0.65"/>')
            text(xx,y+j*10+7.6,'x'+sub(j),8)
        if i==layers: continue
        mid=xx+dx/2
        # Same cumulative representation feeds the operator and the next concat.
        path(f'M{xx+17:.2f} 55 H{mid-7:.2f}',attr=f'data-carry="{i}"')
        path(f'M{mid+7:.2f} 55 H{x[i+1]-17:.2f}',attr=f'data-result="{i+1}"')
        p.append(f'<circle data-merge="{i+1}" cx="{mid:.2f}" cy="55" r="7" stroke="#676D70" stroke-width="0.8" fill="white"/>'); text(mid,58,'∥',10)
        bottom=y+(i+1)*10
        path(f'M{xx:.2f} {bottom:.2f} V112 H{mid-15:.2f}',attr=f'data-input="{i+1}"')
        p.append(f'<rect data-layer="{i+1}" x="{mid-15:.2f}" y="102" width="30" height="20" rx="2" fill="#F7F7F5" stroke="#676D70" stroke-width="0.7"/>'); text(mid,115,'H'+sub(i+1),10)
        path(f'M{mid:.2f} 102 V62',f'a{i+1}',f'data-new="{i+1}"'); text(mid+11,91,'x'+sub(i+1),8)
    text(210,141,'C₀ = [x₀],   xⱼ = Hⱼ(Cⱼ₋₁),   Cⱼ = [Cⱼ₋₁, xⱼ]',10)
    text(210,155,'∥: concatenate channels   ·   Each colored strip denotes a feature group.',8)
    text(210,166,'Strip size is schematic, not channel count.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, layers=4)

if __name__=='__main__': main()
