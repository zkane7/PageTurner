import logging

import fitz
from PySide6.QtGui import QWheelEvent
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QWidget,
    QGraphicsScene,
    QGraphicsPixmapItem,
    QHBoxLayout,
)

from graphicsview import AnnotationView
from annotations import AnnotationManager
from cache import PageCache
from PySide6.QtGui import QPainterPath, QPen
from PySide6.QtWidgets import QGraphicsPathItem
from PySide6.QtWidgets import QGraphicsItemGroup
class PDFViewer(QWidget):

    def __init__(self):
        super().__init__()

        self.drawing_enabled = False
        self.current_path = None
        self.current_item = None
        self.current_points = []

        self.document = None
        self.current_page = 0

        self.cache = PageCache(
            max_pages=10,
            zoom=3.0
        )

        self.scene = QGraphicsScene()

        self.view = AnnotationView(
            self.scene
        )

        self.view.setAlignment(
            Qt.AlignCenter
        )

        self.view.setBackgroundBrush(
            Qt.black
        )

        self.left_page_item = QGraphicsPixmapItem()
        self.right_page_item = QGraphicsPixmapItem()

        self.left_page_item.setZValue(0)
        self.right_page_item.setZValue(0)

        self.annotation_layer = QGraphicsItemGroup()
        self.annotation_layer.setZValue(10)

        self.scene.addItem(
            self.left_page_item
        )

        self.scene.addItem(
            self.right_page_item
        )

        self.scene.addItem(
            self.annotation_layer
        )

        self.view.set_annotation_layer(
            self.annotation_layer
        )

        self.view.stroke_finished.connect(
            self.stroke_finished
        )

        layout = QHBoxLayout()

        layout.addWidget(
            self.view
        )

        self.setLayout(
            layout
        )

        self.annotations = AnnotationManager()


    def load_pdf(self, filename):

        logging.info(
            f"Loading PDF {filename}"
        )

        self.document = fitz.open(
            filename
        )

        self.annotations.set_document(
            filename
        )

        self.cache.set_document(
            self.document
        )

        self.current_page = 0

        self.render_pages()


    def render_pages(self):

        self.clear_annotation_layer()

        self.display_page(
            self.current_page,
            self.left_page_item
        )

        self.display_page(
            self.current_page + 1,
            self.right_page_item
        )

        self.display_page(
            self.current_page,
            self.left_page_item
        )

        self.display_page(
            self.current_page + 1,
            self.right_page_item
        )

        self.scene.setSceneRect(
            self.scene.itemsBoundingRect()
        )

        self.fit_pages()

        self.cache.preload(
            self.current_page
        )

        self.load_visible_annotations()

    def display_page(
        self,
        page_number,
        item
    ):

        pixmap = self.cache.get_page(
            page_number
        )

        if pixmap is None:
            item.setPixmap(
                QPixmap()
            )
            return

        item.setPixmap(
            pixmap
        )

        if item == self.left_page_item:

            item.setPos(
                0,
                0
            )

        else:

            item.setPos(
                pixmap.width(),
                0
            )
        

    def fit_pages(self):

        self.view.fitInView(
            self.scene.itemsBoundingRect(),
            Qt.KeepAspectRatio
        )


    def next_page(self):

        if not self.document:
            return

        if self.current_page + 2 < len(self.document):

            self.current_page += 2

            self.render_pages()


    def previous_page(self):

        if self.current_page >= 2:

            self.current_page -= 2

            self.render_pages()


    def go_to_page(self, page_number):

        if not self.document:
            return

        page = page_number - 1

        page = max(
            0,
            min(
                page,
                len(self.document)-1
            )
        )

        if page % 2:
            page -= 1

        self.current_page = page

        self.render_pages()
    
    
    def wheelEvent(self, event):

        if event.modifiers() & Qt.ControlModifier:

            delta = event.angleDelta().y()

            if delta > 0:
                factor = 1.15
            else:
                factor = 0.85

            self.view.scale(
                factor,
                factor
            )

            event.accept()

        else:
            super().wheelEvent(event)

    def reset_zoom(self):

        self.view.resetTransform()

        self.view.fitInView(
            self.scene.itemsBoundingRect(),
            Qt.KeepAspectRatio
        )

    def enable_drawing(self, enabled=True):

        self.drawing_enabled = enabled


    def clear_annotation_layer(self):

        for item in self.annotation_layer.childItems():

            self.annotation_layer.removeFromGroup(
                item
            )

            self.scene.removeItem(
                item
            )


    def stroke_finished(self, points):

        # Determine which page the stroke belongs to
        page = self.get_page_from_scene_points(
            points
        )

        if page is None:
            return

        self.annotations.add_stroke(
            page,
            points
        )

        self.annotations.save()

        logging.info(
            f"Saved stroke to page {page + 1}"
        )

    def get_page_from_scene_points(self, points):

        if not points:
            return None

        x, y = points[0]

        left_rect = (
            self.left_page_item
            .sceneBoundingRect()
        )

        right_rect = (
            self.right_page_item
            .sceneBoundingRect()
        )

        if left_rect.contains(
            x,
            y
        ):
            return self.current_page


        if right_rect.contains(
            x,
            y
        ):
            return self.current_page + 1


        return None

    def load_visible_annotations(self):

        self.clear_annotation_layer()

        self.draw_annotations_for_page(
            self.current_page
        )

        self.draw_annotations_for_page(
            self.current_page + 1
        )



    def draw_annotations_for_page(self, page):

        annotations = (
            self.annotations
            .get_page_annotations(page)
        )

        for annotation in annotations:

            if annotation["type"] != "stroke":
                continue

            path = QPainterPath()

            points = annotation["points"]

            if not points:
                continue

            path.moveTo(
                points[0][0],
                points[0][1]
            )

            for x, y in points[1:]:

                path.lineTo(
                    x,
                    y
                )

            item = QGraphicsPathItem(
                path
            )

            item.setPen(
                QPen(
                    Qt.red,
                    3
                )
            )

            self.annotation_layer.addToGroup(
                item
            )