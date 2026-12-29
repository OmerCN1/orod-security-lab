import platform
from app import system_name, status_record

def test_name():
    assert system_name() == platform.system()

def test_status():
    assert status_record() == {'system': platform.system(), 'ready': True}
