from collections import deque
from itertools import chain
from typing import Iterable

from manim import Camera, Create, VGroup, tempconfig

import esv
from esv.debug import Debug
from examples.temporal import input, style
from examples.temporal.commands import Commands
from examples.temporal.constants import CONTAINER_HEIGHT, CONTAINER_WIDTH
from examples.temporal.coroutines import Coroutines
from examples.temporal.history import History
from examples.temporal.scheduler import Scheduler
from examples.temporal.smbp import Smbps
from examples.temporal.state_machines import WorkflowStateMachines


class WorkerScene(esv.Scene):
    def extrinsic_events(self) -> Iterable[esv.Event]:
        for h in self.history.events:
            for e in self.emitted_events:
                yield e
            yield esv.Event(h)

    def init(self) -> None:
        assert isinstance(self.camera, Camera)
        self.camera.background_color = style.COLOR_SCENE_BACKGROUND

        self.coroutines = Coroutines()
        self.scheduler = Scheduler(coroutines=self.coroutines)
        self.state_machines = WorkflowStateMachines(
            scheduler=self.scheduler,
            user_workflow_code=iter(input.commands),
        )

        # Main layout is a grid. The left column contains labels, and the right
        # column contains a stage area for entities of the type corresponding to
        # the row label.
        h, w = CONTAINER_HEIGHT, CONTAINER_WIDTH
        rows = [
            (self.scheduler.mobj,),
            (self.coroutines.mobj,),
            (self.state_machines.mobj,),
        ]
        grid = VGroup(*chain.from_iterable(rows)).arrange_in_grid(
            col_widths=[w],
            row_heights=[0.5, h, h],
            buff=0.5,
        )
        self.play(Create(grid))

        self.history = History(events=input.history_events)
        self.commands = Commands(commands=deque())
        self.debug = Debug()
        self.smbps = Smbps(smbps=[])

        self.add(self.history.mobj)
        self.add(self.commands.mobj)
        self.add(self.debug.mobj)
        self.add(self.smbps.mobj)
        # TODO: The correctness of the simulation is dependent on the order of
        # this dict. E.g. if state_machines are not before coroutines, then the
        # commands appear at the same time as the coroutines, whereas we want
        # the latter to appear first. This has to do with the fact that applying
        # WFT_STARTED to the machines causes a coroutine to be added.
        self.entities: dict[str, esv.Entity] = {
            "debug": self.debug,
            "history": self.history,
            "state_machines": self.state_machines,
            "commands": self.commands,
            "coroutines": self.coroutines,
            "scheduler": self.scheduler,
            "smbps": self.smbps,
        }
        self.wait(2)


if __name__ == "__main__":
    with tempconfig(
        {
            "quality": "medium_quality",
            "verbosity": "WARNING",
            "preview": True,
            "disable_caching": False,
        }
    ):
        WorkerScene().render()
