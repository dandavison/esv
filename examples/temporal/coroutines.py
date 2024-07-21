from dataclasses import dataclass, field

from manim import Mobject, VGroup

import esv
from examples.temporal.constants import CONTAINER_HEIGHT, CONTAINER_WIDTH
from examples.temporal.utils import ContainerRectangle, labeled_rectangle

COROUTINE_WIDTH = 0.3
COROUTINE_HEIGHT = 0.9
BUF = 0.1


@dataclass
class Coroutine(esv.Entity):
    id: int

    @property
    def name(self) -> str:
        return f"Coroutine {self.id}" if self.id != 0 else "Main Workflow\nCoroutine"

    def render(self):
        return labeled_rectangle(self.name)


@dataclass
class Coroutines(esv.Entity):
    coroutines: dict[int, Coroutine] = field(default_factory=dict)

    __children__ = ["coroutines"]

    def add_coroutine(self, id: int):
        assert id not in self.coroutines
        self.coroutines[id] = Coroutine(id=id)

    def render(self) -> Mobject:
        container = ContainerRectangle(width=CONTAINER_WIDTH, height=CONTAINER_HEIGHT)
        coroutines = VGroup(
            *(c.mobj for _, c in sorted(self.coroutines.items()))
        ).move_to(container)
        if self.coroutines:
            coroutines.arrange_in_grid()
        return VGroup(container, coroutines)
