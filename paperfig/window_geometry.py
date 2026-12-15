"""Coordinate-preserving, non-cyclic window-partition schematics."""
import argparse
from pathlib import Path


def edges(n, window, shift=0):
    if not all(type(v) is int for v in (n, window, shift)):
        raise ValueError("integer dimensions required")
    if not 4 <= n <= 12 or not 2 <= window <= n // 2 or not 0 <= shift < window:
        raise ValueError("unsupported grid, window or shift")
    return [0] + [i for i in range(1, n) if (i - shift) % window == 0] + [n]


def regions(n, window, shift=0):
    cuts = edges(n, window, shift)
    return [(x, y, xx, yy) for y, yy in zip(cuts, cuts[1:])
            for x, xx in zip(cuts, cuts[1:])]


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".")


def cell_rect(x, y, cell, fill, stroke, group=""):
    return (f'<rect data-cell="{x},{y}"{group} x="{fmt(x*cell)}" y="{fmt(y*cell)}" '
            f'width="{fmt(cell)}" height="{fmt(cell)}" fill="{fill}" stroke="{stroke}" stroke-width=".5"/>')


def render(n=6, window=3, shift=1):
    if shift == 0:
        raise ValueError("comparison requires a nonzero shift")
    before, after = regions(n, window), regions(n, window, shift)
    cell = 144 / n
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="480" height="238" viewBox="0 0 480 238">',
           '<title>Local attention on a fixed spatial lattice</title>',
           '<g font-family="Times New Roman,serif" font-size="15" fill="#263343">']
    for panel, x0, rr in [('regular', 42, before), ('shifted', 294, after)]:
        out.append(f'<g data-panel="{panel}" transform="translate({x0} 42)">')
        for y in range(n):
            for x in range(n):
                fill = "#edf0f2" if (x // window + y // window) % 2 == 0 else "#fafafa"
                out.append(cell_rect(x, y, cell, fill, "#c0c5c9"))
        if panel == 'shifted':
            for k in edges(n, window)[1:-1]:
                p = fmt(k*cell)
                out.append(f'<path d="M{p} 0V144 M0 {p}H144" stroke="#737b85" stroke-width="1" stroke-dasharray="3 3" fill="none"/>')
        for x,y,xx,yy in rr:
            overlaps = sum(x < bx2 and bx < xx and y < by2 and by < yy
                           for bx,by,bx2,by2 in before)
            color = "#9b6038" if panel == 'shifted' and overlaps > 1 else "#41596c"
            out.append(f'<rect data-window="{x},{y},{xx},{yy}" data-prior-regions="{overlaps}" x="{fmt(x*cell)}" y="{fmt(y*cell)}" width="{fmt((xx-x)*cell)}" height="{fmt((yy-y)*cell)}" fill="none" stroke="{color}" stroke-width="1.8"/>')
        out.append('</g>')
    out += ['<text x="114" y="27" text-anchor="middle">Layer l</text>',
            '<text x="366" y="27" text-anchor="middle">Layer l+1</text>',
            '<path d="M208 114H270 M264 109L270 114L264 119" stroke="#41596c" fill="none" stroke-width="1.5"/>',
            '<path d="M42 205H60" stroke="#9b6038" stroke-width="2"/><text x="67" y="210" font-size="13">Crosses prior boundary</text>',
            '<path d="M294 205H312" stroke="#737b85" stroke-dasharray="3 3"/><text x="319" y="210" font-size="13">Prior boundary</text>',
            '<text x="240" y="230" text-anchor="middle" font-size="12">Illustrative grid; no cyclic wraparound or measured attention weights.</text>',
            '</g></svg>']
    return "\n".join(out) + "\n"


def attention_groups(n, size, mode):
    """Return disjoint coordinate groups; size is cells per axis, not stride."""
    edges(n, size)
    if n % size:
        raise ValueError("illustration requires divisible dimensions")
    stride = n // size
    if mode == "block":
        return [[(x,y) for y in range(y0,y1) for x in range(x0,x1)]
                for x0,y0,x1,y1 in regions(n,size)]
    if mode == "grid":
        return [[(x,y) for y in range(oy,n,stride) for x in range(ox,n,stride)]
                for oy in range(stride) for ox in range(stride)]
    raise ValueError("unknown attention mode")


def render_attention(n=6, size=3):
    """Matched lattices showing membership, not weights or full architecture."""
    colors = ("#e2eaf1", "#f4e4cf", "#dce9df", "#e8e0ef")
    cell = 144 / n
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="480" height="238" viewBox="0 0 480 238">',
           '<title>Local and dilated global attention membership</title>',
           '<g font-family="Times New Roman,serif" fill="#263343" font-size="15">']
    for mode,x0 in (("block",42),("grid",294)):
        groups = attention_groups(n,size,mode)
        if len(groups) > len(colors):
            raise ValueError("more than four groups: use a representative schematic")
        ids = {xy:i for i,group in enumerate(groups) for xy in group}
        out.append(f'<g data-panel="{mode}" transform="translate({x0} 42)">')
        for y in range(n):
            for x in range(n):
                i = ids[x,y]
                out.append(cell_rect(x, y, cell, colors[i], "#89929a", f' data-group="{i}"'))
                out.append(f'<text x="{fmt((x+.5)*cell)}" y="{fmt((y+.5)*cell+4)}" font-size="{min(12,144/n*.55):g}" text-anchor="middle">{i+1}</text>')
        out.append('</g>')
    out += ['<text x="114" y="27" text-anchor="middle">Block attention</text>',
            '<text x="366" y="27" text-anchor="middle">Grid attention</text>',
            '<path d="M208 114H270 M264 109L270 114L264 119" stroke="#41596c" fill="none" stroke-width="1.5"/>',
            '<text x="239" y="91" text-anchor="middle" font-size="10">reverse</text>',
            '<text x="239" y="102" text-anchor="middle" font-size="10">partition</text>',
            '<text x="239" y="131" text-anchor="middle" font-size="10">FFN</text>',
            '<text x="239" y="142" text-anchor="middle" font-size="10">repartition</text>',
            '<text x="240" y="205" text-anchor="middle" font-size="12">Same number and color within one panel = attention group.</text>',
            '<text x="240" y="222" text-anchor="middle" font-size="12">Illustrative membership; no weights; group IDs are panel-local.</text>',
            '</g></svg>']
    return "\n".join(out) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--grid", type=int, default=6)
    p.add_argument("--window", type=int, default=3)
    p.add_argument("--shift", type=int, default=1)
    p.add_argument("--compare", choices=("shift", "block-grid"), default="shift")
    a = p.parse_args()
    a.output.write_text(render_attention(a.grid, a.window) if a.compare == "block-grid"
                        else render(a.grid, a.window, a.shift), encoding="utf-8")


if __name__ == "__main__":
    main()
