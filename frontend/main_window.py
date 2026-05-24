import os, sys, uuid
from datetime import datetime
from dataclasses import dataclass
from typing import Optional
from pathlib import Path

# Add parent directory to path for backend imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
    QTextEdit, QPlainTextEdit, QStatusBar, QMessageBox, QLabel)
from PyQt5.QtCore import Qt, pyqtSignal, pyqtSlot, QThread
from PyQt5.QtGui import QFont, QTextCursor

from sentiment_analyzer import SentimentAnalyzer
from analytics_dashboard import AnalyticsDashboard

@dataclass
class Message:
    id: str
    sender: str
    content: str
    timestamp: datetime
    sentiment: Optional[str] = None
    sentiment_confidence: Optional[float] = None

class ChatSession:
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.messages = []
        self.created = datetime.now()

    def add_message(self, sender: str, content: str):
        msg = Message(str(uuid.uuid4()), sender, content, datetime.now())
        self.messages.append(msg)
        return msg

class StreamingThread(QThread):
    token_received = pyqtSignal(str, bool, str)

    def __init__(self, backend, message_text: str):
        super().__init__()
        self.backend = backend
        self.message_text = message_text

    def run(self):
        try:
            self.backend.on_token_received(lambda t, c, e: self.token_received.emit(t, c, e))
            self.backend.send_message(self.message_text)
        except Exception as e:
            self.token_received.emit("", True, str(e))

class SentimentThread(QThread):
    sentiment_analyzed = pyqtSignal(str, str, float)

    def __init__(self, analyzer, message_id: str, text: str):
        super().__init__()
        self.analyzer = analyzer
        self.message_id = message_id
        self.text = text

    def run(self):
        label, conf = self.analyzer.analyze(self.text)
        self.sentiment_analyzed.emit(self.message_id, label, conf)

class MainWindow(QMainWindow):
    token_received_signal = pyqtSignal(str, bool, str)
    sentiment_analyzed_signal = pyqtSignal(str, str, float)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Chat Desktop")
        self.setGeometry(100, 100, 900, 700)
        
        self.chat_session = ChatSession()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.backend = None
        self.current_ai_message_id = None
        self.dashboard_window = None
        self.streaming_thread = None
        self.sentiment_thread = None
        
        # Initialize Python backend
        try:
            from backend.chat_backend_python import ChatBackend
            api_key = os.getenv("OPENAI_API_KEY", "")
            self.backend = ChatBackend(api_key) if api_key else None
            print("[OK] Backend initialized")
        except ImportError as e:
            print(f"Backend initialization error: {e}")

        self.setup_ui()
        self.token_received_signal.connect(self.on_token_received)
        self.sentiment_analyzed_signal.connect(self.on_sentiment_analyzed)

    def setup_ui(self):
        w = QWidget()
        self.setCentralWidget(w)
        layout = QVBoxLayout()
        w.setLayout(layout)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Courier", 10))
        layout.addWidget(QLabel("Chat:"))
        layout.addWidget(self.chat_display)

        self.input_field = QPlainTextEdit()
        self.input_field.setMaximumHeight(80)
        self.input_field.setFont(QFont("Courier", 10))
        layout.addWidget(QLabel("Message:"))
        layout.addWidget(self.input_field)

        btn_layout = QHBoxLayout()
        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.on_send)
        btn_layout.addWidget(self.send_button)

        self.dashboard_button = QPushButton("Dashboard")
        self.dashboard_button.clicked.connect(self.on_dashboard)
        btn_layout.addWidget(self.dashboard_button)

        self.clear_button = QPushButton("Clear")
        self.clear_button.clicked.connect(self.on_clear)
        btn_layout.addWidget(self.clear_button)
        
        layout.addLayout(btn_layout)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")
        
        self.input_field.keyPressEvent = self.input_key_press

    def input_key_press(self, event):
        if event.key() == Qt.Key_Return and event.modifiers() == Qt.ControlModifier:
            self.on_send()
        else:
            QPlainTextEdit.keyPressEvent(self.input_field, event)

    @pyqtSlot()
    def on_send(self):
        if not self.backend:
            QMessageBox.critical(self, "Error", "Backend not initialized")
            return

        text = self.input_field.toPlainText().strip()
        if not text:
            return

        self.input_field.clear()
        self.send_button.setEnabled(False)
        self.status_bar.showMessage("Sending...")

        user_msg = self.chat_session.add_message("USER", text)
        ts = user_msg.timestamp.strftime("%H:%M")
        self.chat_display.append(f"\n[{ts}] You: {text}\n")

        # Store as instance variable to prevent garbage collection
        self.sentiment_thread = SentimentThread(self.sentiment_analyzer, user_msg.id, text)
        self.sentiment_thread.sentiment_analyzed.connect(self.sentiment_analyzed_signal.emit)
        self.sentiment_thread.finished.connect(self.on_thread_finished)
        self.sentiment_thread.start()

        self.current_ai_message_id = str(uuid.uuid4())
        ai_msg = Message(self.current_ai_message_id, "AI", "", datetime.now())
        self.chat_session.messages.append(ai_msg)

        # Store as instance variable to prevent garbage collection
        self.streaming_thread = StreamingThread(self.backend, text)
        self.streaming_thread.token_received.connect(self.token_received_signal.emit)
        self.streaming_thread.finished.connect(self.on_thread_finished)
        self.streaming_thread.start()

    def on_thread_finished(self):
        """Cleanup when threads finish"""
        if self.streaming_thread and not self.streaming_thread.isRunning():
            self.streaming_thread.deleteLater()
            self.streaming_thread = None
        if self.sentiment_thread and not self.sentiment_thread.isRunning():
            self.sentiment_thread.deleteLater()
            self.sentiment_thread = None

    @pyqtSlot(str, bool, str)
    def on_token_received(self, token: str, is_complete: bool, error: str):
        if error:
            self.status_bar.showMessage(f"Error: {error}")
            QMessageBox.warning(self, "Error", error)
            self.send_button.setEnabled(True)
            return

        if token:
            cursor = self.chat_display.textCursor()
            cursor.movePosition(QTextCursor.End)
            cursor.insertText(token)
            self.chat_display.setTextCursor(cursor)
            
            if self.current_ai_message_id:
                for msg in self.chat_session.messages:
                    if msg.id == self.current_ai_message_id:
                        msg.content += token
                        break

        if is_complete:
            self.status_bar.showMessage("Ready")
            self.send_button.setEnabled(True)

    @pyqtSlot(str, str, float)
    def on_sentiment_analyzed(self, message_id: str, label: str, confidence: float):
        for msg in self.chat_session.messages:
            if msg.id == message_id:
                msg.sentiment = label
                msg.sentiment_confidence = confidence

    @pyqtSlot()
    def on_dashboard(self):
        if not self.dashboard_window:
            self.dashboard_window = AnalyticsDashboard(self.chat_session)
        self.dashboard_window.show()
        self.dashboard_window.redraw_charts()

    @pyqtSlot()
    def on_clear(self):
        reply = QMessageBox.question(self, "Clear", "Clear all messages?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.chat_session = ChatSession()
            self.chat_display.clear()
            self.status_bar.showMessage("Cleared")
