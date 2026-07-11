import logging
import threading
import time

import mido

from PySide6.QtCore import QObject, Signal


class MIDIManager(QObject):
    """
    Handles MIDI input in a background thread.

    Emits:
        page_turn()
        midi_learned()
    """

    page_turn = Signal()
    midi_learned = Signal(dict)

    def __init__(self, settings):
        super().__init__()

        self.settings = settings

        self.running = False
        self.thread = None

        self.input_port = None

        self.learning = False

        self.learn_timeout = 10

        self.pedal_down = False
        self.last_trigger_time = 0

    # --------------------------------------------------
    # Device handling
    # --------------------------------------------------

    def list_devices(self):

        try:
            return mido.get_input_names()

        except Exception:
            logging.exception(
                "Could not list MIDI devices"
            )

            return []

    def start(self):

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self._worker,
            daemon=True
        )

        self.thread.start()

        logging.info(
            "MIDI thread started"
        )

    def stop(self):

        self.running = False

        if self.input_port:
            self.input_port.close()


    def _worker(self):

        devices = self.list_devices()

        if not devices:
            logging.warning(
                "No MIDI devices found"
            )
            return

        device = devices[0]

        logging.info(
            f"Opening MIDI device: {device}"
        )

        try:

            with mido.open_input(device) as port:

                self.input_port = port

                while self.running:

                    for msg in port.iter_pending():

                        self._process_message(
                            msg
                        )

                    time.sleep(
                        0.005
                    )

        except Exception:

            logging.exception(
                "MIDI failure"
            )


    # --------------------------------------------------
    # MIDI processing
    # --------------------------------------------------

    def _process_message(self, msg):

        if msg.type != "control_change":
            return


        controller = msg.control
        value = msg.value
        channel = msg.channel


        # MIDI learn mode
        if self.learning:

            self.learning = False

            mapping = {
                "type": "control_change",
                "channel": channel,
                "controller": controller,
                "threshold": 64,
                "debounce_ms": 300
            }

            logging.info(
                f"MIDI learned: {mapping}"
            )

            self.midi_learned.emit(
                mapping
            )

            return


        midi = self.settings.get_midi()


        if not midi.get("enabled", False):
            return


        if controller != midi["controller"]:
            return


        if channel != midi["channel"]:
            return


        self._handle_pedal(value)


    # --------------------------------------------------
    # Pedal logic
    # --------------------------------------------------

    def _handle_pedal(self, value):

        midi = self.settings.get_midi()

        threshold = midi.get(
            "threshold",
            64
        )

        debounce = midi.get(
            "debounce_ms",
            300
        )


        now = time.time() * 1000


        pressed = value >= threshold


        # Press event
        if pressed:

            if self.pedal_down:
                return


            if now - self.last_trigger_time < debounce:
                return


            self.pedal_down = True

            self.last_trigger_time = now


            logging.info(
                "Pedal press -> page turn"
            )

            self.page_turn.emit()


        # Release event
        else:

            self.pedal_down = False


    # --------------------------------------------------
    # MIDI Learn
    # --------------------------------------------------

    def begin_learning(self):

        logging.info(
            "Waiting for MIDI input..."
        )

        self.learning = True