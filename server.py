import os
import sys
import json
import threading
import tornado.ioloop
import tornado.web
import tornado.websocket
from PyQt5.QtWidgets import QApplication, QWidget
from PyQt5.QtCore import Qt, QObject, pyqtSignal, QPoint
from PyQt5.QtGui import QPainter, QPen, QColor, QPixmap

PORT = 3584

# Signal object to safely communicate between Tornado thread and PyQt GUI thread
class Communicate(QObject):
    draw_signal = pyqtSignal(float, float, str, float, bool)
    clear_signal = pyqtSignal()

comm = Communicate()

class SignalingHandler(tornado.websocket.WebSocketHandler):
    def check_origin(self, origin):
        return True

    def open(self):
        print("WebSocket connected from client")

    def on_message(self, message):
        try:
            data = json.loads(message)
            if data.get('type') == 'clear':
                comm.clear_signal.emit()
            elif data.get('type') == 'draw':
                comm.draw_signal.emit(
                    float(data['x']),
                    float(data['y']),
                    data['color'],
                    float(data['size']),
                    bool(data['isNewStroke'])
                )
        except Exception as e:
            print(f"Error handling message: {e}")

    def on_close(self):
        print("WebSocket closed")

class NoCacheStaticFileHandler(tornado.web.StaticFileHandler):
    def set_extra_headers(self, path):
        self.set_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')

def make_app():
    return tornado.web.Application([
        (r"/ws", SignalingHandler),
        (r"/(.*)", NoCacheStaticFileHandler, {
            "path": os.path.join(os.path.dirname(__file__), "public"),
            "default_filename": "index.html"
        }),
    ])

def run_tornado():
    app = make_app()
    app.listen(PORT)
    print(f"Server starting on http://0.0.0.0:{PORT}")
    # We need a new IOLoop for this thread
    tornado.ioloop.IOLoop.current().start()

class Overlay(QWidget):
    def __init__(self):
        super().__init__()
        self.initUI()
        
        # Connect signals
        comm.draw_signal.connect(self.on_draw)
        comm.clear_signal.connect(self.on_clear)
        
        self.last_point = None

    def initUI(self):
        # Make the window frameless, stay on top, and transparent for input
        self.setWindowFlags(
            Qt.FramelessWindowHint | 
            Qt.WindowStaysOnTopHint | 
            Qt.WindowTransparentForInput |
            Qt.Tool
        )
        # Make background transparent
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Maximize to full screen
        screen = QApplication.primaryScreen()
        geometry = screen.geometry()
        self.setGeometry(geometry)
        
        # Create a pixmap to draw on
        self.canvas = QPixmap(self.size())
        self.canvas.fill(Qt.transparent)
        
        self.show()

    def on_draw(self, nx, ny, color_str, nsize, is_new_stroke):
        # Convert normalized coordinates to actual screen coordinates
        x = int(nx * self.width())
        y = int(ny * self.height())
        current_point = QPoint(x, y)
        
        # Convert normalized size back to pixels
        size = int(nsize * self.width())
        if size < 1:
            size = 1
        
        painter = QPainter(self.canvas)
        painter.setRenderHint(QPainter.Antialiasing, True)
        
        if color_str == 'erase':
            # PyQt5 erasing on a transparent pixmap requires CompositionMode_Clear
            painter.setCompositionMode(QPainter.CompositionMode_Clear)
            pen = QPen(Qt.transparent, size * 3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
        else:
            color = QColor(color_str)
            pen = QPen(color, size, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
            
        painter.setPen(pen)
        
        if is_new_stroke or self.last_point is None:
            painter.drawPoint(current_point)
        else:
            painter.drawLine(self.last_point, current_point)
            
        self.last_point = current_point
        painter.end()
        self.update()

    def on_clear(self):
        self.canvas.fill(Qt.transparent)
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.drawPixmap(0, 0, self.canvas)

if __name__ == "__main__":
    # Start Tornado server in a background thread
    tornado_thread = threading.Thread(target=run_tornado, daemon=True)
    tornado_thread.start()

    # Start PyQt Application
    app = QApplication(sys.argv)
    overlay = Overlay()
    sys.exit(app.exec_())
