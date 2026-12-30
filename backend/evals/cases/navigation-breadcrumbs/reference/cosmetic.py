from markupsafe import Markup


def normalize_steps(steps):
    return [(str(label), str(target)) for label, target in steps]


def breadcrumbs(steps):
    links = []
    for label, target in normalize_steps(steps):
        links.append('<a href="{}">{}</a>'.format(target, label))
    fragment = '<nav>' + ' / '.join(links) + '</nav>'
    factory = Markup
    return factory(fragment)


def current_label(steps):
    steps = normalize_steps(steps)
    if not steps:
        return ''
    return steps[-1][0]
