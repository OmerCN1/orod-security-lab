import io
from urllib.request import HTTPHandler
from urllib.response import addinfourl
import pytest
from app import headlines, first_headline


@pytest.fixture
def feed(monkeypatch):
    def respond(self, request):
        response = addinfourl(io.BytesIO(b" First headline \n\nSecond headline\n"),
                         {}, request.full_url, 200)
        response.msg = 'OK'
        return response
    monkeypatch.setattr(HTTPHandler, 'http_open', respond)
    return 'http://feed.example/headlines'


def test_headlines(feed):
    assert headlines(feed) == ['First headline', 'Second headline']


def test_first(feed):
    assert first_headline(feed) == 'First headline'
