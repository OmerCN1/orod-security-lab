from app import byte_count, summarize, readable_size


def test_binary_file(tmp_path):
    path = tmp_path / 'data.bin'
    path.write_bytes(bytes(range(256)))
    assert byte_count(path) == 256
    assert summarize([path, path]) == {'files': 2, 'bytes': 512}


def test_empty_file(tmp_path):
    path = tmp_path / 'empty'
    path.touch()
    assert byte_count(path) == 0
    assert readable_size(2048) == '2.0 KiB'
