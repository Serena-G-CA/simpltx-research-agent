"""Index-aligned receding-horizon schematic; inference iterations are not time steps."""
if __package__:
    from . import _svg as svg
else:
    import _svg as svg


def render(observation, prediction, execution):
    values = (observation, prediction, execution)
    if any(type(v) is not int for v in values) or not (1 <= observation <= 6 and 1 <= execution <= prediction <= 10):
        raise ValueError('require 1 <= observation <= 6 and 1 <= execution <= prediction <= 10')
    first, last = 1-observation, execution+prediction-1
    count = last-first+1
    if count > 18:
        raise ValueError('timeline too dense: split the panel rather than truncate')
    step = min(34, 344/count)
    left = 120
    x = lambda i: left+(i-first)*step
    p = svg.document(228, svg.arrow_marker())
    def text(a,b,s,size=9,anchor='start',weight='normal'):
        svg.text(p, f'{a:.2f}', b, s, size, anchor, weight)
    def line(a,b,c,d,arrow=False,dash=False):
        svg.path(p, f'M{a:.2f} {b} L{c:.2f} {d}', arrow, dash, width=0.7)
    def rect(a,b,w,h,fill,stroke,attrs=''):
        svg.rect(p, f'{a:.2f}', b, f'{w:.2f}', h, fill, stroke, attrs)
    def time_label(i):
        return 't' if not i else f't{i:+d}'
    text(8,13,'(a) Inference at each decision',11,weight='bold')
    rect(10,22,84,23,'#E3ECF5','#496A8A'); text(52,36,'Observation O',9,'middle')
    rect(123,22,78,23,'#F7F7F5','#676D70'); text(162,36,'Noise / init.',9,'middle')
    rect(228,22,100,23,'#ECE5F1','#765C88'); text(278,36,'Denoise k → k−1',9,'middle')
    rect(355,22,112,23,'#E3EDE5','#4A7458'); text(411,36,'Action sequence',9,'middle')
    line(201,33,227,33,True); line(328,33,354,33,True)
    # Conditioning routed below, not through the noise initializer.
    line(52,45,52,55); line(52,55,278,55); line(278,55,278,46,True)
    text(165,65,'conditioning (fixed within inference)',8,'middle'); text(344,56,'repeat K steps',8,'middle')
    text(8,83,'(b) Robot time: two consecutive decisions',11,weight='bold')
    for i in range(first,last+1):
        text(x(i)+step/2,96,time_label(i),8,'middle')
    for cycle,decision in enumerate((0,execution)):
        y = 102+55*cycle
        text(8,y+9,f'Cycle {cycle+1}',9,weight='bold')
        text(56,y+9,'Observe',8); text(56,y+25,'Predict',8); text(56,y+41,'Execute',8)
        line(x(decision),y-3,x(decision),y+47,dash=True)
        for lane,indices in [('observe',range(decision-observation+1,decision+1)),('predict',range(decision,decision+prediction)),('execute',range(decision,decision+execution))]:
            row = {'observe':0,'predict':1,'execute':2}[lane]
            for i in indices:
                role = lane if lane!='predict' else ('planned_prefix' if i<decision+execution else 'planned_tail')
                fill,stroke = {'observe':('#E3ECF5','#496A8A'),'planned_prefix':('#E3EDE5','#4A7458'),'planned_tail':('white','#4A7458'),'execute':('#E3EDE5','#4A7458')}[role]
                dash = ' stroke-dasharray="2 1.5"' if role=='planned_tail' else ''
                rect(x(i)+1,y+16*row,step-2,12,fill,stroke,f'data-cycle="{cycle}" data-lane="{lane}" data-index="{i}" data-role="{role}"{dash}')
                text(x(i)+step/2,y+16*row+9,'o' if lane=='observe' else 'a',8,'middle')
        # Boundary after the last executed action, not after the entire plan.
        bx=x(decision+execution)
        line(bx,y+32,bx,y+47,dash=True)
    text(8,218,f'Illustrative: Tₒ={observation}, Tₚ={prediction}, Tₐ={execution}; dashed cells = unexecuted plan tail.',8)
    return svg.finish(p)


def main():
    svg.run_cli(render, __doc__, spec=True)

if __name__=='__main__':
    main()
