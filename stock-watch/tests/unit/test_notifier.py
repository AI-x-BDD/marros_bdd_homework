from stock_watch.notifier import MacNotifier


def test_passes_title_and_message_as_arguments_not_as_script_text():
    calls = []
    notifier = MacNotifier(run=lambda args, **options: calls.append((args, options)))

    notifier.notify("stock-watch", '沒收到上櫃行情："quoted" & end run')

    (args, options), = calls
    assert args[0] == "/usr/bin/osascript"
    assert args[-2:] == ["stock-watch", '沒收到上櫃行情："quoted" & end run']
    script = " ".join(args[1:-2])
    assert "stock-watch" not in script and "沒收到" not in script
    assert options["check"] is True
    assert options["timeout"] > 0
