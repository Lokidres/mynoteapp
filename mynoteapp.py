import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from datetime import datetime
import json
import os

class NotePad(QMainWindow):
    def __init__(self):
        super().__init__()
        self.notes = []
        self.last_save = None
        self.search_term = ""
        self.setupUI()
        self.load_notes()
        self.setup_shortcuts()
        
    def setupUI(self):
        self.setWindowTitle('Modern Not Uygulaması')
        self.setGeometry(100, 100, 1000, 700)
        self.setStyleSheet(self.get_stylesheet())
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        
        splitter = QSplitter(Qt.Horizontal)
        main_layout.addWidget(splitter)
        
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        
        search_layout = QHBoxLayout()
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText('Not Ara...')
        self.search_box.textChanged.connect(self.filter_notes)
        search_layout.addWidget(self.search_box)
        
        left_layout.addLayout(search_layout)
        
        self.note_list = QListWidget()
        self.note_list.itemClicked.connect(self.note_selected)
        left_layout.addWidget(self.note_list)
        
        button_layout = QHBoxLayout()
        add_button = QPushButton('Yeni Not')
        add_button.clicked.connect(self.add_note)
        delete_button = QPushButton('Sil')
        delete_button.clicked.connect(self.delete_note)
        button_layout.addWidget(add_button)
        button_layout.addWidget(delete_button)
        left_layout.addLayout(button_layout)
        
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        
        title_layout = QHBoxLayout()
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText('Not Başlığı')
        title_layout.addWidget(self.title_edit)
        
        self.date_label = QLabel()
        title_layout.addWidget(self.date_label)
        right_layout.addLayout(title_layout)
        
        self.text_edit = QTextEdit()
        self.text_edit.textChanged.connect(self.content_changed)
        right_layout.addWidget(self.text_edit)
        
        status_layout = QHBoxLayout()
        self.status_label = QLabel()
        status_layout.addWidget(self.status_label)
        
        save_button = QPushButton('Kaydet')
        save_button.clicked.connect(self.save_note)
        status_layout.addWidget(save_button)
        right_layout.addLayout(status_layout)
        
        left_widget.setMinimumWidth(250)
        left_widget.setMaximumWidth(400)
        
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)

    def get_stylesheet(self):
        return """
            QMainWindow {
                background-color: #f5f5f5;
            }
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QListWidget {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 5px;
                font-size: 14px;
            }
            QTextEdit, QLineEdit {
                background-color: white;
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                font-size: 14px;
            }
            QLabel {
                font-size: 14px;
                color: #424242;
            }
        """

    def setup_shortcuts(self):
        self.shortcut_save = QShortcut(QKeySequence('Ctrl+S'), self)
        self.shortcut_save.activated.connect(self.save_note)
        
        self.shortcut_new = QShortcut(QKeySequence('Ctrl+N'), self)
        self.shortcut_new.activated.connect(self.add_note)
        
        self.shortcut_delete = QShortcut(QKeySequence('Delete'), self)
        self.shortcut_delete.activated.connect(self.delete_note)

    def filter_notes(self):
        search_text = self.search_box.text().lower()
        self.search_term = search_text
        
        for i in range(self.note_list.count()):
            item = self.note_list.item(i)
            note = self.notes[i]
            matches = (search_text in note['title'].lower() or 
                      search_text in note['content'].lower())
            item.setHidden(not matches)

    def content_changed(self):
        if self.note_list.selectedItems():
            self.status_label.setText('Değişiklikler kaydedilmedi')
            self.status_label.setStyleSheet('color: #FFA000')

    def add_note(self):
        self.title_edit.clear()
        self.text_edit.clear()
        self.note_list.clearSelection()
        self.date_label.setText(datetime.now().strftime('%d.%m.%Y %H:%M'))
        self.status_label.clear()

    def save_note(self):
        title = self.title_edit.text().strip()
        content = self.text_edit.toPlainText()
        
        if not title:
            QMessageBox.warning(self, 'Uyarı', 'Lütfen bir başlık girin!')
            return
            
        current_time = datetime.now()
        current_items = self.note_list.selectedItems()
        
        note_data = {
            'title': title,
            'content': content,
            'created_at': current_time.strftime('%Y-%m-%d %H:%M:%S'),
            'updated_at': current_time.strftime('%Y-%m-%d %H:%M:%S')
        }
        
        if current_items:
            current_item = current_items[0]
            current_index = self.note_list.row(current_item)
            note_data['created_at'] = self.notes[current_index].get('created_at', note_data['created_at'])
            self.notes[current_index] = note_data
            current_item.setText(title)
        else:
            self.notes.append(note_data)
            self.note_list.addItem(title)
            
        self.save_notes_to_file()
        self.status_label.setText('Kaydedildi')
        self.status_label.setStyleSheet('color: #4CAF50')
        self.last_save = current_time

    def delete_note(self):
        current_items = self.note_list.selectedItems()
        if not current_items:
            return
            
        reply = QMessageBox.question(self, 'Onay', 'Bu notu silmek istediğinize emin misiniz?',
                                   QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                                   
        if reply == QMessageBox.Yes:
            current_item = current_items[0]
            index = self.note_list.row(current_item)
            self.note_list.takeItem(index)
            self.notes.pop(index)
            self.title_edit.clear()
            self.text_edit.clear()
            self.date_label.clear()
            self.status_label.clear()
            self.save_notes_to_file()

    def note_selected(self, item):
        index = self.note_list.row(item)
        note = self.notes[index]
        self.title_edit.setText(note['title'])
        self.text_edit.setText(note['content'])
        
        created_at = datetime.strptime(note['created_at'], '%Y-%m-%d %H:%M:%S')
        updated_at = datetime.strptime(note['updated_at'], '%Y-%m-%d %H:%M:%S')
        
        if created_at == updated_at:
            date_text = f"Oluşturulma: {created_at.strftime('%d.%m.%Y %H:%M')}"
        else:
            date_text = f"Güncelleme: {updated_at.strftime('%d.%m.%Y %H:%M')}"
        
        self.date_label.setText(date_text)
        self.status_label.clear()

    def save_notes_to_file(self):
        try:
            with open('notes.json', 'w', encoding='utf-8') as f:
                json.dump(self.notes, f, ensure_ascii=False, indent=2)
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Notlar kaydedilirken bir hata oluştu: {str(e)}')

    def load_notes(self):
        try:
            if os.path.exists('notes.json'):
                with open('notes.json', 'r', encoding='utf-8') as f:
                    self.notes = json.load(f)
                    for note in self.notes:
                        if 'created_at' not in note:
                            note['created_at'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                        if 'updated_at' not in note:
                            note['updated_at'] = note['created_at']
                        self.note_list.addItem(note['title'])
        except Exception as e:
            QMessageBox.critical(self, 'Hata', f'Notlar yüklenirken bir hata oluştu: {str(e)}')

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    notepad = NotePad()
    notepad.show()
    sys.exit(app.exec_())