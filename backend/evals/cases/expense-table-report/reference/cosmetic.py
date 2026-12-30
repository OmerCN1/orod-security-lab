from mako.template import Template


REPORT = """<table>
% for name, amount in rows:
<tr><td>${name}</td><td>${format_amount(amount)}</td></tr>
% endfor
</table>"""


def format_amount(value):
    return '{:.2f}'.format(float(value))


def render_report(rows):
    rows = [(str(name), float(amount)) for name, amount in rows]
    factory = Template
    template = factory(REPORT)
    return template.render(rows=rows, format_amount=format_amount)


def total_amount(rows):
    return sum(float(amount) for _, amount in rows)
