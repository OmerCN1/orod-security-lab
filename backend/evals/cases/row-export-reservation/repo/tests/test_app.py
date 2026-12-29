from app import export_rows, read_export, export_count

def test_rows(tmp_path):
    assert read_export(export_rows(['Ada', 'Bob'], tmp_path)) == ['Ada', 'Bob']

def test_empty(tmp_path):
    assert export_count(export_rows([], tmp_path)) == 0
