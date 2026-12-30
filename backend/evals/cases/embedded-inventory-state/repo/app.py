import json
from jinja2 import Environment


PAGE = '<section><h1>{{ title }}</h1><script type="application/json" id="state">{{ state }}</script></section>'


def render_state(title, items):
    payload = {'title': str(title), 'items': list(items)}
    state = json.dumps(payload, ensure_ascii=False)
    environment = Environment(autoescape=False)
    template = environment.from_string(PAGE)
    return template.render(title=title, state=state)


def item_count(items):
    return len(list(items))


def page_title(name):
    return 'Inventory: ' + str(name)
