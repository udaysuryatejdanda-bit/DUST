from app import main


def test_app_main(capsys):
    main()

    output = capsys.readouterr().out

    assert "DUST core is operational." in output
    assert "Platform: Windows" in output