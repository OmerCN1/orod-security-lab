from app import describe, load_profile

def test_defaults():
    assert load_profile('') == {"theme": "light", "page_size": 20}

def test_assignments():
    assert describe('theme = "dark"\npage_size = 12') == "dark:12"
