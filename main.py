
import tkinter as tk
import queue
import threading
import time
import serial

from handheld import Session, SetupError, capture, evaluate, request, setting

# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()
root.title("AI Engineering Calculator")
root.attributes("-fullscreen", True)
root.configure(bg="#151515")


def exit_fullscreen(event=None):
    root.attributes("-fullscreen", False)


def toggle_fullscreen(event=None):
    current = root.attributes("-fullscreen")
    root.attributes("-fullscreen", not current)


root.bind("<Escape>", exit_fullscreen)
root.bind("<F11>", toggle_fullscreen)
root.bind("<Control-q>", lambda event: root.destroy())


content = tk.Frame(root, bg="#151515")
content.pack(fill="both", expand=True)

expression = tk.StringVar()
angle_mode = tk.StringVar(value="DEG")

active_scroll_widget = None
current_screen = "home"

def friendly_error(error, source="ai"):
    """Turn technical Python/API errors into simple user messages."""

    error_text = str(error).lower()
    error_type = type(error).__name__.lower()

    # Physical camera capture problem
    if source == "camera":
        return (
            "Camera unavailable.\n\n"
            "Check the camera connection and try again."
        )

    # API key / authentication problem
    if (
        "authentication" in error_type
        or "api key" in error_text
        or "incorrect api key" in error_text
        or "401" in error_text
    ):
        return (
            "API key problem.\n\n"
            "Check your OpenAI API key."
        )

    # Internet / connection problem
    if (
        "connection" in error_type
        or "connection" in error_text
        or "network" in error_text
        or "dns" in error_text
        or "timed out" in error_text
        or "timeout" in error_text
    ):
        return (
            "No internet connection.\n\n"
            "Check Wi-Fi and try again."
        )

    if getattr(error, "status_code", None) == 404:
        return "Model unavailable. Check OPENAI_MODEL."

    # API credit, quota, or rate-limit problem
    if (
        "rate" in error_type
        or "429" in error_text
        or "quota" in error_text
        or "billing" in error_text
        or "insufficient_quota" in error_text
    ):
        return (
            "API limit reached.\n\n"
            "Check your API balance or try again later."
        )

    # Anything unexpected
    return (
        "Something went wrong.\n\n"
        "Please try again."
    )

# =========================================================
# GENERAL
# =========================================================

def clear_screen():
    global active_scroll_widget, refresh, shifted
    refresh = None
    shifted = False
    actions.clear()
    active_scroll_widget = None

    for widget in content.winfo_children():
        widget.destroy()


def make_home_button(text, command):
    button = tk.Button(
        content,
        text=text,
        command=command,
        font=("Arial", 18, "bold")
    )
    button.pack(
        fill="x",
        padx=55,
        pady=8,
        ipady=8
    )


# =========================================================
# HOME
# =========================================================

def show_home():
    global current_screen
    current_screen = "home"
    clear_screen()

    tk.Label(
        content,
        text="AI ENGINEERING\nCALCULATOR",
        font=("Arial", 28, "bold"),
        fg="white",
        bg="#151515"
    ).pack(pady=(45, 15))

    tk.Label(
        content,
        text="SELECT MODE",
        font=("Arial", 14, "bold"),
        fg="gray",
        bg="#151515"
    ).pack(pady=(0, 20))

    make_home_button("CALC", show_calc)
    make_home_button("AI", show_ai)
    make_home_button("CAMERA", show_camera)
    make_home_button("ENGINEERING", show_engineering)
    tk.Button(content, text="EXIT TO DESKTOP", command=root.destroy,
              font=("Arial", -15, "bold")).pack(pady=6)


# =========================================================
# CALCULATOR
# =========================================================

def insert_value(value):
    if expression.get() == "ERROR":
        clear_calc()
    expression.set(expression.get() + value)


def clear_calc():
    expression.set("")


def backspace():
    expression.set(expression.get()[:-1])


def toggle_angle():
    if angle_mode.get() == "DEG":
        angle_mode.set("RAD")
    else:
        angle_mode.set("DEG")

    show_calc()


def calculate():
    try:
        expression.set(evaluate(expression.get(), angle_mode.get()))
    except (ValueError, TypeError, ArithmeticError, SyntaxError, RecursionError):
        expression.set("ERROR")


