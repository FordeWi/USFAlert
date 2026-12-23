import sys

import FreeSimpleGUI as sg
import subprocess
from threading import Thread
from queue import Queue, Empty

column1_layout = [
    [sg.Button("Start Bot", key="-Start-")], [sg.Button("Stop Bot", key="-Stop-", disabled=True)]
]
column2_layout = [
    [sg.Multiline(key="-Output-", size=(20,10))]
]

layout = [
    [sg.Column(column1_layout), sg.Column(column2_layout)]
]
window = sg.Window("Bot GUI", layout, resizable=True)

bot_on = False
bot_out = ""

def toggle(key):
    if window[key].Disabled:
        window[key].update(disabled=False)
    elif not window[key].Disabled:
        window[key].update(disabled=True)
def enqueue_output(out, queue):
    for line in iter(out.readline, ""):
        queue.put(line)
    queue.put("")
    out.close()

while True: # event loop
    event, values = window.read(timeout=200)

    match event:
        case '-Start-':
            bot_proc = subprocess.Popen(
                [sys.executable, "-u", "main.py"], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            q = Queue()
            t = Thread(target=enqueue_output, args=(bot_proc.stdout, q))
            t.daemon = True # kill thread if/when bot dies
            t.start()

            bot_on = True
            toggle("-Start-")
            toggle("-Stop-")

        case '-Stop-':
            bot_proc.terminate()
            bot_on = False
            toggle("-Start-")
            toggle("-Stop-")

        case sg.WIN_CLOSED:
            if bot_on:
                bot_proc.terminate()
            break

    if bot_on:
        try:
            line = q.get_nowait()  # or q.get(timeout=.1)
        except Empty:
            "Empty"
            # print('no output yet')
        else:  # got line
            if line != "": # line actually exists
                bot_out += line
            else:
                bot_on = False
                toggle("-Start-")
                toggle("-Stop-")
                if bot_proc.wait() == 0:
                    bot_out += "Bot Successful! Check USF class listing and update params.txt."
                else:
                    bot_out += "Error - Bot has crashed, try again."

            window['-Output-'].update(bot_out)
            window['-Output-'].set_vscroll_position(1.0) # set to bottom scrolling

window.close()