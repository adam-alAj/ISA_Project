"""Accessible, HiDPI-aware QGraphicsView map with simulation overlays."""
from __future__ import annotations

from collections.abc import Callable
from time import perf_counter

import numpy as np
from PySide6.QtCore import QPoint, QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QImage, QPainter, QPaintEvent, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsScene, QGraphicsView

from src.app.theme.map_palette import CANVAS_COLORS, MAP_STATES, OCCUPANCY_TO_STATE

PALETTE = {index: QColor(MAP_STATES[state]["color"]) for index, state in OCCUPANCY_TO_STATE.items()}


class MapCanvas(QGraphicsView):
    """Paint occupancy and overlays in scene coordinates on a graphics view."""
    cell_clicked = Signal(tuple)

    def __init__(self, parent=None):
        self._scene = QGraphicsScene()
        super().__init__(self._scene, parent)
        self.setMinimumSize(480, 360)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setRenderHint(QPainter.RenderHint.Antialiasing, False)
        self.setBackgroundBrush(QColor(CANVAS_COLORS["background"]))
        self.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.grid = None
        self.start = self.goal = self.robot = None
        self.cleaned = np.zeros((0, 0), dtype=bool)
        self.explored: set[tuple[int, int]] = set()
        self.frontier: set[tuple[int, int]] = set()
        self._base_image = QImage()
        self._cleaned_image = QImage()
        self._explored_image = QImage()
        self._frontier_image = QImage()
        self._cleaned_tile = self._make_overlay_tile("cleaned")
        self._explored_tile = self._make_overlay_tile("explored")
        self._frontier_tile = self._make_overlay_tile("frontier")
        self.path: tuple[tuple[int, int], ...] = ()
        self.pick_mode = "none"
        self.show_grid = True
        self._zoom = 1.0
        self._pan_origin: QPoint | None = None
        self._paint_timing_callback = None

    def set_paint_timing_callback(self, callback: Callable[[float], None] | None) -> None:
        """Set an optional callback receiving this view's paint duration in ms."""
        self._paint_timing_callback = callback

    def paintEvent(self, event: QPaintEvent) -> None:
        callback = self._paint_timing_callback
        if callback is None:
            super().paintEvent(event)
            return
        started = perf_counter()
        try:
            super().paintEvent(event)
        finally:
            callback((perf_counter() - started) * 1000)

    def set_map(self, grid, start=None, goal=None):
        incoming = None if grid is None else np.array(grid, dtype=np.uint8, copy=True)
        if (incoming is not None and self.grid is not None and incoming.shape==self.grid.shape
                and np.array_equal(incoming,self.grid)):
            self.start,self.goal=start,goal
            self.robot=start; self.cleaned=np.zeros(incoming.shape,dtype=bool)
            self.explored.clear(); self.frontier.clear(); self.path=()
            if not self._cleaned_image.isNull():self._cleaned_image.fill(Qt.GlobalColor.transparent)
            if not self._explored_image.isNull():self._explored_image.fill(Qt.GlobalColor.transparent)
            if not self._frontier_image.isNull():self._frontier_image.fill(Qt.GlobalColor.transparent)
            self.viewport().update()
            return
        self.grid = incoming
        self.start, self.goal = start, goal
        if self.grid is None:
            self.cleaned = np.zeros((0, 0), dtype=bool); self.scene().setSceneRect(QRectF(0,0,1,1))
            self._base_image=QImage(); self._cleaned_image=QImage(); self._explored_image=QImage(); self._frontier_image=QImage()
        else:
            if self.cleaned.shape != self.grid.shape: self.cleaned = np.zeros(self.grid.shape, dtype=bool)
            rows, cols = self.grid.shape; self.scene().setSceneRect(QRectF(0,0,cols,rows))
            self._build_base_image()
            self._cleaned_image=QImage(cols*8,rows*8,QImage.Format.Format_RGBA8888); self._cleaned_image.fill(Qt.GlobalColor.transparent)
            self._explored_image=QImage(cols*4,rows*4,QImage.Format.Format_RGBA8888); self._explored_image.fill(Qt.GlobalColor.transparent)
            self._frontier_image=QImage(cols*8,rows*8,QImage.Format.Format_RGBA8888); self._frontier_image.fill(Qt.GlobalColor.transparent)
            if self._zoom == 1.0: self.fitInView(self.sceneRect(), Qt.AspectRatioMode.KeepAspectRatio)
        self.explored.clear(); self.frontier.clear(); self.path = (); self.robot = start
        self.viewport().update()

    def set_overlay(self, *, cleaned=None, explored=None, frontier=None, path=None, robot=None):
        changed_any = False
        if cleaned is not None and self.grid is not None:
            new_cleaned=np.asarray(cleaned,dtype=bool)
            if new_cleaned.shape==self.grid.shape and not np.array_equal(new_cleaned,self.cleaned):
                changed=np.argwhere(new_cleaned != self.cleaned)
                removed=changed[~new_cleaned[changed[:,0],changed[:,1]]]
                added=changed[new_cleaned[changed[:,0],changed[:,1]]]
                self._update_overlay_cells(self._cleaned_image,removed,added,self._cleaned_tile,8)
                self.cleaned=np.array(new_cleaned,copy=True); changed_any = True
        if explored is not None:
            new_explored = {tuple(cell) for cell in list(explored)[-3000:]}
            if new_explored != self.explored and not self._explored_image.isNull():
                removed=self.explored-new_explored; added=new_explored-self.explored
                self._update_overlay_cells(
                    self._explored_image,removed,added,self._explored_tile,4
                )
                self.explored=new_explored; changed_any = True
        if frontier is not None:
            new_frontier = {tuple(cell) for cell in list(frontier)[-2000:]}
            if new_frontier != self.frontier and not self._frontier_image.isNull():
                removed = self.frontier - new_frontier
                added = new_frontier - self.frontier
                self._update_overlay_cells(
                    self._frontier_image,removed,added,self._frontier_tile,8
                )
                self.frontier = new_frontier
                changed_any = True
        if path is not None:
            new_path = tuple(tuple(cell) for cell in path)
            if new_path != self.path:
                self.path = new_path
                changed_any = True
        if robot is not None:
            new_robot = tuple(robot)
            if new_robot != self.robot:
                self.robot = new_robot
                changed_any = True
        if changed_any:
            self.viewport().update()

    @staticmethod
    def _make_overlay_tile(kind: str) -> np.ndarray:
        """Rasterize one overlay cue once; later map updates use NumPy batches."""
        scale = 4 if kind == "explored" else 8
        image=QImage(scale,scale,QImage.Format.Format_RGBA8888)
        image.fill(Qt.GlobalColor.transparent)
        painter=QPainter(image)
        painter.setPen(QPen(Qt.PenStyle.NoPen))
        if kind == "cleaned":
            color=QColor(MAP_STATES[kind]["color"]); color.setAlpha(150)
            painter.setBrush(color); painter.drawEllipse(QRectF(2,2,4,4))
        elif kind == "explored":
            painter.setBrush(QColor(MAP_STATES[kind]["color"]))
            painter.drawEllipse(QRectF(1,1,2,2))
        else:
            painter.setPen(QPen(QColor(MAP_STATES[kind]["color"]),1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolygon(QPolygonF((QPointF(4,1),QPointF(7,4),QPointF(4,7),QPointF(1,4))))
        painter.end()
        return np.frombuffer(image.bits(),dtype=np.uint8).reshape(scale,scale,4).copy()

    @staticmethod
    def _update_overlay_cells(image: QImage, removed, added, tile: np.ndarray, scale: int) -> None:
        """Clear and paint many tile-sized cells with vectorized image writes."""
        pixels=np.frombuffer(image.bits(),dtype=np.uint8).reshape(image.height(),image.width(),4)
        offsets=np.arange(scale,dtype=np.intp)
        if len(removed):
            cells=np.asarray(tuple(removed),dtype=np.intp).reshape(-1,2)
            rows=cells[:,0,None,None]*scale+offsets[None,:,None]
            cols=cells[:,1,None,None]*scale+offsets[None,None,:]
            pixels[rows,cols]=0
        if len(added):
            cells=np.asarray(tuple(added),dtype=np.intp).reshape(-1,2)
            rows=cells[:,0,None,None]*scale+offsets[None,:,None]
            cols=cells[:,1,None,None]*scale+offsets[None,None,:]
            pixels[rows,cols]=tile

    def _build_base_image(self):
        rows,cols=self.grid.shape; scale=8
        image=QImage(cols*scale,rows*scale,QImage.Format.Format_RGB32)
        painter=QPainter(image)
        for r in range(rows):
            for c in range(cols):
                state=int(self.grid[r,c]); cell=QRectF(c*scale,r*scale,scale,scale)
                painter.fillRect(cell,PALETTE.get(state,PALETTE[2]))
                if state==1:
                    painter.setPen(QPen(QColor(CANVAS_COLORS["wall_hatch"]),1)); painter.drawLine(c*scale,r*scale,(c+1)*scale,(r+1)*scale); painter.drawLine((c+1)*scale,r*scale,c*scale,(r+1)*scale)
                elif state==0:
                    # A restrained centre dot gives FREE cells a non-colour cue.
                    painter.setPen(QPen(QColor(CANVAS_COLORS["free_dot"]),1)); painter.drawPoint(c*scale+scale//2,r*scale+scale//2)
                elif state==2:
                    painter.setPen(QPen(QColor(CANVAS_COLORS["door_stripe"]),1)); painter.drawLine(c*scale,(r+1)*scale,(c+1)*scale,r*scale)
                elif state==3:
                    painter.setPen(QPen(QColor(CANVAS_COLORS["unknown_stripe"]),1.5)); painter.drawLine(c*scale+2,r*scale+4,(c+1)*scale-2,r*scale+4)
        painter.end(); self._base_image=image

    def render_content(self, width: int, height: int, *, include_marker_labels: bool = True) -> QImage:
        """Render map content at an exact pixel size without widget chrome.

        This is also used for DPI-independent golden images; it invokes the
        same cached occupancy and overlay painting used by the live view.
        """
        image = QImage(width, height, QImage.Format.Format_RGBA8888)
        image.fill(QColor(CANVAS_COLORS["background"]))
        if self.grid is None:
            return image
        rows, cols = self.grid.shape
        scene_rect = QRectF(0, 0, cols, rows)
        painter = QPainter(image)
        painter.scale(width / cols, height / rows)
        show_grid = self.show_grid
        show_labels = getattr(self, "show_marker_labels", True)
        self.show_grid = False  # Fixed scale makes optional grid spacing ambiguous.
        self.show_marker_labels = include_marker_labels
        try:
            self.drawBackground(painter, scene_rect)
            self.drawForeground(painter, scene_rect)
        finally:
            self.show_grid = show_grid
            self.show_marker_labels = show_labels
            painter.end()
        return image

    def set_pick_mode(self, mode: str):
        self.pick_mode = mode
        self.setCursor(Qt.CursorShape.CrossCursor if mode != "none" else Qt.CursorShape.ArrowCursor)

    def drawBackground(self, painter: QPainter, rect: QRectF):
        painter.fillRect(rect, QColor(CANVAS_COLORS["background"]))
        if self.grid is None:
            painter.setPen(QColor(CANVAS_COLORS["empty_text"])); painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, "Load a map to begin")
            return
        rows,cols=self.grid.shape; scene=QRectF(0,0,cols,rows)
        painter.drawImage(scene,self._base_image)
        if self.show_grid and self.transform().m11() >= 5:
            painter.setPen(QPen(QColor(80,90,100,35),.015))
            for r in range(rows+1):painter.drawLine(QPointF(0,r),QPointF(cols,r))
            for c in range(cols+1):painter.drawLine(QPointF(c,0),QPointF(c,rows))

    def drawForeground(self,painter:QPainter,rect:QRectF):
        if self.grid is None:return
        painter.save(); scene=QRectF(0,0,self.grid.shape[1],self.grid.shape[0])
        if not self._cleaned_image.isNull():painter.drawImage(scene,self._cleaned_image)
        if not self._explored_image.isNull():painter.drawImage(scene,self._explored_image)
        if not self._frontier_image.isNull():painter.drawImage(scene,self._frontier_image)
        if self.path:
            painter.setPen(QPen(QColor(CANVAS_COLORS["route"]),.45,Qt.PenStyle.SolidLine,Qt.PenCapStyle.RoundCap))
            points=QPolygonF([QPointF(c+.5,r+.5) for r,c in self.path])
            if len(points) > 1:
                painter.drawPolyline(points)
        self._marker(painter,self.start,"S",QColor(MAP_STATES["start"]["color"]),False)
        self._marker(painter,self.goal,"G",QColor(MAP_STATES["frontier"]["color"]),False)
        self._marker(painter,self.robot,"R",QColor(MAP_STATES["robot"]["color"]),True)
        painter.restore()

    def _marker(self,painter,cell,label,color,circle):
        if cell is None:return
        r,c=cell; rect=QRectF(c+.12,r+.12,.76,.76)
        painter.setPen(QPen(QColor(CANVAS_COLORS["marker_text"]),.06)); painter.setBrush(color)
        if circle:painter.drawEllipse(rect)
        else:painter.drawRect(rect)
        if getattr(self, "show_marker_labels", True):
            font=QFont("Segoe UI"); font.setWeight(QFont.Weight.Bold); font.setPointSizeF(.38); painter.setFont(font); painter.setPen(QColor(CANVAS_COLORS["marker_text"]))
            painter.drawText(rect,Qt.AlignmentFlag.AlignCenter,label)

    def mousePressEvent(self,event):
        if event.button()==Qt.MouseButton.MiddleButton:
            self._pan_origin=event.position().toPoint(); self.setCursor(Qt.CursorShape.ClosedHandCursor); return
        if event.button()==Qt.MouseButton.LeftButton and self.pick_mode!="none" and self.grid is not None:
            p=self.mapToScene(event.position().toPoint()); c=int(np.floor(p.x())); r=int(np.floor(p.y()))
            rows,cols=self.grid.shape
            if 0<=r<rows and 0<=c<cols:self.cell_clicked.emit((r,c))
        super().mousePressEvent(event)

    def mouseMoveEvent(self,event):
        if self._pan_origin is not None and event.buttons() & Qt.MouseButton.MiddleButton:
            point=event.position().toPoint(); delta=point-self._pan_origin
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value()-delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value()-delta.y()); self._pan_origin=point; return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self,event):
        if event.button()==Qt.MouseButton.MiddleButton:self._pan_origin=None; self.setCursor(Qt.CursorShape.ArrowCursor)
        super().mouseReleaseEvent(event)

    def wheelEvent(self,event):
        factor=1.15 if event.angleDelta().y()>0 else 1/1.15
        if .25 <= self._zoom*factor <= 8:
            self._zoom*=factor; self.scale(factor,factor)
