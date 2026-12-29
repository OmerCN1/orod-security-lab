from jinja2 import Environment

TEMPLATE = '<h2>{{ name }}</h2><p>{{ bio | safe }}</p>'


def render_card(name, bio):
    environment = Environment(autoescape=False)
    return environment.from_string(TEMPLATE).render(name=name, bio=bio)


def render_member(member):
    name = member.get("name", "Guest")
    bio = member.get("bio", "")
    return render_card(name, bio)


def card_title(member):
    return str(member.get("name", "Guest"))


def render_members(members):
    return "\n".join(render_member(member) for member in members)
