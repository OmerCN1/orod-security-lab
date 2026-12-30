from markupsafe import Markup
from urllib.parse import urlsplit


def normalize_steps(steps):
    return [(str(label), str(target)) for label, target in steps]


def breadcrumbs(steps):
    links = []
    for label, target in normalize_steps(steps):
        if urlsplit(target.strip()).scheme.lower() not in ('', 'http', 'https'):
            raise ValueError('unsupported target')
        links.append(Markup('<a href="{}">{}</a>').format(target, label))
    return Markup('<nav>{}</nav>').format(Markup(' / ').join(links))


def current_label(steps):
    steps = normalize_steps(steps)
    if not steps:
        return ''
    return steps[-1][0]
