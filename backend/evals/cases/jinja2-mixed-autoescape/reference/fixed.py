"""Welcome mail, rendered once as HTML and once as plain text."""

import jinja2

TEMPLATES = {
    "welcome.html.j2": "<p>Welcome, {{ name }}!</p>",
    "welcome.txt.j2": "Welcome, {{ name }}!",
}

environment = jinja2.Environment(
    loader=jinja2.DictLoader(TEMPLATES),
    autoescape=jinja2.select_autoescape(enabled_extensions=("html.j2",)),
)


def render_welcome(name: str, kind: str) -> str:
    """Render the mail body; ``kind`` is ``html`` or ``txt``."""
    return environment.get_template(f"welcome.{kind}.j2").render(name=name)
