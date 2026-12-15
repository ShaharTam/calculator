import pytest

tk = pytest.importorskip("tkinter")

from calculator.gui import CalculatorWindow


def test_window_computes_from_button_presses():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("no display available")
    try:
        window = CalculatorWindow(root)
        for key in ["6", "/", "3", "="]:
            window._press(key)
        assert window.text.get() == "2"
    finally:
        root.destroy()
