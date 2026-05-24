from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QTableWidget, QTableWidgetItem)
from PyQt5.QtGui import QColor

class AnalyticsDashboard(QDialog):
    def __init__(self, chat_session=None):
        super().__init__()
        self.chat_session = chat_session
        self.setWindowTitle("Analytics")
        self.setGeometry(200, 200, 800, 600)

        layout = QVBoxLayout()
        self.setLayout(layout)

        title = QLabel("Sentiment Analytics")
        title.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(title)

        stats_layout = QHBoxLayout()
        self.total_label = QLabel("Total: 0")
        self.positive_label = QLabel("Positive: 0")
        self.positive_label.setStyleSheet("color: #27ae60; font-weight: bold;")
        self.negative_label = QLabel("Negative: 0")
        self.negative_label.setStyleSheet("color: #e74c3c; font-weight: bold;")
        self.neutral_label = QLabel("Neutral: 0")
        
        stats_layout.addWidget(self.total_label)
        stats_layout.addWidget(self.positive_label)
        stats_layout.addWidget(self.negative_label)
        stats_layout.addWidget(self.neutral_label)
        stats_layout.addStretch()
        layout.addLayout(stats_layout)

        layout.addWidget(QLabel("Messages:"))
        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["#", "Sender", "Message", "Sentiment"])
        self.table.setColumnWidth(0, 30)
        self.table.setColumnWidth(1, 60)
        self.table.setColumnWidth(2, 450)
        self.table.setColumnWidth(3, 100)
        layout.addWidget(self.table)
        self.redraw_charts()

    def redraw_charts(self):
        if not self.chat_session or not hasattr(self.chat_session, 'messages'):
            return

        counts = {"Positive": 0, "Negative": 0, "Neutral": 0}
        messages = self.chat_session.messages

        for msg in messages:
            if hasattr(msg, 'sentiment') and msg.sentiment in counts:
                counts[msg.sentiment] += 1

        total = len(messages)
        self.total_label.setText(f"Total: {total}")
        self.positive_label.setText(f"Positive: {counts['Positive']}")
        self.negative_label.setText(f"Negative: {counts['Negative']}")
        self.neutral_label.setText(f"Neutral: {counts['Neutral']}")

        self.table.setRowCount(len(messages))
        for row, msg in enumerate(messages):
            self.table.setItem(row, 0, QTableWidgetItem(str(row + 1)))
            
            sender = msg.sender if hasattr(msg, 'sender') else "?"
            sender_cell = QTableWidgetItem(sender)
            sender_cell.setBackground(QColor("#f0f0f0") if sender == "USER" else QColor("#e8f4f8"))
            self.table.setItem(row, 1, sender_cell)

            content = msg.content if hasattr(msg, 'content') else ""
            text = (content[:80] + "...") if len(content) > 80 else content
            self.table.setItem(row, 2, QTableWidgetItem(text))

            sentiment = msg.sentiment if hasattr(msg, 'sentiment') else "—"
            if sentiment:
                conf = getattr(msg, 'sentiment_confidence', 0.0)
                pct = int(conf * 100) if conf else 0
                sent_text = f"{sentiment} {pct}%"
                color = QColor("#d5f4e6") if sentiment == "Positive" else QColor("#fadbd8") if sentiment == "Negative" else QColor("#ebedef")
            else:
                sent_text = "—"
                color = QColor("white")

            sent_cell = QTableWidgetItem(sent_text)
            sent_cell.setBackground(color)
            self.table.setItem(row, 3, sent_cell)

        self.table.scrollToBottom()
