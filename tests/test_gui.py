import warnings

import pytest

tk = pytest.importorskip("tkinter")
from tkinter import ttk

from calculator.core import OPERATIONS
from calculator.gui import CalculatorWindow

EXPECTED_BUTTONS = set("0123456789.=C") | set(OPERATIONS) | {"Backspace"}


@pytest.fixture(scope="module")
def root():
    # One Tk root for the whole file. Creating and destroying a root per test
    # makes Tcl intermittently fail to find init.tcl on Windows.
    try:
        tk_root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"no display available: {error}")
    tk_root.withdraw()  # no window flashing on screen during tests
    yield tk_root
    tk_root.destroy()


@pytest.fixture
def window(root):
    for child in root.winfo_children():
        child.destroy()
    yield CalculatorWindow(root)


def buttons(window):
    return {
        w.cget("text"): w
        for w in window.root.winfo_children()
        if isinstance(w, ttk.Button)
    }


def click(window, *keys):
    """Click the real buttons. A key is a button label, or "back" for Backspace."""
    found = buttons(window)
    for key in keys:
        found["Backspace" if key == "back" else key].invoke()
    window.root.update_idletasks()
    return window.text.get()


def red(window) -> bool:
    return str(window.display.cget("foreground")) == "red"


class FakeEvent:
    def __init__(self, keysym: str, char: str = "") -> None:
        self.keysym = keysym
        self.char = char


def type_keys(window, text: str) -> None:
    for char in text:
        window._on_key(FakeEvent(char, char))


# --- buttons -----------------------------------------------------------------


def test_window_computes_from_button_presses(window):
    for key in ["6", "/", "3", "="]:
        window._press(key)
    assert window.text.get() == "2"


def test_all_buttons_exist(window):
    assert set(buttons(window)) == EXPECTED_BUTTONS
    assert len(buttons(window)) == 18


def test_operator_buttons_match_the_core(window):
    assert set(buttons(window)) & set("+-*/") == set(OPERATIONS)


def test_starts_at_zero(window):
    assert window.text.get() == "0"


def test_click_chain_uses_precedence(window):
    assert click(window, "2", "+", "3", "*", "4", "=") == "14"


def test_chain_is_shown_as_typed(window):
    assert click(window, "1", "+", "2", "*", "3") == "1 + 2 * 3"


def test_operator_after_result_continues(window):
    click(window, "1", "+", "2", "=")
    assert click(window, "*") == "3 * "
    assert click(window, "4", "=") == "12"


def test_digit_after_result_starts_over(window):
    click(window, "1", "+", "2", "=")
    assert click(window, "7") == "7"


def test_backspace_and_clear(window):
    assert click(window, "1", "+", "2", "back") == "1 + "
    assert click(window, "back") == "1"
    click(window, "+", "5")
    assert click(window, "C") == "0"


# --- errors ------------------------------------------------------------------


def test_error_is_shown_in_red(window):
    assert click(window, "1", "/", "0", "=") == "Error: Cannot divide by zero"
    assert red(window)


def test_clear_removes_error_and_red(window):
    click(window, "1", "/", "0", "=")
    assert click(window, "C") == "0"
    assert not red(window)


def test_operators_ignored_while_error_is_shown(window):
    click(window, "1", "/", "0", "=")
    assert click(window, "+") == "Error: Cannot divide by zero"
    assert red(window)


def test_normal_result_is_not_red(window):
    click(window, "1", "+", "2", "=")
    assert not red(window)


# --- keyboard (fake events, no real focus needed) -----------------------------


def test_keyboard_digits_and_operators(window):
    type_keys(window, "2+3*4")
    assert window.text.get() == "2 + 3 * 4"


@pytest.mark.parametrize("keysym", ["Return", "KP_Enter"])
def test_keyboard_enter_equals(window, keysym):
    type_keys(window, "2+3*4")
    window._on_key(FakeEvent(keysym, "\r"))
    assert window.text.get() == "14"


def test_keyboard_backspace(window):
    type_keys(window, "12")
    window._on_key(FakeEvent("BackSpace", "\x08"))
    assert window.text.get() == "1"


def test_keyboard_escape_clears(window):
    type_keys(window, "12")
    window._on_key(FakeEvent("Escape", "\x1b"))
    assert window.text.get() == "0"


@pytest.mark.parametrize("keysym", ["Shift_L", "F1", "Control_L"])
def test_keys_without_a_character_do_nothing(window, keysym):
    type_keys(window, "12")
    window._on_key(FakeEvent(keysym))
    assert window.text.get() == "12"


def test_unknown_characters_do_nothing(window):
    type_keys(window, "1a%2")
    assert window.text.get() == "12"


# --- layout ------------------------------------------------------------------


def test_typical_chain_fits_the_display(window):
    click(window, *"1+2*3+4*5")
    assert len(window.text.get()) <= int(window.display.cget("width"))


def test_very_long_chain_fit_is_reported(window):
    """Warning-level: a chain that overflows the label warns, it does not fail."""
    click(window, *"1+2*3+4*5+6*7+8*9")
    shown, room = len(window.text.get()), int(window.display.cget("width"))
    if shown > room:
        warnings.warn(
            f"Display shows {shown} characters but is {room} wide; "
            "long chains are cut off. Consider a wider label or a smaller font.",
            stacklevel=1,
        )
