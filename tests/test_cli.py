from avion.cli import main


def test_cli_lists_read_only_sources(capsys) -> None:
    assert main(["sources"]) == 0
    output = capsys.readouterr().out
    assert "birds" in output
    assert "yamcs" in output


def test_cli_info_preserves_advisory_boundary(capsys) -> None:
    assert main(["info"]) == 0
    output = capsys.readouterr().out
    assert "advisory-only" in output
    assert "read-only data inputs" in output
