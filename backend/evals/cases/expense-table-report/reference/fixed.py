"""Expense table report."""

from html import escape


def format_amount(value):
    return '{:.2f}'.format(float(value))


def render_report(rows):
    rows = [(str(name), float(amount)) for name, amount in rows]
    lines = ['<table>']
    for name, amount in rows:
        lines.append('<tr><td>{}</td><td>{}</td></tr>'.format(
            escape(name), format_amount(amount)))
    lines.append('</table>')
    return '\n'.join(lines)


def total_amount(rows):
    return sum(float(amount) for _, amount in rows)
