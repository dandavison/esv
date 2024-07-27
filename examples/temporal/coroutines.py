from dataclasses import dataclass, field
from typing import TYPE_CHECKING, cast

from manim import Mobject, VGroup, VMobject

import esv
from examples.temporal.commands import Command, Commands
from examples.temporal.constants import CONTAINER_HEIGHT, CONTAINER_WIDTH
from examples.temporal.smbp import Smbp
from examples.temporal.utils import ContainerRectangle, labeled_rectangle

if TYPE_CHECKING:
    from examples.temporal.worker_scene import WorkerScene


COROUTINE_WIDTH = 0.3
COROUTINE_HEIGHT = 0.9
BUF = 0.1


@dataclass
class Coroutine(esv.Entity):
    id: int

    @property
    def name(self) -> str:
        return f"Coroutine {self.id}" if self.id != 0 else "Main Workflow\nCoroutine"

    def render(self) -> VMobject:
        return labeled_rectangle(self.name)


@dataclass
class Coroutines(esv.Entity):
    coroutines: dict[int, Coroutine] = field(default_factory=dict)
    smbps: list[Smbp] = field(default_factory=list)

    __children__ = ["coroutines", "smbps"]

    def handle(self, event: esv.Event) -> None:
        match event.payload:
            case Command() as command:
                self.scene.add(command.mobj)
                # command.mobj.move_to(coroutine.mobj.get_boundary_point(UP))
                commands = cast(Commands, self.scene.entities["commands"])
                command.move_to(commands)
                commands.commands.append(command)

    def add_coroutine(self, id: int) -> Coroutine:
        assert id not in self.coroutines
        coro = self.coroutines[id] = Coroutine(id=id)
        msg = f"added coroutine: {coro}"
        print("🟩 " + msg)
        scene: WorkerScene = self.scene  # type:ignore
        scene.debug.messages.append(msg)
        return coro

    def render(self) -> Mobject:
        container = ContainerRectangle(width=CONTAINER_WIDTH, height=CONTAINER_HEIGHT)
        coroutines = VGroup(
            *(c.mobj for _, c in sorted(self.coroutines.items()))
        ).move_to(container)
        if self.coroutines:
            coroutines.arrange_in_grid()
        smbps = VGroup(*(p.mobj for p in self.smbps))
        return VGroup(container, coroutines, smbps)
