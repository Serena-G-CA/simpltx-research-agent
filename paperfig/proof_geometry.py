"""Analytic binary Gaussian halfspace example; not a proof verifier."""
import math
from statistics import NormalDist
from .panels import number, render, text_glyph as text
from ._svg import run_cli


def halfspace_witness(sigma, radius, displacement):
    """For f(z)=A iff z1 <= radius, x=0 and x'=displacement*e1."""
    sigma, radius, displacement = map(number, (sigma, radius, displacement))
    if min(sigma, radius, displacement) <= 0:
        raise ValueError("positive finite sigma, radius and displacement required")
    normal = NormalDist()
    p_a = normal.cdf(radius/sigma)
    q_a = normal.cdf((radius-displacement)/sigma)
    if not .5 < p_a < 1 or (displacement != radius and q_a == .5):
        raise ValueError("probability saturated or comparison numerically unresolved")
    return {"p_a": p_a, "q_a": q_a, "radius": radius,
            "status": "inside" if displacement < radius else
                      "outside" if displacement > radius else "boundary"}


def contour(cx, cy, r, style):
    return {"kind": "curve", "style": style,
            "points": [[cx+r*math.cos(2*math.pi*i/64),
                        cy+r*math.sin(2*math.pi*i/64)] for i in range(65)]}


def panel(pid, title, left, curved, sigma, radius, displacement, scale):
    x, y = 86, 75
    right, top, bottom = 218, 19, 131
    edge = x + radius*scale
    target = x + displacement*scale
    # A continuous, piecewise-linear boundary dominates the halfspace
    # everywhere (extend the end values outside the displayed domain).
    ys = [top, 38, 57, 75, 94, 113, bottom]
    offsets = [6, 17, 9, 19, 13, 4, 6] if curved else [0]*len(ys)
    boundary = [[edge+o, v] for o, v in zip(offsets, ys)]
    if max(p[0] for p in boundary) >= right or target+2*sigma*scale >= right:
        raise ValueError("illustration exceeds fixed plot; select smaller values")
    a = [[10, top]] + boundary + [[10, bottom]]
    b = boundary + [[right, bottom], [right, top]]
    glyphs = [{"kind": "region", "role": role, "rings": [poly]}
              for role, poly in (("input", a), ("warning", b))]
    for center, style in ((x, "solid"), (target, "dashed")):
        glyphs += [contour(center, y, sigma*scale*k, style) for k in (.5, 1, 1.5, 2)]
    glyphs += [{"kind": "vector", "at": [x, y], "to": [target, y]},
               {"kind": "curve", "points": [[x, y], [target, y]], "marks": [0, 1]},
               text(x-9, y+12, "x"), text(target+3, y+12, "x′"),
               text(16, 30, "A"), text(205, 30, "B"),
               text(12, 143, "Solid: at x; dashed: at x′"),
               text(12, 154, "A contains halfspace" if curved else "A is the extremal halfspace")]
    return {"id": pid, "title": title, "at": [left, 4], "size": [228, 168],
            "evidence": "schematic", "glyphs": glyphs}


def specification(sigma=1., radius=1., displacement=1.5):
    result = halfspace_witness(sigma, radius, displacement)
    # A fixed, readable teaching profile in normalized units.
    # It is not a generic coordinate optimizer.
    if not .25 <= radius/sigma <= 2 or not .3 <= displacement/sigma <= 3:
        raise ValueError("normalized example outside supported drawing range")
    scale = 20/sigma
    panels = [panel("general", "a  Admissible nonlinear boundary", 6, True,
                    sigma, radius, displacement, scale),
              panel("extremal", "b  Extremal linear boundary", 246, False,
                    sigma, radius, displacement, scale)]
    status = result["status"]
    conclusion = {"inside": "Inside: g(x′) = A for the halfspace.",
                  "boundary": "At radius: tie; no class guarantee.",
                  "outside": "Outside: g(x′) = B for this witness, not every classifier."}[status]
    panels.append({"id": "claim", "title": "c  Analytic witness (binary Gaussian case)",
                   "at": [6, 177], "size": [468, 66], "evidence": "schematic",
                   "glyphs": [text(6, 24, f"p(A at x) = {result['p_a']:.6f}; p(A at x′) = {result['q_a']:.6f} (halfspace only)."),
                              text(6, 37, conclusion),
                              text(6, 49, "R = σ Φ⁻¹(pA); strict certificate for ‖δ‖₂ < R.")]})
    return {"title": "Matched decision regions and a tightness witness",
            "width": 480, "height": 248, "panels": panels}


def smoothing_figure(**kwargs):
    return render(**specification(**kwargs))


if __name__ == "__main__":
    run_cli(smoothing_figure, "Render binary Gaussian halfspace witness", spec=True)