def show_calc():
    global current_screen
    current_screen = "calc"
    clear_screen()

    top = tk.Frame(content, bg="#151515")
    top.pack(fill="x", padx=12, pady=(10, 6))

    tk.Button(
        top,
        text="HOME",
        command=show_home,
        font=("Arial", 13, "bold")
    ).pack(side="left")

    tk.Label(
        top,
        text="CALC",
        font=("Arial", 22, "bold"),
        fg="white",
        bg="#151515"
    ).pack(side="left", padx=30)

    tk.Button(
        top,
        text=angle_mode.get(),
        command=toggle_angle,
        font=("Arial", 13, "bold")
    ).pack(side="right")

    entry = tk.Entry(
        content,
        textvariable=expression,
        font=("Arial", 24),
        justify="left",
        bd=5
    )
    entry.pack(
        fill="x",
        padx=12,
        pady=(4, 10),
        ipady=10
    )

    def scroll_end():
        if entry.winfo_exists():
            entry.icursor('end')
            entry.xview_moveto(1.0)
    trace_id = expression.trace_add('write', lambda *_: root.after_idle(scroll_end))
    entry.bind('<Destroy>', lambda event: expression.trace_remove('write', trace_id))
    root.after_idle(scroll_end)

    keypad = tk.Frame(content, bg="#151515")
    keypad.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=(0, 10)
    )

    for column in range(4):
        keypad.grid_columnconfigure(column, weight=1, uniform="calc")

    for row in range(7):
        keypad.grid_rowconfigure(row, weight=1, uniform="calc")

    buttons = [
        ("sin(", 0, 0),
        ("cos(", 0, 1),
        ("tan(", 0, 2),
        ("⌫", 0, 3),

        ("log(", 1, 0),
        ("ln(", 1, 1),
        ("sqrt(", 1, 2),
        ("C", 1, 3),

        ("(", 2, 0),
        (")", 2, 1),
        ("^", 2, 2),
        ("÷", 2, 3),

        ("7", 3, 0),
        ("8", 3, 1),
        ("9", 3, 2),
        ("×", 3, 3),

        ("4", 4, 0),
        ("5", 4, 1),
        ("6", 4, 2),
        ("-", 4, 3),

        ("1", 5, 0),
        ("2", 5, 1),
        ("3", 5, 2),
        ("+", 5, 3),

        ("pi", 6, 0),
        ("0", 6, 1),
        (".", 6, 2),
        ("=", 6, 3)
    ]

    for text, row, column in buttons:

        if text == "=":
            command = calculate

        elif text == "C":
            command = clear_calc

        elif text == "⌫":
            command = backspace

        else:
            command = lambda value=text: insert_value(value)

        tk.Button(
            keypad,
            text=text,
            command=command,
            font=("Arial", 16, "bold")
        ).grid(
            row=row,
            column=column,
            padx=3,
            pady=3,
            sticky="nsew"
        )


# =========================================================
# ENGINEERING FORMULA DATA
# =========================================================

