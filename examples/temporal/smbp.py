from dataclasses import dataclass
from typing import TYPE_CHECKING

from manim import DOWN, RED, UP, Arrow
from manim.mobject.types.vectorized_mobject import VMobject

from esv import Entity

if TYPE_CHECKING:
    from examples.temporal.coroutines import Coroutine
    from examples.temporal.state_machines import StateMachine


@dataclass
class Smbp(Entity):
    coroutine: "Coroutine"
    state_machine: "StateMachine"

    def render(self) -> VMobject:
        return Arrow(
            start=self.coroutine.mobj.get_boundary_point(DOWN),
            end=self.state_machine.mobj.get_boundary_point(UP),
            stroke_color=RED,
        )
