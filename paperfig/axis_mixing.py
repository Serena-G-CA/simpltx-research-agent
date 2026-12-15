"""Axis-aware, shape-preserving two-stage mixing schematic."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg


def render(tokens=4, channels=3):
    if any(type(n) is not int or not 2 <= n <= 5 for n in (tokens, channels)):
        raise ValueError('illustrated axis sizes must be integers in 2..5')
    p = svg.document(144, '<defs><marker id="a" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L8 4L0 8Z" fill="#676D70"/></marker></defs>')
    def text(x,y,s,size=9):
        p.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle">{s}</text>')
    def edge(d, role):
        p.append(f'<path data-flow="{role}" d="{d}" fill="none" stroke="#676D70" stroke-width=".8" marker-end="url(#a)"/>')
    def grid(cx,stage,axis):
        w,h=42/channels,40/tokens
        for i in range(tokens):
            for j in range(channels):
                highlighted = (j==0 if axis=='token' else i==0 if axis=='channel' else False)
                fill,stroke = ('#E3ECF5','#496A8A') if highlighted and axis=='token' else ('#E3EDE5','#4A7458') if highlighted else ('#F7F7F5','#676D70')
                p.append(f'<rect data-stage="{stage}" data-token="{i}" data-channel="{j}" data-selected="{str(highlighted).lower()}" x="{cx-21+j*w:.4f}" y="{53+i*h:.4f}" width="{w:.4f}" height="{h:.4f}" fill="{fill}" stroke="{stroke}" stroke-width=".55"/>')
        text(cx,49,stage+' (S × C)')
    def operator(x, axis, color, stroke, label):
        p.append(f'<rect data-axis="{axis}" x="{x}" y="54" width="91" height="38" rx="2" fill="{color}" stroke="{stroke}" stroke-width=".7"/>')
        text(x+45.5,65,'LN → '+label)
        text(x+45.5,77,'FC · GELU · FC',8)
        text(x+45.5,88,'S → S' if axis=='token' else 'C → C',8)
    grid(35,'X','token'); grid(240,'U','channel'); grid(445,'Y',None)
    operator(71,'token','#E3ECF5','#496A8A','MLP₁')
    operator(276,'channel','#E3EDE5','#4A7458','MLP₂')
    for x,stage in [(185,'token'),(390,'channel')]:
        p.append(f'<circle data-merge="{stage}" cx="{x}" cy="73" r="8" fill="white" stroke="#676D70" stroke-width=".8"/>'); text(x,77,'+',12)
    for d,role in [('M56 73H70','token_input'),('M162 73H176','token_update'),('M193 73H218','token_output'),('M261 73H275','channel_input'),('M367 73H381','channel_update'),('M398 73H423','channel_output'),('M14 53V21H185V64','token_skip'),('M219 53V21H390V64','channel_skip')]:
        edge(d,role)
    text(110,15,'Token mixing'); text(315,15,'Channel mixing')
    text(116.5,105,'One MLP shared across C columns',8)
    text(321.5,105,'One MLP shared across S rows',8)
    text(240,119,'Rows: patches (S)   ·   Columns: channels (C)   ·   LN: over channels',8)
    text(240,132,'Highlighted slices show the mixing axis, not measured values; dropout omitted.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, tokens=4, channels=3)

if __name__=='__main__': main()
