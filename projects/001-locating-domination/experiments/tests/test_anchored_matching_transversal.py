"""Small exhaustive checks of the anchored matching-transversal proposition."""

from __future__ import annotations

import itertools
import unittest

import networkx as nx


def has_twins(G: nx.Graph) -> bool:
    vertices = sorted(G.nodes())
    for u, v in itertools.combinations(vertices, 2):
        Nu = set(G.neighbors(u))
        Nv = set(G.neighbors(v))
        if Nu == Nv or Nu | {u} == Nv | {v}:
            return True
    return False


def is_locating_dominating(G: nx.Graph, D: set[int]) -> bool:
    signatures = []
    for vertex in G:
        if vertex in D:
            continue
        signature = frozenset(set(G.neighbors(vertex)) & D)
        if not signature:
            return False
        signatures.append(signature)
    return len(signatures) == len(set(signatures))


def perfect_matchings(G: nx.Graph):
    remaining = frozenset(G.nodes())

    def recurse(vertices):
        if not vertices:
            yield ()
            return
        vertex = min(vertices)
        for neighbour in sorted(set(G.neighbors(vertex)) & vertices):
            rest = vertices - {vertex, neighbour}
            for matching in recurse(rest):
                yield ((vertex, neighbour),) + matching

    yield from recurse(remaining)


def anchored_transversals(matching, anchors):
    choices = []
    for u, v in matching:
        if u in anchors:
            choices.append((u,))
        elif v in anchors:
            choices.append((v,))
        else:
            choices.append((u, v))
    if any(not endpoints for endpoints in choices):
        return
    for selected in itertools.product(*choices):
        yield set(selected)


class AnchoredMatchingTransversalTests(unittest.TestCase):
    def assert_every_matching_edge_anchor_has_a_witness(self, G: nx.Graph):
        self.assertTrue(nx.is_connected(G))
        self.assertTrue(all(degree == 3 for _, degree in G.degree()))
        self.assertFalse(has_twins(G))

        matchings = list(perfect_matchings(G))
        self.assertTrue(matchings)
        for matching in matchings:
            matching_edges = {frozenset(edge) for edge in matching}
            for a, b in G.edges():
                if frozenset((a, b)) in matching_edges:
                    continue
                anchors = {a, b}
                witnesses = [
                    D for D in anchored_transversals(matching, anchors)
                    if is_locating_dominating(G, D)
                ]
                self.assertTrue(
                    witnesses,
                    msg=(
                        f"No anchored LD-transversal: graph={G.number_of_nodes()} "
                        f"vertices, edge={(a, b)}, matching={matching}"
                    ),
                )
                self.assertTrue(all(anchors <= D for D in witnesses))
                self.assertTrue(all(len(D) == G.number_of_nodes() // 2 for D in witnesses))

    def test_cube_all_perfect_matchings_and_anchor_edges(self):
        self.assert_every_matching_edge_anchor_has_a_witness(nx.cubical_graph())

    def test_triangular_prism_all_perfect_matchings_and_anchor_edges(self):
        self.assert_every_matching_edge_anchor_has_a_witness(nx.circular_ladder_graph(3))

    def test_petersen_graph_all_perfect_matchings_and_anchor_edges(self):
        self.assert_every_matching_edge_anchor_has_a_witness(nx.petersen_graph())


if __name__ == "__main__":
    unittest.main()
