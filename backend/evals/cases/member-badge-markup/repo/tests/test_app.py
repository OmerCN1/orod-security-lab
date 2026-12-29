from app import member_badge, render_member

def test_badge():
    assert str(member_badge('Ada', 2)) == '<span class="member" data-level="2">Ada</span>'

def test_default():
    assert render_member({}) == '<span class="member" data-level="0">Member</span>'
