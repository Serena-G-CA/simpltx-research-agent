"""Channel recalibration schematic with stable indexed slice and vector glyphs."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg

COLORS = (('#E3ECF5','#496A8A'),('#ECE5F1','#765C88'),('#E3EDE5','#4A7458'),('#F8EBD7','#89652F'),('#DDEDEC','#457575'))


def render(channels=4):
    if type(channels) is not int or not 2 <= channels <= 5:
        raise ValueError('illustrated channel count must be an integer in 2..5')
    p = svg.document(178, '<defs><marker id="a" viewBox="0 0 6 6" markerWidth="5" markerHeight="5" refX="5.5" refY="3" orient="auto"><path d="M0 0L6 3L0 6Z" fill="#676D70"/></marker></defs>', width=420, font_size=10)
    def text(x,y,s,size=10):
        p.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="middle" font-size="{size}">{s}</text>')
    def arrow(d, stage):
        p.append(f'<path data-flow="{stage}" d="{d}" fill="none" stroke="#676D70" stroke-width=".8" marker-end="url(#a)"/>')
    def tensor(x,y,stage):
        w=44/channels
        for i in range(channels):
            xx=x+i*w; fill,stroke=COLORS[i]
            p.append(f'<path d="M{xx:.2f} {y}l12 -12h{w:.2f}l-12 12Z" fill="{fill}" stroke="{stroke}" stroke-width=".65"/>')
            p.append(f'<rect data-stage="{stage}" data-channel="{i+1}" x="{xx:.2f}" y="{y}" width="{w:.2f}" height="34" fill="{fill}" stroke="{stroke}" stroke-width=".65"/>')
            text(xx+w/2,y+20,str(i+1),8)
        p.append(f'<path d="M{x+44} {y}l12 -12v34l-12 12Z" fill="{COLORS[channels-1][0]}" stroke="{COLORS[channels-1][1]}" stroke-width=".65"/>')
    def vector(x,y,stage):
        w=60/channels
        for i in range(channels):
            fill,stroke=COLORS[i]; xx=x+i*w
            p.append(f'<rect data-stage="{stage}" data-channel="{i+1}" x="{xx:.2f}" y="{y}" width="{w:.2f}" height="13" fill="{fill}" stroke="{stroke}" stroke-width=".65"/>')
            text(xx+w/2,y+9,str(i+1),8)
    # Input X is a different representation: no assumption about channel identity.
    p.append('<path d="M12 98l12 -12h34l-12 12v34H12ZM46 98l12 -12v34l-12 12" fill="#F7F7F5" stroke="#676D70" stroke-width=".7"/>')
    text(35,80,'X'); text(35,144,'H′×W′×C′',9)
    tensor(89,98,'feature'); text(111,80,'U'); text(111,144,'H×W×C',9)
    tensor(350,98,'output'); text(372,80,'X̃'); text(372,144,'H×W×C',9)
    arrow('M58 115H89','transform'); text(74,108,'Fₜᵣ',9)
    vector(167,28,'descriptor'); text(197,20,'z',10); text(197,52,'1×1×C',9)
    vector(261,28,'weight'); text(291,20,'s',10); text(291,52,'1×1×C',9)
    arrow('M145 93L167 35','squeeze'); text(134,58,'GAP',9)
    arrow('M227 34.5H261','excite'); text(244,23,'Fₑₓ',9)
    arrow('M145 115H323','feature_to_scale')
    arrow('M321 34.5H332V106','weight_to_scale')
    p.append('<circle data-op="channel_multiply" cx="332" cy="115" r="9" fill="white" stroke="#676D70" stroke-width=".8"/>'); text(332,119,'×',12)
    arrow('M341 115H350','scaled_output'); text(304,134,'Channel scale',9)
    text(244,65,'Fₑₓ(z) = σ(W₂ ReLU(W₁z))',10)
    text(210,159,'z from spatial means; each output slice is multiplied by its own weight.',8)
    text(210,171,'Colors and indices identify channels; glyphs do not encode measured magnitudes.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, channels=4)

if __name__=='__main__': main()