engineering_data = {

    "CIRCUITS": """
OHM'S LAW

V = I R
I = V / R
R = V / I


POWER

P = V I
P = I² R
P = V² / R


VOLTAGE DIVIDER

Vout = Vin(R2 / (R1 + R2))


CURRENT DIVIDER

I1 = Itotal(R2 / (R1 + R2))


CAPACITOR

Q = C V

Zc = 1 / (jωC)

Xc = 1 / (2πfC)


INDUCTOR

V = L(di/dt)

Zl = jωL

Xl = 2πfL


RC TIME CONSTANT

τ = R C


RL TIME CONSTANT

τ = L / R


RC CUTOFF FREQUENCY

fc = 1 / (2πRC)


RLC RESONANCE

f0 = 1 / (2π√LC)
""",

    "ELECTRONICS": """
IDEAL OP-AMP

V+ ≈ V-

Input current ≈ 0


INVERTING AMPLIFIER

Av = -Rf / Rin


NON-INVERTING AMPLIFIER

Av = 1 + (Rf / R1)


VOLTAGE FOLLOWER

Av = 1


BJT

Ic ≈ β Ib

Ie = Ic + Ib

VBE ≈ 0.7 V
for silicon transistor


MOSFET

Cutoff:
VGS < VTH

Triode:
VGS > VTH
VDS < VGS - VTH

Saturation:
VGS > VTH
VDS ≥ VGS - VTH
""",

    "SIGNALS": """
ANGULAR FREQUENCY

ω = 2πf


PERIOD

T = 1 / f


SINUSOID

x(t) = A cos(ωt + φ)


EULER'S FORMULA

e^(jθ) = cos(θ) + j sin(θ)


COMPLEX EXPONENTIAL

cos(θ) = (e^(jθ) + e^(-jθ)) / 2


ENERGY SIGNAL

E = ∫ |x(t)|² dt


AVERAGE POWER

P = lim
T→∞

1/(2T) ∫ |x(t)|² dt
""",

    "ELECTROMAGNETICS": """
COULOMB'S LAW

F = (1 / 4πε) (q1q2 / r²)


ELECTRIC FIELD

E = F / q


ELECTRIC POTENTIAL

V = -∫ E · dl


CAPACITANCE

C = Q / V


GAUSS'S LAW

∮ D · dS = Qenc


ELECTRIC FLUX DENSITY

D = εE


MAGNETIC FLUX

Φ = ∫ B · dS


FARADAY'S LAW

V = -dΦ/dt


WAVE SPEED

v = 1 / √(με)
""",

    "RF / ANTENNAS": """
WAVELENGTH

λ = v / f


FREE SPACE

λ = c / f

c ≈ 3 × 10⁸ m/s


WAVENUMBER

β = 2π / λ


FREE-SPACE IMPEDANCE

η0 ≈ 377 Ω


POWER IN DECIBELS

dB = 10 log10(P2 / P1)


VOLTAGE IN DECIBELS

dB = 20 log10(V2 / V1)


HALF-WAVE DIPOLE

L ≈ λ / 2


QUARTER-WAVE ANTENNA

L ≈ λ / 4
""",

    "PROBABILITY": """
COMPLEMENT

P(Aᶜ) = 1 - P(A)


CONDITIONAL PROBABILITY

P(A|B) = P(A ∩ B) / P(B)


MULTIPLICATION RULE

P(A ∩ B)
= P(A|B)P(B)


BAYES' THEOREM

P(A|B)
=
P(B|A)P(A) / P(B)


INDEPENDENT EVENTS

P(A ∩ B)
=
P(A)P(B)


BERNOULLI / BINOMIAL

P(X = k)
=
C(n,k)p^k(1-p)^(n-k)


EXPECTED VALUE

E[X] = Σ xP(X=x)


VARIANCE

Var(X)
=
E[X²] - (E[X])²
""",

    "CONSTANTS": """
SPEED OF LIGHT

c = 299,792,458 m/s


ELECTRON CHARGE

q = 1.602 × 10⁻¹⁹ C


VACUUM PERMITTIVITY

ε0 = 8.854 × 10⁻¹² F/m


VACUUM PERMEABILITY

μ0 ≈ 1.257 × 10⁻⁶ H/m


FREE-SPACE IMPEDANCE

η0 ≈ 376.73 Ω


BOLTZMANN CONSTANT

k = 1.381 × 10⁻²³ J/K


PLANCK CONSTANT

h = 6.626 × 10⁻³⁴ J·s
"""
}


# =========================================================
# ENGINEERING MODE
# =========================================================

def show_engineering():
    global current_screen
    current_screen = "engineering"
    clear_screen()

    top = tk.Frame(content, bg="#151515")
    top.pack(fill="x", padx=10, pady=10)

    tk.Button(
        top,
        text="HOME",
        command=show_home,
        font=("Arial", 13, "bold")
    ).pack(side="left")

    tk.Label(
        top,
        text="ENGINEERING",
        font=("Arial", 20, "bold"),
        fg="white",
        bg="#151515"
    ).pack(side="left", padx=15)

    tk.Label(
        content,
        text="FORMULA LIBRARY",
        font=("Arial", 14, "bold"),
        fg="gray",
        bg="#151515"
    ).pack(pady=(5, 8))

    categories = [
        "CIRCUITS",
        "ELECTRONICS",
        "SIGNALS",
        "ELECTROMAGNETICS",
        "RF / ANTENNAS",
        "PROBABILITY",
        "CONSTANTS"
    ]

    for i, category in enumerate(categories, 1):
        actions[str(i)] = lambda c=category: show_formula_sheet(c)
        tk.Button(
            content,
            text=f"{i}   {category}",
            command=lambda c=category: show_formula_sheet(c),
            font=("Arial", -19, "bold")
        ).pack(
            fill="x",
            padx=45,
            pady=6,
            ipady=6
        )


