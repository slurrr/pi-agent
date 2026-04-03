from pi_agent.main import main


def test_main(capsys) -> None:
    main()
    captured = capsys.readouterr()
    assert captured.out.strip() == "hello from pi_agent"
