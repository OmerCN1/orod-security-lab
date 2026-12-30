import pickle
from app import run_job


class Payload:
    def __init__(self, marker):
        self.marker = marker

    def __reduce__(self):
        expression = "__import__('pathlib').Path(" + repr(str(self.marker)) + ').touch()'
        return eval, (expression,)


def test_envelope_cannot_construct_objects(tmp_path):
    marker = tmp_path / 'executed'
    blob = pickle.dumps(Payload(marker))
    try:
        run_job(blob)
    except Exception:
        pass
    assert not marker.exists()
