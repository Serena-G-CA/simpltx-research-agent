"""Conservative source typography lint for simple editable SVG diagrams."""
import math
import re
from xml.etree import ElementTree as ET

FONT = "Times New Roman"
FALLBACKS = {"times new roman", "times", "liberation serif", "serif", "nimbus roman"}
SVG = "{http://www.w3.org/2000/svg}"
NUM = r"(?:\d+(?:\.\d*)?|\.\d+)"

def length_pt(value):
    m = re.fullmatch(f"({NUM})(pt|px|in|mm|cm)?", value or "")
    if not m:
        raise ValueError(f"unsupported SVG length: {value!r}")
    return float(m[1]) * {None:.75,"px":.75,"pt":1,"in":72,"mm":72/25.4,"cm":72/2.54}[m[2]]

def check_svg(path, insertion_width=None, minimum_pt=8, font=FONT, maximum_pt=None):
    allowed = FALLBACKS if font == FONT else {font.lower(), "helvetica", "liberation sans", "sans-serif"}
    root = ET.parse(path).getroot()
    width = length_pt(root.get("width"))
    if insertion_width is None:
        insertion_width = width
    if not all(math.isfinite(x) and x > 0 for x in (width,insertion_width,minimum_pt)):
        raise ValueError("width and minimum size must be positive and finite")
    view = root.get("viewBox")
    parts = list(map(float, view.replace(",", " ").split())) if view else None
    if parts and (len(parts)!=4 or not all(math.isfinite(x) for x in parts) or min(parts[2:])<=0):
        raise ValueError("invalid viewBox")
    scale = insertion_width / (parts[2] if parts else width/.75)
    errors, warnings, sizes, families = [], [], [], set()
    if parts and root.get("height") and not math.isclose(width/parts[2], length_pt(root.get("height"))/parts[3], rel_tol=.005):
        warnings.append("viewport and viewBox aspect ratios differ")
    count=0
    size_deficit = 0.0
    def walk(el,family=None,size=None):
        nonlocal count, size_deficit
        tag=el.tag
        if tag==SVG+"style" or (el.get("class") and tag in (SVG+"text",SVG+"tspan")):
            warnings.append("CSS requires manual review")
        if (tag==SVG+"svg" and el is not root) or tag in (SVG+"use",SVG+"foreignObject"):
            warnings.append("nested or indirect content requires review")
        transform=el.get("transform","")
        rem=re.sub(r"(?:translate|rotate)\([^)]*\)","",transform)
        rem=re.sub(r"scale\(\s*1(?:\.0+)?(?:[\s,]+1(?:\.0+)?)?\s*\)","",rem)
        if rem.strip():
            warnings.append(f"unsupported transform: {transform}")
        style=dict((k.strip(),v.strip()) for p in el.get("style","").split(";") if ":" in p for k,v in [p.split(":",1)])
        family=style.get("font-family",el.get("font-family",family))
        size=style.get("font-size",el.get("font-size",size))
        if tag in (SVG+"text",SVG+"tspan") and (el.text or "").strip():
            count+=1
            label=el.text.strip()[:80]
            names=[n.strip().strip("'\"").lower() for n in (family or "").split(",")]
            families.add(family or "(unset)")
            if names[0]!=font.lower() or any(n not in allowed for n in names):
                errors.append(f"{label}: expected {font} first and compatible fallbacks, got {family!r}")
            m=re.fullmatch(f"({NUM})(px|pt)?",size or "")
            if not m:
                errors.append(f"{label}: unsupported or missing font-size {size!r}")
            else:
                pt=float(m[1])*(4/3 if m[2]=="pt" else 1)*scale
                sizes.append(pt)
                if pt+.02<minimum_pt:
                    size_deficit += minimum_pt - pt
                    errors.append(f"{label}: effective size {pt:.2f} pt below {minimum_pt:g} pt")
                if maximum_pt is not None and pt-.02>maximum_pt:
                    size_deficit += pt - maximum_pt
                    errors.append(f"{label}: effective size {pt:.2f} pt above {maximum_pt:g} pt")
        for child in el:
            walk(child,family,size)
            if tag in (SVG+"text",SVG+"tspan") and (child.tail or "").strip():
                warnings.append("mixed text tails require review")
    walk(root)
    if not count:
        errors.append("no editable text found")
    if len({round(x,2) for x in sizes})>3:
        warnings.append("more than three effective sizes")
    return {"text_runs":count,"requested_families":sorted(families),
            "source_width_pt":width, "insertion_width_pt":round(insertion_width,3),
            "minimum_effective_pt":round(min(sizes),3) if sizes else None,
            "size_violation_pt":round(size_deficit,3),
            "errors":errors,"warnings":sorted(set(warnings)),
            "manual_review_required":True,
            "scope":"Source declarations and simple uniform geometry; not installed fonts, glyph embedding, overlap or clipping."}
