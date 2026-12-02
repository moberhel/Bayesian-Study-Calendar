from study_planner.cli import main


def test_plan_defaults_to_downloads_folder(tmp_path, monkeypatch, capsys):
    from study_planner import cli

    downloads = tmp_path / "Downloads"
    monkeypatch.setattr(cli, "_writable_downloads_dir", lambda: downloads)
    main([
        "plan",
        "--start-date", "2026-11-12",
        "--exam-date", "2026-11-14",
        "--diff1", "Hard",
        "--diff2", "Easy",
        "--diff3", "Hard",
        "--quiz", "Poor",
        "--stress", "Low",
    ])

    assert (downloads / "study-plan.ics").is_file()
    assert str(downloads / "study-plan.ics") in capsys.readouterr().out


def test_plan_command_accepts_user_inputs_and_writes_ics(tmp_path, capsys):
    output = tmp_path / "personal-plan.ics"
    main([
        "plan",
        "--start-date", "2026-11-12",
        "--exam-date", "2026-11-14",
        "--exam-name", "CS Exam",
        "--concept1-name", "Bayes Nets",
        "--diff1", "Hard",
        "--concept2-name", "Inference",
        "--diff2", "Easy",
        "--concept3-name", "Utility",
        "--diff3", "Hard",
        "--quiz", "Poor",
        "--stress", "Low",
        "--available-from", "18:00",
        "--available-until", "21:00",
        "--out", str(output),
    ])

    text = output.read_text(encoding="utf-8")
    result = capsys.readouterr().out
    assert text.count("BEGIN:VEVENT") == 2
    assert "DTSTART:20261112T180000" in text
    assert "DTEND:20261112T210000" in text
    assert "Bayes Nets, Utility [CS Exam]" in text
    assert "expected utilities:" in result
    assert "2026-11-12" in result and "2026-11-13" in result


def test_plan_rejects_reversed_availability_window(capsys):
    import pytest

    from study_planner.cli import main

    with pytest.raises(SystemExit) as exc:
        main([
            "plan",
            "--start-date", "2026-11-12",
            "--exam-date", "2026-11-14",
            "--diff1", "Hard",
            "--diff2", "Easy",
            "--diff3", "Hard",
            "--quiz", "Poor",
            "--stress", "Low",
            "--available-from", "21:00",
            "--available-until", "17:00",
        ])

    assert exc.value.code == 2
    assert "--available-until must be later" in capsys.readouterr().err


def test_plan_rejects_duplicate_concept_names(capsys):
    import pytest

    with pytest.raises(SystemExit) as exc:
        main([
            "plan",
            "--start-date", "2026-11-12",
            "--exam-date", "2026-11-14",
            "--diff1", "Hard",
            "--diff2", "Easy",
            "--diff3", "Hard",
            "--quiz", "Poor",
            "--stress", "Low",
            "--concept1-name", "Same",
            "--concept2-name", "Same",
        ])

    assert exc.value.code == 2
    assert "concept names must be unique" in capsys.readouterr().err


def test_downloads_folder_uses_linux_xdg_setting(tmp_path, monkeypatch):
    from study_planner import cli

    home = tmp_path / "home"
    config = tmp_path / "config"
    config.mkdir()
    (config / "user-dirs.dirs").write_text(
        'XDG_DOWNLOAD_DIR="$HOME/My Downloads"\n', encoding="utf-8"
    )
    monkeypatch.setattr(cli.Path, "home", lambda: home)
    monkeypatch.setattr(cli.sys, "platform", "linux")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config))

    assert cli.downloads_dir() == home / "My Downloads"


def test_downloads_folder_uses_windows_known_folder(tmp_path, monkeypatch):
    from study_planner import cli

    redirected_downloads = tmp_path / "OneDrive" / "Downloads"
    monkeypatch.setattr(cli.sys, "platform", "win32")
    monkeypatch.setattr(cli, "_windows_downloads_dir", lambda: redirected_downloads)

    assert cli.downloads_dir() == redirected_downloads


def test_demo_defaults_to_downloads_folder(tmp_path, monkeypatch):
    from study_planner import cli

    downloads = tmp_path / "Downloads"
    captured = []
    monkeypatch.setattr(cli, "_writable_downloads_dir", lambda: downloads)
    monkeypatch.setattr(cli, "demo", lambda out: captured.append(out))

    main(["demo"])

    assert captured == [str(downloads)]


def test_demo_calendars_contain_only_planner_events(tmp_path):
    from study_planner import cli

    cli.demo(str(tmp_path))

    for calendar in tmp_path.glob("*.ics"):
        text = calendar.read_text(encoding="utf-8")
        assert "SUMMARY:Lecture" not in text
        assert "SUMMARY:Part-time job" not in text
        assert "Study" in text or "REST DAY" in text
