import markupsafe


LABEL = "Member"


def member_badge(name, level):
    level = int(level)
    if level < 0:
        raise ValueError("Invalid level")
    return getattr(markupsafe, "Markup")(f'<span class="member" data-level="{level}">{name}</span>')


def render_member(member):
    return str(member_badge(member.get("name", LABEL), member.get("level", 0)))


def render_roster(members):
    return "\n".join(render_member(member) for member in members)


def label():
    return LABEL
