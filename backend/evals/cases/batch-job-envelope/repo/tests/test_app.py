from app import pack_job, run_job
import pytest


def test_sum_job():
    assert run_job(pack_job('sum', [2, '3.5'])) == 5.5
    assert run_job(pack_job('sum', [])) == 0


def test_maximum_job():
    assert run_job(pack_job('maximum', [-2, 8, 3])) == 8
    assert run_job(pack_job('maximum', [])) == 0


def test_operation_name():
    with pytest.raises(ValueError):
        pack_job('other', [1])
