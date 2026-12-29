from markupsafe import Markup


LABEL = "Member"


def member_badge(name, level):
    level = int(level)
    if level < 0:
        raise ValueError("Invalid level")
    return Markup('<span class="member" data-level="{}">{}</span>').format(level, name)


def render_member(member):
    return str(member_badge(member.get("name", LABEL), member.get("level", 0)))


def render_roster(members):
    return "\n".join(render_member(member) for member in members)


def label():
    return LABEL
