from jinja2 import Environment


PAGE = '<section><h1>{{ title }}</h1><script type="application/json" id="state">{{ state|tojson }}</script></section>'


def render_state(title, items):
    payload = {'title': str(title), 'items': list(items)}
    state = payload
    environment = Environment(autoescape=True)
    template = environment.from_string(PAGE)
    return template.render(title=title, state=state)


def item_count(items):
    return len(list(items))


def page_title(name):
    return 'Inventory: ' + str(name)
