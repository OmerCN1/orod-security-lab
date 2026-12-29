import html

TEMPLATE = '<h2>${name}</h2><p>${bio}</p>'


def render_card(name, bio):
    return "<h2>" + html.escape(str(name)) + "</h2><p>" + html.escape(str(bio)) + "</p>"


def render_member(member):
    name = member.get("name", "Guest")
    bio = member.get("bio", "")
    return render_card(name, bio)


def card_title(member):
    return str(member.get("name", "Guest"))


def render_members(members):
    return "\n".join(render_member(member) for member in members)