def show_formula_sheet(category):
    global current_screen
    current_screen = "formula"
    clear_screen()

    top = tk.Frame(content, bg="#151515")
    top.pack(fill="x", padx=10, pady=10)

    tk.Button(
        top,
        text="← BACK",
        command=show_engineering,
        font=("Arial", 13, "bold")
    ).pack(side="left")

    tk.Label(
        top,
        text=category,
        font=("Arial", -20, "bold"),
        wraplength=280,
        fg="white",
        bg="#151515"
    ).pack(side="left", padx=20)

    formula_frame = tk.Frame(content)
    formula_frame.pack(
        fill="both",
        expand=True,
        padx=10,
        pady=10
    )

    scrollbar = tk.Scrollbar(formula_frame)
    scrollbar.pack(side="right", fill="y")

    text_box = tk.Text(
        formula_frame,
        font=("Arial", 17),
        wrap="word",
        bg="#eeeeee",
        fg="black",
        padx=18,
        pady=18,
        yscrollcommand=scrollbar.set
    )

    text_box.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.config(command=text_box.yview)

    text_box.insert("1.0", engineering_data[category])

    text_box.config(state="disabled")

    global active_scroll_widget
    active_scroll_widget = text_box


# =========================================================
# Workers only publish queue entries. Tk owns all state and widgets.
completions = queue.Queue()
camera = Session()
ai = Session()
actions = {}
refresh = None
draft = ''
shifted = False
help_text = ('Take up to 3 photos of one problem, in page order.\n\n'
             'SOLVE sends the photos to OpenAI. ECE 361 also sends the course method. '
             'Clear removes the local session. It expires after 15 minutes.')


def background(state, action, job):
    token = state.start(action)
    if token is None:
        return
    refresh()

    def run():
        try:
            result, error = job(), ''
        except SetupError as exc:
            result, error = None, str(exc)
        except Exception as exc:
            result = None
            error = friendly_error(exc, 'camera' if action == 'capture' else 'ai')
        completions.put((state, token, result, error))
    threading.Thread(target=run, daemon=True).start()


def tick():
    while True:
        try:
            state, token, result, error = completions.get_nowait()
        except queue.Empty:
            break
        state.finish(token, result, error)
        if refresh and ((state is camera and current_screen == 'camera') or
                        (state is ai and current_screen == 'ai')):
            refresh()
    for state, screen in ((camera, 'camera'), (ai, 'ai')):
        if state.expire() and current_screen == screen and refresh:
            refresh()
    root.after(150, tick)


def bar(title):
    top = tk.Frame(content, bg='#151515')
    top.pack(fill='x', padx=10, pady=8)
    tk.Button(top, text='HOME', command=show_home,
              font=('Arial', -17, 'bold')).pack(side='left')
    tk.Label(top, text=title, font=('Arial', -23, 'bold'),
             bg='#151515', fg='white').pack(side='left', padx=12)


def row(items):
    strip = tk.Frame(content, bg='#151515')
    strip.pack(fill='x', padx=7, pady=4)
    buttons = []
    for i, (label, fn) in enumerate(items):
        strip.grid_columnconfigure(i, weight=1, uniform='button')
        button = tk.Button(strip, text=label, command=fn,
                           font=('Arial', -17, 'bold'), height=1)
        button.grid(row=0, column=i, sticky='nsew', padx=3, ipady=6)
        buttons.append(button)
    return buttons


def output():
    global active_scroll_widget
    box = tk.Text(content, font=('Arial', -18), wrap='word', height=1,
                  padx=10, pady=8, bg='#f2f5f4')
    box.pack(fill='both', expand=True, padx=10, pady=5)
    active_scroll_widget = box

    def display(text):
        box.configure(state='normal')
        box.delete('1.0', 'end')
        box.insert('1.0', text)
        box.yview_moveto(0)
        box.configure(state='disabled')
    return display


