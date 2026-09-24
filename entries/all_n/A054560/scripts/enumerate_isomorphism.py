"""Independent enumeration of unordered five-triple incidence structures.

Requires pynauty. JSON/CSV output is written by the comparison driver.
"""
from collections import defaultdict
from itertools import combinations
from math import factorial
import pynauty


def graph(v, faces):
    adj = {i: [] for i in range(v + len(faces))}
    for j, face in enumerate(faces, v):
        for i in face:
            adj[i].append(j)
            adj[j].append(i)
    return pynauty.Graph(v + len(faces), adjacency_dict=adj,
                         vertex_coloring=[set(range(v)), set(range(v, v + len(faces)))])


def enumerate_counts():
    states = {b"": (0, ())}
    layer_sizes = []
    for depth in range(5):
        next_states = {}
        for v, faces in states.values():
            for old in range(4):
                for chosen in combinations(range(v), old):
                    face = chosen + tuple(range(v, v + 3 - old))
                    if face in faces:
                        continue
                    new_faces = tuple(sorted(faces + (face,)))
                    new_v = v + 3 - old
                    cert = pynauty.certificate(graph(new_v, new_faces))
                    next_states.setdefault((new_v, cert), (new_v, new_faces))
        states = next_states
        layer_sizes.append(len(states))
        print(f"faces={depth+1}, unlabeled={len(states)}", flush=True)
    counts = defaultdict(int)
    for v, faces in states.values():
        g = graph(v, faces)
        _, mantissa, exponent, _, _ = pynauty.autgrp(g)
        # Every point permutation determines its face permutation uniquely.
        # Hence |Aut| <= 15! < 2^53, exactly representable as an integer double.
        assert exponent == 0 and mantissa.is_integer()
        aut = int(mantissa)
        assert factorial(v) % aut == 0
        pairs = {pair for face in faces for pair in combinations(face, 2)}
        counts[v, len(pairs)] += factorial(v) // aut
    return dict(counts), layer_sizes


if __name__ == "__main__":
    values, layers = enumerate_counts()
    print("vertices,pairs,labeled_full_support")
    for (v, e), count in sorted(values.items()):
        print(f"{v},{e},{count}")
