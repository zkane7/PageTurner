import json
import logging

from PySide6.QtCore import QPointF
from PySide6.QtGui import QPen
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtGui import QPainterPath


class AnnotationManager:
    """
    Manages annotations independently from PDF rendering.

    Coordinates are stored in PDF page coordinates.
    """

    def __init__(self):

        self.annotations = {}

        self.current_pdf = None


    def set_document(self, filename):

        self.current_pdf = filename

        self.annotations = {}

        self.load()


    def add_stroke(
        self,
        page,
        points
    ):

        if page not in self.annotations:
            self.annotations[page] = []

        self.annotations[page].append(
            {
                "type": "stroke",
                "points": points
            }
        )


    def get_page_annotations(
        self,
        page
    ):

        return self.annotations.get(
            page,
            []
        )


    def save(self):

        if not self.current_pdf:
            return

        filename = (
            self.current_pdf
            + ".annotations.json"
        )

        try:

            with open(
                filename,
                "w",
                encoding="utf-8"
            ) as f:

                json.dump(
                    self.annotations,
                    f,
                    indent=4
                )

            logging.info(
                "Annotations saved"
            )

        except Exception:

            logging.exception(
                "Failed saving annotations"
            )


    def load(self):

        filename = (
            self.current_pdf
            + ".annotations.json"
        )

        try:

            with open(
                filename,
                "r",
                encoding="utf-8"
            ) as f:

                self.annotations = json.load(
                    f
                )

            logging.info(
                "Annotations loaded"
            )

        except FileNotFoundError:

            pass

        except Exception:

            logging.exception(
                "Failed loading annotations"
            )