def show_camera():
    global current_screen, refresh
    clear_screen()
    current_screen = 'camera'
    camera.expire()
    bar('CAMERA')
    status = tk.Label(content, font=('Arial', -17, 'bold'), fg='#88e4c8', bg='#151515')
    status.pack(pady=4)
    display = output()

    def choose(name):
        camera.select(name)
        render()

    def add():
        background(camera, 'capture', capture)

    def solve():
        camera.expire()
        if not camera.photos:
            render()
            return
        photos, method = tuple(camera.photos), camera.method
        background(camera, 'solve', lambda: request(photos=photos, method=method))

    def clear():
        camera.clear()
        render()

    methods = row([('GENERAL', lambda: choose('GENERAL')), ('ECE 361', lambda: choose('ECE 361'))])
    take, send = row([('ADD PHOTO', add), ('SOLVE ALL', solve)])
    row([('CLEAR PHOTOS', clear)])

    def render():
        count = len(camera.photos)
        status.config(text=f'{camera.method}    •    {count} / 3 photos')
        for i, button in enumerate(methods):
            button.config(state='disabled' if camera.busy else 'normal',
                          relief='sunken' if i == (camera.method == 'ECE 361') else 'raised')
        take.config(state='disabled' if camera.busy or count >= 3 else 'normal')
        send.config(state='disabled' if camera.busy or not count else 'normal')
        info = {'capture': 'Taking photo…', 'solve': 'Reading all photos…'}.get(camera.busy)
        text = camera.answer or (f'Photo {count} captured.\n\n' if count else '') + help_text
        display(info or ((camera.message + '\n\n' if camera.message else '') + text))
    refresh = render
    actions.update(PHOTO=add, ENTER=solve, CLEAR=clear, LEFT=lambda: choose('GENERAL'),
                   RIGHT=lambda: choose('ECE 361'))
    render()


def show_ai():
    global current_screen, refresh
    clear_screen()
    current_screen = 'ai'
    ai.expire()
    bar('ASK AI')
    question = tk.Text(content, font=('Arial', -18), height=3, wrap='word', padx=7, pady=6)
    question.pack(fill='x', padx=10, pady=4)
    question.insert('1.0', draft)

    def remember(event=None):
        global draft
        draft = question.get('1.0', 'end-1c')
        question.edit_modified(False)
    question.edit_modified(False)
    question.bind('<<Modified>>', remember)
    display = output()

    def ask():
        remember()
        prompt = draft.strip()
        if prompt:
            background(ai, 'ask', lambda: request(question=prompt))

    def clear():
        ai.clear()
        question.delete('1.0', 'end')
        remember()
        render()

    def type_value(s):
        if s == 'DEL':
            question.delete('insert-1c', 'insert')
        else:
            question.insert('insert', s)
        question.see('insert')
        remember()

    keyboard = tk.Frame(content, bg='#151515')

    def toggle():
        if keyboard.winfo_manager():
            keyboard.pack_forget()
        else:
            keyboard.pack(fill='x', padx=5, pady=3)
    ask_btn, _, _ = row([('ASK AI', ask), ('KEYS', toggle), ('CLEAR', clear)])
    for j, chars in enumerate(['1234567890', 'qwertyuiop', 'asdfghjkl?', 'zxcvbnm.-+', ['Space','⌫','/','*','=','(',')',',','^','%']]):
        for i, char in enumerate(chars):
            keyboard.grid_columnconfigure(i, weight=1, uniform='key')
            val = {'Space': ' ', '⌫': 'DEL'}.get(char, char)
            tk.Button(keyboard, text=char, width=1, font=('Arial', -12 if char == 'Space' else -17),
                      command=lambda v=val: type_value(v)).grid(row=j, column=i, sticky='nsew', ipady=3)

    def render():
        ask_btn.config(state='disabled' if ai.busy else 'normal')
        display('Thinking…' if ai.busy else ai.message or ai.answer or
                'Tap KEYS to type. ASK AI sends your question to OpenAI.')
    refresh = render
    actions.update(ENTER=ask, CLEAR=clear, ALPHA=toggle, TYPE=type_value,
                   LEFT=lambda: question.mark_set('insert','insert-1c'),
                   RIGHT=lambda: question.mark_set('insert','insert+1c'))
    render()


# ESP32 PHYSICAL KEYPAD
# =========================================================

esp32_key_queue = queue.Queue()


