import sys
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from itertools import chain
from typing import Any, Callable, ClassVar, Iterable, Iterator, Mapping, Optional

import manim

from esv.explanation import Explanation
from examples.temporal.utils import latex_escape

DEPTH = 0


@dataclass
class Event:
    payload: Any


@dataclass
class Entity(ABC):
    scene: ClassVar["Scene"]
    __children__: ClassVar[list[str]] = []

    def __post_init__(self) -> None:
        # This is the only time self.mobj should be assigned to; hereafter it's
        # mutated in-place by self._update_scene()
        self.mobj = self.render()
        self.animations = deque[Callable[[], Iterable[manim.Animation]]]()

    def _subentities(self) -> Iterator["Entity"]:
        return (e for k in self.__children__ for e in _get_entities(getattr(self, k)))

    @property
    def name(self):
        return self.__class__.__name__

    def handle(self, event: Event) -> None:
        """Return True if the event caused the entity state to change, or enqueued animations."""
        pass

    def emit_event(self, event: Event):
        """Insert an event in the event stream that is driving the simulation."""
        self.emit_events([event])

    def emit_events(self, events: Iterable[Event]):
        """Insert events in the event stream that is driving the simulation."""
        self.scene.emitted_events = chain(self.scene.emitted_events, events)

    def _apply_to_tree(self, event: Event):
        """
        Recurse to children, then handle it at this node and update the scene.
        """
        global DEPTH
        for child in self._subentities():
            DEPTH += 1
            child._apply_to_tree(event)
            DEPTH -= 1
        self.handle(event)
        self._update_scene()

    def _update_scene(self, **kwargs):
        """
        Mutate `self.mobj` so that it represents the current state of `entity` and play any enqueued animations.
        """
        if 0:
            print(f"{'    ' * DEPTH}🟪{self} _update_scene()")
        self.scene.play(
            manim.Transform(self.mobj, self.render(**kwargs).move_to(self.mobj))
        )
        while self.animations:
            print(
                f"playing animations for {self}: {', '.join(f.__qualname__.partition('.<locals>')[0] for f in self.animations)}"
            )
            for anim in self.animations.popleft()():
                self.scene.play(anim)

    @abstractmethod
    def render(self) -> manim.VMobject:
        """VMobject for this entity, without its children."""
        ...

    def move_to(self, entity: "Entity"):
        self.animations.append(
            lambda: [
                manim.ApplyMethod(
                    self.mobj.move_to,
                    entity.mobj.get_center(),
                ),
                manim.FadeOut(self.mobj),
            ]
        )

    def explain(self, text: str, target: Optional["Entity"] = None):
        latex = latex_escape(text)
        self.animations.append(
            lambda: Explanation(target=target or self, latex=latex).animate()
        )

    def __str__(self) -> str:
        name = self.name.replace("\n", " ")
        x, y, _ = [f"{x:.2f}" for x in self.mobj.get_center()]
        return f"{name} at ({x}, {y})"


def _get_entities(obj: Any) -> Iterable["Entity"]:
    """Yield all Entities encountered while traversing `obj`."""
    if isinstance(obj, Entity):
        yield obj
    elif isinstance(obj, Mapping):
        for v in obj.values():
            yield from _get_entities(v)
    elif isinstance(obj, Iterable):
        for v in obj:
            yield from _get_entities(v)


class Scene(manim.Scene, ABC):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        assert not hasattr(Entity, "scene"), "There can be only one Scene"
        Entity.scene = self
        self.entities = dict[str, Entity]()
        self.emitted_events: Iterator[Event] = iter([])

    @abstractmethod
    def init(self) -> None:
        """
        Populate self.entities
        """

    def extrinsic_events(self) -> Iterable[Any]:
        """
        User-supplied stream of extrinsic events, known at simulation start.
        """
        return []

    def event_stream(self) -> Iterable[Event]:
        """
        Merged stream of extrinsic events and events emitted during the simulation.
        """
        for e in self.extrinsic_events():
            yield e
            for e in self.emitted_events:
                yield e

    def _construct(self):
        self.init()
        self.add_grid()
        for event in self.event_stream():
            print(f"🟨 {event}")
            for entity in self.entities.values():
                entity._apply_to_tree(event)
            self.wait(2)

    def construct(self):
        try:
            self._construct()
        except Exception as err:
            print(f"{err.__class__.__name__}({err})", file=sys.stderr)
            import pdb

            pdb.post_mortem()
            exit(1)

    def add_grid(self):
        for x in range(-7, 8):
            for y in range(-4, 5):
                self.add(manim.Dot((x, y, 0), radius=0.02))
