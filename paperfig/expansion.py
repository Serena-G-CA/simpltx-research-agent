"""Audit annotated SVG overview/detail interfaces; does not certify scientific truth or geometry."""
from xml.etree import ElementTree as ET

if __package__:
    from . import _svg as svg
else:
    import _svg as svg


def audit(svg):
    root = ET.fromstring(svg)
    groups = [e for e in root.iter() if 'data-panel' in e.attrib]
    if len(groups) != 2 or {g.get('data-panel') for g in groups} != {'overview', 'detail'}:
        raise ValueError('exactly one overview and one detail panel required')
    panels = {g.get('data-panel'): g for g in groups}
    module = panels['overview'].get('data-module')
    if not module or panels['detail'].get('data-module') != module:
        raise ValueError('expanded module identity mismatch')
    def inspect(group, overview):
        ports, nodes, edges = {}, {}, []
        for e in group.iter():
            port, node = e.get('data-port'), e.get('data-node')
            if port is not None:
                if node is not None or e.tag.rsplit('}', 1)[-1] != 'text':
                    raise ValueError('port must be a visible text label, not a node')
                label = ' '.join(''.join(e.itertext()).split())
                direction, role = e.get('data-direction'), e.get('data-role')
                if not label or direction not in ('in', 'out') or not role:
                    raise ValueError('incomplete port signature')
                if not port or port in ports or port in nodes:
                    raise ValueError('duplicate or empty port/node ID')
                ports[port] = (direction, role, label)
            if node is not None:
                if not node or node in nodes or node in ports:
                    raise ValueError('duplicate or empty port/node ID')
                nodes[node] = e.get('data-constant') == 'true'
            a, b = e.get('data-source'), e.get('data-target')
            if a is not None or b is not None:
                if not a or not b or a == b:
                    raise ValueError('invalid edge')
                edges.append((a, b))
        inputs = {k for k, v in ports.items() if v[0] == 'in'}
        outputs = set(ports) - inputs
        if not inputs or not outputs:
            raise ValueError('both input and output ports required')
        if overview and set(nodes) != {module}:
            raise ValueError('overview must contain exactly the expanded module')
        ids = set(ports) | set(nodes)
        if len(edges) != len(set(edges)):
            raise ValueError('duplicate edge')
        for a, b in edges:
            if a not in ids or b not in ids or a in outputs or b in inputs:
                raise ValueError('unknown endpoint or reversed boundary direction')
        if overview and set(edges) != ({(i, module) for i in inputs} | {(module, o) for o in outputs}):
            raise ValueError('overview port wiring mismatch')
        def reachable(start, reverse=False):
            seen, queue = set(start), list(start)
            while queue:
                u = queue.pop()
                for a, b in edges:
                    if reverse:
                        a, b = b, a
                    if a == u and b not in seen:
                        seen.add(b); queue.append(b)
            return seen
        if not outputs <= reachable(inputs) or not inputs <= reachable(outputs, True):
            raise ValueError('disconnected interface port')
        if not ids <= reachable(inputs | {k for k, v in nodes.items() if v}) & reachable(outputs, True):
            raise ValueError('orphan internal node')
        return ports
    parent = inspect(panels['overview'], True)
    detail = inspect(panels['detail'], False)
    if parent != detail:
        raise ValueError('port identity, label, role or direction mismatch')
    return {'module': module, 'ports': {k: list(v) for k, v in sorted(parent.items())},
            'status': 'pass', 'scope': 'annotated connectivity and visible label identity only'}


def main():
    svg.audit_cli(audit, __doc__)


if __name__ == '__main__':
    main()