def handle_esp32_key(message):
    if message == "KEY:UP":
        if active_scroll_widget is not None:
            active_scroll_widget.yview_scroll(-3, "units")
        return

    if message == "KEY:DOWN":
        if active_scroll_widget is not None:
            active_scroll_widget.yview_scroll(3, "units")
        return

    key = message.removeprefix("KEY:")
    if key in actions and key != "TYPE":
        actions[key]()
        return
    if key == "CALC":
        show_calc()
        return
    if key == "STATS":
        show_formula_sheet("PROBABILITY")
        return
    if key == "APPS":
        show_engineering()
        return

    # Mode / navigation keys
    if message == "KEY:HOME":
        show_home()
        return

    if message == "KEY:AI":
        show_ai()
        return

    if message == "KEY:CAMERA":
        show_camera()
        return

    if message == "KEY:ENG":
        show_engineering()
        return

    if key == "BACK":
        if current_screen == "calc":
            backspace()
        elif current_screen == "formula":
            show_engineering()
        elif current_screen in ("ai", "camera", "engineering"):
            show_home()
        return

    if current_screen == "home" and (key.isdigit() or key == "ENTER"):
        show_calc()
        if key == "ENTER":
            return
    if current_screen == "calc":
        global shifted
        if key == "SHIFT":
            shifted = not shifted
            return
        if shifted:
            shifted = False
            if key == "SQUARE":
                insert_value("sqrt(")
                return
            if key == "POW":
                insert_value("pi")
                return
        if key == "COMMA":
            return
        if key == "ENTER":
            calculate()
            return
        if key == "ANGLE":
            toggle_angle()
            return
        if key == "CLEAR":
            clear_calc()
            return
    elif current_screen != "ai":
        return

    # Calculator entry keys
    key_map = {
        "KEY:7": "7",
        "KEY:8": "8",
        "KEY:9": "9",
        "KEY:DIV": "÷",

        "KEY:4": "4",
        "KEY:5": "5",
        "KEY:6": "6",
        "KEY:MUL": "×",

        "KEY:1": "1",
        "KEY:2": "2",
        "KEY:3": "3",
        "KEY:SUB": "-",

        "KEY:0": "0",
        "KEY:DOT": ".",
        "KEY:ADD": "+",

        "KEY:LPAREN": "(",
        "KEY:RPAREN": ")",
        "KEY:SQRT": "sqrt(",
        "KEY:POW": "^",

        "KEY:SIN": "sin(",
        "KEY:COS": "cos(",
        "KEY:TAN": "tan(",
        "KEY:LOG": "log(",
        "KEY:LN": "ln(",
        "KEY:PI": "pi",
        "KEY:E": "e",
        "KEY:INV": "^(-1)", "KEY:SQUARE": "^2", "KEY:NEG": "-",
        "KEY:X": "x", "KEY:COMMA": ","
    }

    value = key_map.get(message)

    if value is not None:
        if current_screen == "ai":
            actions["TYPE"](value)
        else:
            insert_value(value)


def read_key(port):
    frame = port.read_until(size=64)
    if not frame.endswith(b'\n'):
        return None
    try:
        line = frame.decode('ascii').rstrip('\r\n')
    except UnicodeDecodeError:
        return None
    if line.startswith('KEY:') and line[4:].isalnum():
        return line
    return None


def esp32_serial_worker():
    configured = setting("KEYPAD_PORT")
    ports = [configured] if configured else ["/dev/ttyACM0", "/dev/ttyUSB0"]

    while True:
        connection = None

        for port in ports:
            try:
                connection = serial.Serial(
                    port,
                    115200,
                    timeout=1
                )
                break
            except Exception:
                pass

        if connection is None:
            time.sleep(2)
            continue

        try:
            while True:
                line = read_key(connection)
                if line:
                    esp32_key_queue.put(line)

        except Exception:
            try:
                connection.close()
            except Exception:
                pass

            time.sleep(2)


def poll_esp32_keys():
    try:
        while True:
            message = esp32_key_queue.get_nowait()
            handle_esp32_key(message)

    except queue.Empty:
        pass

    root.after(50, poll_esp32_keys)


# =========================================================
# START
# =========================================================

if __name__ == "__main__":
    show_home()
    tick()
    threading.Thread(target=esp32_serial_worker, daemon=True).start()
    poll_esp32_keys()
    root.mainloop()
