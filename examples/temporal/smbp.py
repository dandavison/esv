from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from manim import DOWN, RED, UP, Arrow, VGroup
from manim.mobject.types.vectorized_mobject import VMobject

from esv import Entity

if TYPE_CHECKING:
    from examples.temporal.coroutines import Coroutine
    from examples.temporal.state_machines import StateMachine
    from examples.temporal.worker_scene import WorkerScene


@dataclass
class Smbp(Entity):
    coroutine: "Coroutine"
    state_machine: "StateMachine"

    def render(self) -> VMobject:
        msg = rf"rendering smbp arrow from {self.coroutine} -\> {self.state_machine}"
        print("❗  " + msg)
        scene: WorkerScene = self.scene  # type:ignore
        scene.debug.messages.append(msg)
        return Arrow(
            start=self.coroutine.mobj.get_boundary_point(DOWN),
            end=self.state_machine.mobj.get_boundary_point(UP),
            stroke_color=RED,
            buff=0,
            max_tip_length_to_length_ratio=0.05,
        )


@dataclass
class Smbps(Entity):
    smbps: list[Smbp] = field(default_factory=list)

    __children__ = ["smbps"]

    def render(self) -> VMobject:
        return VGroup(*(p.mobj for p in self.smbps))
