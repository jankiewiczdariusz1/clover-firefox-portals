#!/usr/bin/python3 -IB
"""Standalone desktop review window for Clover Portals on Linux."""
import base64
import json
from pathlib import Path
import struct
import sys

from PyQt5.QtCore import QProcess, QTimer, Qt
from PyQt5.QtWidgets import (QApplication, QComboBox, QFileDialog, QHBoxLayout, QLabel,
                             QMessageBox, QPlainTextEdit, QPushButton, QSplitter,
                             QVBoxLayout, QWidget)


class Review(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Clover Portals · GPT-6 Luna")
        self.resize(930, 610)
        self.setMinimumSize(640, 450)
        self.setStyleSheet("""
            QWidget {font-size: 15px}
            QLabel#heading {font-size: 23px; font-weight: 650}
            QPushButton, QComboBox {padding: 7px 12px}
            QPushButton#send {background:#23548f; color:white; border:0; border-radius:7px; padding:11px 20px}
            QPushButton#send:disabled {background:#627287}
            QPlainTextEdit {padding:8px; border:1px solid #87999c; border-radius:7px}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(12)
        title = QLabel("Clover Portals  ·  GPT-6 Luna")
        title.setObjectName("heading")
        layout.addWidget(title)
        message = QLabel("Płatne API OpenAI. Przed wysłaniem usuń dane poufne. Do chmury trafi tekst z podglądu, zadanie i język odpowiedzi. Odczyt PDF odbywa się na tym komputerze.")
        message.setWordWrap(True)
        layout.addWidget(message)
        bar = QHBoxLayout()
        layout.addLayout(bar)
        self.task = QComboBox()
        self.task.setAccessibleName("Zadanie")
        for label, key in [("Streść","summary"), ("Tłumacz","translate"), ("Wyjaśnij","explain"),
                           ("Wyjaśnij błąd","error"), ("Zaproponuj kroki","steps")]:
            self.task.addItem(label, key)
        self.lang = QComboBox()
        self.lang.setAccessibleName("Język odpowiedzi")
        for lang, key in zip("Polski Angielski Niemiecki Francuski Hiszpański Włoski Ukraiński Czeski Niderlandzki Portugalski Szwedzki Japoński Koreański Chiński Arabski Turecki".split(),
                             "pl en de fr es it uk cs nl pt sv ja ko zh ar tr".split()):
            self.lang.addItem(lang, key)
        self.pdf = QPushButton("Otwórz PDF…")
        self.pdf.clicked.connect(self.open_pdf)
        self.clear = QPushButton("Wyczyść")
        self.clear.clicked.connect(self.clear_text)
        for widget in [self.task, self.lang, self.pdf, self.clear]:
            bar.addWidget(widget)
        splitter = QSplitter(Qt.Horizontal)
        layout.addWidget(splitter, 1)
        self.source = QPlainTextEdit()
        self.source.setAccessibleName("Podgląd tekstu")
        self.source.setPlaceholderText("Wklej tekst, otwórz PDF lub dyktuj skrótem Ctrl+Alt+D.")
        self.result = QPlainTextEdit()
        self.result.setReadOnly(True)
        self.result.setAccessibleName("Odpowiedź GPT-6 Luna")
        self.result.setPlaceholderText("Tu pojawi się odpowiedź. Porównaj ją z oryginałem.")
        splitter.addWidget(self.source)
        splitter.addWidget(self.result)
        self.status = QLabel()
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.send = QPushButton("Wyślij do OpenAI · GPT-6 Luna")
        self.send.setObjectName("send")
        self.send.clicked.connect(self.submit)
        layout.addWidget(self.send)
        self.pending = None
        self.partial = False
        self.source.textChanged.connect(self.changed)
        self.task.currentIndexChanged.connect(self.changed)
        self.lang.currentIndexChanged.connect(self.changed)
        self.changed()
        self.source.setFocus()

    def changed(self):
        self.result.clear()
        text = self.source.toPlainText().strip()
        length = len(text)
        self.send.setEnabled(bool(text) and length <= 8000 and not self.pending)
        note = " · Tylko początek dokumentu" if self.partial else ""
        if length > 8000:
            note = " · Skróć tekst przed wysłaniem"
        self.status.setText(f"Podgląd · {length} / 8000 znaków" + note)

    def clear_text(self):
        self.partial = False
        self.source.clear()
        self.result.clear()
        self.changed()
        self.source.setFocus()

    def open_pdf(self):
        path, _ = QFileDialog.getOpenFileName(self, "Wybierz PDF do lokalnego podglądu", "", "PDF (*.pdf *.PDF)")
        if not path:
            return
        if self.source.toPlainText() and QMessageBox.question(self, "Clover Portals", "Zastąpić tekst w podglądzie?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        try:
            p = Path(path)
            if not p.is_file() or p.stat().st_size > 8 * 1024**2:
                raise ValueError()
            with p.open('rb') as f:
                data = f.read(8 * 1024**2 + 1)
            if not data.startswith(b"%PDF-") or len(data)>8 * 1024**2:
                raise ValueError()
            self.run({"op":"pdf", "data":base64.b64encode(data).decode()})
        except (OSError, ValueError):
            self.status.setText("Wybierz czytelny PDF do 8 MiB.")

    def submit(self):
        text = self.source.toPlainText().strip()
        if 0 < len(text) <= 8000 and not self.pending:
            self.result.clear()
            self.run({"op":"luna","text":text,"task":self.task.currentData(),"lang":self.lang.currentData()})

    def run(self, payload):
        if self.pending:
            return
        mode = payload["op"]
        self.status.setText("Odczytuję PDF lokalnie…" if mode=="pdf" else "Czekam na odpowiedź OpenAI…")
        self.source.setReadOnly(True)
        for item in [self.send, self.clear, self.pdf, self.lang, self.task]:
            item.setEnabled(False)
        proc = QProcess(self)
        self.pending = proc
        proc.finished.connect(lambda *_: self.finish(proc, mode))
        proc.errorOccurred.connect(lambda *_: self.finish(proc, mode))
        proc.start(str(Path.home()/".local/bin/clover-portals-local"),
                   [str(Path.home()/".mozilla/native-messaging-hosts/pl.clover.portals_local.json"),
                    "clover-firefox-portals@users.noreply.github.com"])
        data = json.dumps(payload).encode()
        proc.write(struct.pack("=I",len(data))+data)
        proc.closeWriteChannel()
        QTimer.singleShot(80000,lambda: proc.kill() if self.pending is proc else None)

    def finish(self, proc, mode):
        if self.pending is not proc:
            return
        self.pending = None
        raw = bytes(proc.readAllStandardOutput())
        proc.deleteLater()
        self.source.setReadOnly(False)
        for item in [self.clear, self.pdf, self.lang, self.task]:
            item.setEnabled(True)
        self.changed()
        try:
            if len(raw)<4 or struct.unpack("=I",raw[:4])[0]!=len(raw)-4:
                raise ValueError()
            reply = json.loads(raw[4:])
            if not reply.get("text"):
                raise ValueError(reply.get("error",""))
            if mode=="pdf":
                self.partial=reply.get("cut",False)
                self.source.setPlainText(reply["text"])
            else:
                self.result.setPlainText(reply["text"])
                self.status.setText("Odpowiedź skrócona." if reply.get("cut") else "GPT-6 Luna · Sprawdź fakty i liczby.")
        except (ValueError,TypeError) as error:
            self.status.setText({"empty":"PDF nie zawiera tekstu. Skany wymagają OCR.",
                                 "sensitive":"Usuń dane poufne przed wysłaniem.",
                                 "quota":"Limit API. Sprawdź rozliczenia lub spróbuj później."}.get(str(error),
                                 "Nie udało się odczytać PDF." if mode=="pdf" else "Sprawdź połączenie z OpenAI i konfigurację klucza."))

    def closeEvent(self, event):
        if self.pending:
            self.pending.kill()
            self.pending.waitForFinished(1500)
        super().closeEvent(event)


if __name__=="__main__":
    app=QApplication(sys.argv)
    view=Review()
    view.show()
    sys.exit(app.exec_())
