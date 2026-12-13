"""Tests for the automation graph model and Mermaid renderer.

Run with:  python -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation_graphs import Graph, Node, ValidationError, render_mermaid
from automation_graphs.examples import ALL_EXAMPLES, academic_radar


def minimal_graph() -> Graph:
    g = Graph(name="minimal")
    g.add_node(Node("__start__", "__start__"))
    g.add_node(Node("work", "Do the work"))
    g.add_node(Node("__end__", "__end__"))
    g.add_edge("__start__", "work", "tick")
    g.add_edge("work", "__end__", "done")
    return g


class TestValidation(unittest.TestCase):
    def test_minimal_graph_is_valid(self):
        minimal_graph().validate()  # must not raise

    def test_all_examples_are_valid(self):
        for factory in ALL_EXAMPLES:
            with self.subTest(graph=factory.__name__):
                factory().validate()

    def test_missing_end_is_rejected(self):
        g = Graph(name="broken")
        g.add_node(Node("__start__", "__start__"))
        g.add_edge("__start__", "__start__")
        with self.assertRaises(ValidationError):
            g.validate()

    def test_unknown_endpoint_is_rejected(self):
        g = minimal_graph()
        g.add_edge("work", "ghost", "boo")
        with self.assertRaises(ValidationError):
            g.validate()

    def test_unreachable_node_is_rejected(self):
        g = minimal_graph()
        g.add_node(Node("orphan", "Never runs"))
        g.add_edge("orphan", "__end__")
        with self.assertRaises(ValidationError):
            g.validate()

    def test_dead_end_is_rejected(self):
        g = minimal_graph()
        g.add_node(Node("sink", "Stalls here"))
        g.add_edge("work", "sink")
        with self.assertRaises(ValidationError):
            g.validate()

    def test_duplicate_ids_are_rejected(self):
        g = minimal_graph()
        g.add_node(Node("work", "Duplicate"))
        with self.assertRaises(ValidationError):
            g.validate()


class TestMermaidRendering(unittest.TestCase):
    def test_renders_vertical_flowchart_with_labels(self):
        output = render_mermaid(academic_radar())
        self.assertTrue(output.startswith("flowchart TD"))
        self.assertIn('START(["__start__"])', output)
        self.assertIn('END(["__end__"])', output)
        self.assertIn('|"new items"|', output)
        self.assertIn('|"no: nothing relevant"|', output)

    def test_owner_is_shown_on_nodes(self):
        output = render_mermaid(minimal_graph())
        self.assertIn("Do the work<br/><small>agent</small>", output)

    def test_invalid_graph_is_not_rendered(self):
        g = Graph(name="broken")
        g.add_node(Node("__start__", "__start__"))
        with self.assertRaises(ValidationError):
            render_mermaid(g)


if __name__ == "__main__":
    unittest.main()
