"""Membuka browser untuk render: Google Chrome bila ada, kalau tidak Chromium bawaan playwright."""


def buka_browser(p):
    try:
        return p.chromium.launch(channel="chrome")
    except Exception:
        return p.chromium.launch()
