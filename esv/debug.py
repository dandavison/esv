from dataclasses import dataclass, field

from manim import (
    UR,
    SurroundingRectangle,
    Tex,
    VGroup,
    VMobject,
)

import esv


@dataclass
class Debug(esv.Entity):
    messages: list[str] = field(default_factory=list)
    latex: str = "." * 100
    width: str = "10cm"
    font_family: str = r"\sffamily"
    justification: str = r"\raggedright"
    background_color: str = "#2F2F2F"

    def render(self) -> VMobject:
        if self.messages:
            self.latex = "\n\n".join(self.messages)
            self.messages.clear()
        text = f"{{{self.width}}} {self.font_family} {self.justification} {self.latex}"
        tex = Tex(text, tex_environment="minipage", font_size=16)
        rect = SurroundingRectangle(
            tex,
            buff=0.2,
            color=self.background_color,
            corner_radius=0.2,
            fill_opacity=1,
        )
        return VGroup(rect, tex).to_corner(UR)


def tex_escape(s: str) -> str:
    return s.replace("_", r"\_")
