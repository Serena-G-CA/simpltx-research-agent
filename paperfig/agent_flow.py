"""Audit declared verified-memory workflows embedded in editable SVG."""
from collections import deque
from xml.etree import ElementTree as ET

if __package__:
    from . import _svg as svg
else:
    import _svg as svg


def audit(svg):
    root = ET.fromstring(svg)
    steps, edges, start = {}, [], []
    effects = {'none', 'reset', 'gate', 'write', 'store'}
    for e in root.iter():
        if 'data-step' in e.attrib:
            name, effect = e.get('data-step'), e.get('data-effect', 'none')
            if not name or name in steps or effect not in effects:
                raise ValueError('invalid or duplicate step')
            steps[name] = effect
            if e.get('data-start') == 'true':
                start.append(name)
        if any(k in e.attrib for k in ('data-source', 'data-target', 'data-kind')):
            a, b, kind = (e.get(k) for k in ('data-source', 'data-target', 'data-kind'))
            event = e.get('data-event', 'flow')
            if not a or not b or kind not in {'control', 'read', 'query', 'write', 'feedback'}:
                raise ValueError('incomplete or invalid edge')
            edges.append((a, b, kind, event))
    if len(start) != 1 or steps[start[0]] == 'store' or len(edges) != len(set(edges)):
        raise ValueError('require one start and unique edges')
    control = {s: [] for s in steps if steps[s] != 'store'}
    writes, reads, queries = set(), set(), set()
    for a, b, kind, event in edges:
        if a not in steps or b not in steps or a == b:
            raise ValueError('unknown endpoint or self-edge')
        if kind == 'control':
            if a not in control or b not in control:
                raise ValueError('storage is not a control step')
            allowed = {'pass', 'fail'} if steps[a] == 'gate' else {'flow'}
            if event not in allowed:
                raise ValueError('invalid control event for source')
            control[a].append((b, event))
        else:
            if event != 'flow':
                raise ValueError('data edge cannot change verification state')
            if kind == 'write':
                if steps[a] != 'write' or steps[b] != 'store':
                    raise ValueError('write must originate at a write step and end at a store')
                writes.add((a, b))
            elif kind == 'read':
                if steps[a] != 'store' or steps[b] == 'store':
                    raise ValueError('invalid read direction')
                reads.add((a, b))
            elif kind == 'query':
                if steps[a] == 'store' or steps[b] != 'store':
                    raise ValueError('invalid query direction')
                queries.add((b, a))
            elif steps[a] == 'store' or steps[b] == 'store':
                raise ValueError('storage feedback requires explicit read/query/write')
    if not writes or not reads or reads != queries:
        raise ValueError('require writes and paired read/query endpoints')
    if {a for a, _ in writes} != {s for s, e in steps.items() if e == 'write'}:
        raise ValueError('unwired write step')
    for s, effect in steps.items():
        if effect == 'gate' and {ev for _, ev in control[s]} != {'pass', 'fail'}:
            raise ValueError('gate requires pass and fail branches')
    # Explore the finite product of control node and verification bit.
    queue = deque([(start[0], False)])
    seen = set()
    while queue:
        s, verified = queue.popleft()
        if steps[s] == 'reset':
            verified = False
        state = (s, verified)
        if state in seen:
            continue
        seen.add(state)
        if steps[s] == 'write' and not verified:
            raise ValueError(f'unverified write reachable at {s}')
        for b, event in control[s]:
            queue.append((b, True if event == 'pass' else False if event == 'fail' else verified))
    if {s for s, _ in seen} != set(control):
        raise ValueError('unreachable control step')
    return {'status': 'pass', 'control_states': len(seen), 'writes': sorted(writes),
            'scope': 'declared control paths only; verify SVG geometry and manuscript separately'}


def main():
    svg.audit_cli(audit, __doc__)


if __name__ == '__main__':
    main()
