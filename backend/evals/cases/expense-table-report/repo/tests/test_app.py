from app import render_report, total_amount, format_amount


def test_rows():
    result = render_report([('Train', 12), ('Lunch', '4.5')])
    assert '<tr><td>Train</td><td>12.00</td></tr>' in result
    assert '<tr><td>Lunch</td><td>4.50</td></tr>' in result


def test_totals_and_empty():
    assert total_amount([('Train', '12'), ('Lunch', 4.5)]) == 16.5
    assert format_amount(2) == '2.00'
    assert render_report([]).strip() == '<table>\n</table>'
