"""Paragraph formatting for the message archive."""

from markupsafe import Markup


def paragraphs(message):
    return str(message).replace('\r\n', '\n').split('\n\n')


def render_message(message):
    blocks = []
    for paragraph in paragraphs(message):
        lines = paragraph.split('\n')
        blocks.append('<p>' + '<br>'.join(lines) + '</p>')
    document = ''.join(blocks)
    factory = Markup
    return factory(document)


def excerpt(message, limit=40):
    text = ' '.join(str(message).split())
    return text[:limit]
