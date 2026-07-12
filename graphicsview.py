from PySide6.QtCore import Signal
from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsView, QGraphicsPathItem
from PySide6.QtCore import Qt


class AnnotationView(QGraphicsView):

    stroke_finished = Signal(list)

    def __init__(self, scene):
        super().__init__(scene)

        self.drawing_enabled = False

        self.path = None
        self.item = None
        self.points = []


    def enable_drawing(self, enabled):

        self.drawing_enabled = enabled


    def mousePressEvent(self, event):

        if not self.drawing_enabled:
            return super().mousePressEvent(event)

        pos = self.mapToScene(
            event.position().toPoint()
        )

        self.points = [
            [
                pos.x(),
                pos.y()
            ]
        ]

        self.path = QPainterPath()

        self.path.moveTo(
            pos
        )

        self.item = QGraphicsPathItem(
            self.path
        )

        self.item.setPen(
            QPen(
                Qt.red,
                3
            )
        )

        if self.annotation_layer:
            self.annotation_layer.addToGroup(
                self.item
            )
        else:
            self.scene().addItem(
                self.item
            )
    

    def set_annotation_layer(self, layer):
        self.annotation_layer = layer


    def mouseMoveEvent(self, event):

        if not self.drawing_enabled:
            return super().mouseMoveEvent(event)

        if self.path is None:
            return

        pos = self.mapToScene(
            event.position().toPoint()
        )

        self.path.lineTo(
            pos
        )

        self.item.setPath(
            self.path
        )

        self.points.append(
            [
                pos.x(),
                pos.y()
            ]
        )


    def mouseReleaseEvent(self, event):

        if not self.drawing_enabled:
            return super().mouseReleaseEvent(event)

        if self.points:

            self.stroke_finished.emit(
                self.points
            )

        self.path = None
        self.item = None
        self.points = []