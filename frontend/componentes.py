"""Widgets e apresentação do Diário de Estudos — sem persistência ou regras de negócio."""
from __future__ import annotations
import datetime as dt
import math
import base64

from PySide6.QtCore import Qt, QDate, QTimer, QUrl, QByteArray, QBuffer, QIODevice, QSize, Signal
from PySide6.QtGui import (QAction, QColor, QFont, QImage, QTextDocument, QTextCursor, QTextCharFormat,
                           QTextImageFormat, QTextListFormat, QKeySequence, QShortcut, QPainter, QPen, QBrush, QPalette, QDesktopServices)
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QFrame, QLabel, QPushButton, QLineEdit,
    QHBoxLayout, QVBoxLayout, QGridLayout, QStackedWidget, QTreeWidget, QTreeWidgetItem, QSplitter, QTextEdit,
    QComboBox, QSpinBox, QDateEdit, QDialog, QDialogButtonBox, QFormLayout, QInputDialog, QMessageBox, QFileDialog,
    QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QProgressBar, QScrollArea, QMenu, QSizePolicy,
    QColorDialog, QButtonGroup, QStatusBar)

from .tema import THEMES, stylesheet

ROLE=Qt.ItemDataRole.UserRole
ALIGN=Qt.AlignmentFlag
STATES=['A aprender','Em estudo','Estudado']
KNOW_STATES=['Novo','Estudado','Em revisão']
KINDS=['Palavra','Frase','Conceito']


def label(text='', name=''):
    x=QLabel(str(text))
    if name: x.setObjectName(name)
    x.setTextFormat(Qt.TextFormat.PlainText)
    return x

def button(text, callback=None, role=None, tip=None):
    x=QPushButton(text)
    if role: x.setProperty('role',role)
    if callback: x.clicked.connect(callback)
    if tip: x.setToolTip(tip)
    x.setCursor(Qt.CursorShape.PointingHandCursor)
    return x

def layout_widget(layout, name=None, margins=0, gap=8):
    w=QFrame()
    if name: w.setObjectName(name)
    w.setLayout(layout)
    layout.setContentsMargins(margins,margins,margins,margins); layout.setSpacing(gap)
    return w

def panel(margins=14,gap=10):
    l=QVBoxLayout(); return layout_widget(l,'panel',margins,gap),l

def line(placeholder='',value=''):
    x=QLineEdit(str(value)); x.setPlaceholderText(placeholder); return x

def combo(values, selected=None):
    x=QComboBox()
    x.addItems([str(v) for v in values])
    if selected is not None and selected in values: x.setCurrentText(selected)
    return x

def clear(lay):
    while lay.count():
        it=lay.takeAt(0)
        if it.widget(): it.widget().deleteLater()
        if it.layout(): clear(it.layout())

def table(headers,stretch=0):
    t=QTableWidget(0,len(headers)); t.setHorizontalHeaderLabels(headers)
    t.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
    t.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
    t.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
    t.verticalHeader().hide(); t.verticalHeader().setDefaultSectionSize(39)
    t.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    t.horizontalHeader().setSectionResizeMode(stretch,QHeaderView.ResizeMode.Stretch)
    t.horizontalHeader().setStretchLastSection(True)
    t.setShowGrid(False); t.setWordWrap(False)
    return t

def populate(t,rows,selected=None):
    t.blockSignals(True); t.setRowCount(len(rows))
    target=-1
    for i,(id,cols) in enumerate(rows):
        if id==selected: target=i
        for j,v in enumerate(cols):
            cell=QTableWidgetItem(str(v)); cell.setData(ROLE,id); cell.setToolTip(str(v)); t.setItem(i,j,cell)
    if target<0 and rows: target=0
    if target>=0: t.selectRow(target)
    else: t.clearSelection()
    t.blockSignals(False)

def selected(t):
    r=t.currentRow()
    item=t.item(r,0) if r>=0 else None
    return item.data(ROLE) if item else None

def set_combo_items(x,items):
    current=x.currentText()
    x.blockSignals(True); x.clear(); x.addItems(items)
    if current in items: x.setCurrentText(current)
    x.blockSignals(False)

def progress(pct=0):
    p=QProgressBar(); p.setRange(0,100); p.setValue(min(100,max(0,int(pct)))); p.setTextVisible(False); return p

class Form(QDialog):
    def __init__(self, parent,title,fields,validator=None):
        super().__init__(parent); self.setWindowTitle(title); self.setModal(True); self.setMinimumWidth(480)
        self.validator=validator; self.fields=fields
        v=QVBoxLayout(self); v.setContentsMargins(22,22,22,20); v.addWidget(label(title,'heading'))
        f=QFormLayout()
        for name,w in fields: f.addRow(name,w)
        v.addLayout(f)
        b=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel)
        b.button(QDialogButtonBox.StandardButton.Ok).setText('Salvar')
        b.button(QDialogButtonBox.StandardButton.Cancel).setText('Cancelar')
        b.accepted.connect(self.validate); b.rejected.connect(self.reject); v.addWidget(b)
    def values(self):
        vals=[]
        for _,w in self.fields:
            if isinstance(w,QDateEdit): vals.append(w.date().toString('yyyy-MM-dd'))
            elif isinstance(w,QSpinBox): vals.append(w.value())
            elif isinstance(w,QComboBox): vals.append(w.currentData() if w.property('useData') else w.currentText())
            elif isinstance(w,QTextEdit): vals.append(w.toPlainText())
            else: vals.append(w.text())
        return vals
    def validate(self):
        try:
            if self.validator: self.validator(self.values())
        except (ValueError, OSError) as e:
            QMessageBox.warning(self,'Verifique os campos',str(e)); return
        self.accept()

class Bars(QWidget):
    """Gráfico simples, nativo, desenhado em Qt; valores em minutos."""
    def __init__(self,colors,series):
        super().__init__(); self.c=colors; self.series=series
        self.setMinimumHeight(190); self.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Expanding)
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        x0=29; y0=23; width=max(1,self.width()-45); h=max(1,self.height()-65)
        maxval=max(60,max((v for _,v in self.series),default=0)); maxval=math.ceil(maxval/60)*60
        font=p.font(); font.setPixelSize(11); p.setFont(font)
        for i in range(4):
            y=y0+h-i*h/3
            p.setPen(QPen(QColor(self.c['border']),1)); p.drawLine(x0,int(y),x0+width,int(y))
            p.setPen(QColor(self.c['muted'])); p.drawText(0,int(y+4),str(round(maxval*i/3)))
        step=width/max(1,len(self.series)); bw=min(37,step*0.52)
        for i,(day,value) in enumerate(self.series):
            x=x0+(i+.5)*step-bw/2; bh=h*value/maxval
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(self.c['accent']))
            if value: p.drawRoundedRect(int(x),int(y0+h-bh),max(1,int(bw)),max(2,int(bh)),4,4)
            p.setPen(QColor(self.c['muted']))
            p.drawText(int(x0+i*step),int(y0+h+7),int(step),22,ALIGN.AlignHCenter,day)
            if value:
                p.setPen(QColor(self.c['text']))
                p.drawText(int(x0+i*step),max(0,int(y0+h-bh-19)),int(step),18,ALIGN.AlignHCenter,str(value))
        p.end()

class NoteDocument(QTextDocument):
    def loadResource(self, kind, url):
        # Permite apenas imagens incorporadas, sem acesso a arquivos ou à rede.
        if url.scheme() == 'data':
            encoded = url.toString()
            if encoded.startswith('data:image/png;base64,'):
                image = QImage()
                try:
                    image.loadFromData(base64.b64decode(encoded.split(',', 1)[1]), 'PNG')
                except (ValueError, TypeError):
                    pass
                return image
        if kind == QTextDocument.ResourceType.ImageResource or kind == QTextDocument.ResourceType.ImageResource.value:
            return QImage()
        return super().loadResource(kind, url)

class NoteEditor(QTextEdit):
    def __init__(self,window):
        super().__init__(); self.window=window; self.page_id=None
        self.setAcceptRichText(True)
        self.setPlaceholderText('Comece sua anotação aqui…')
        self.setDocument(NoteDocument(self))
        self.document().setDocumentMargin(16)
        self.setStyleSheet('QTextEdit { border:0; background:transparent; padding:0; }')
    def insertFromMimeData(self,source):
        if self.page_id is None: return
        if source.hasImage():
            im=source.imageData()
            if not isinstance(im,QImage) and hasattr(im,'toImage'): im=im.toImage()
            if isinstance(im,QImage) and not im.isNull(): self.insert_image(im); return
        # Colar texto é seguro; imagens são incorporadas ao documento visual.
        if source.hasText(): self.insertPlainText(source.text())
    def canInsertFromMimeData(self,source): return source.hasImage() or source.hasText()
    def insert_image(self,image):
        if self.page_id is None or image.isNull(): return
        buffer=QBuffer(); buffer.open(QIODevice.OpenModeFlag.WriteOnly); image.save(buffer,'PNG')
        name='data:image/png;base64,'+base64.b64encode(bytes(buffer.data())).decode('ascii')
        doc=self.document(); doc.addResource(QTextDocument.ResourceType.ImageResource,QUrl(name),image)
        fmt=QTextImageFormat(); fmt.setName(name)
        width=min(image.width(),max(140,self.viewport().width()-55),700)
        fmt.setWidth(width); fmt.setHeight(max(1,width*image.height()/image.width()))
        self.textCursor().insertImage(fmt); self.setFocus()
    def image_at_cursor(self):
        cur=self.textCursor()
        for offset in (0,-1):
            c=QTextCursor(cur); pos=(cur.selectionStart() if cur.hasSelection() else cur.position())+offset
            if pos<0 or pos>=self.document().characterCount()-1: continue
            c.setPosition(pos); c.movePosition(QTextCursor.MoveOperation.NextCharacter,QTextCursor.MoveMode.KeepAnchor)
            if c.charFormat().isImageFormat(): return c,c.charFormat().toImageFormat()
        return None,None
    def resize_image(self):
        cur,fmt=self.image_at_cursor()
        if not cur:
            QMessageBox.information(self,'Redimensionar imagem','Clique imediatamente antes ou depois da imagem, ou selecione a imagem no texto.'); return
        src=self.document().resource(QTextDocument.ResourceType.ImageResource,QUrl(fmt.name()))
        max_width=max(200,min(2400,self.viewport().width()-42))
        width,ok=QInputDialog.getInt(self,'Redimensionar imagem','Largura de exibição (px):',max(20,int(fmt.width() or 320)),20,max(2400,max_width))
        if ok:
            ratio=(src.height()/src.width()) if isinstance(src,QImage) and src.width() else (fmt.height()/max(1,fmt.width()))
            fmt.setWidth(width); fmt.setHeight(max(1,round(width*ratio))); cur.setCharFormat(fmt); self.setTextCursor(cur)
    def mouseReleaseEvent(self,event):
        if event.modifiers() & Qt.KeyboardModifier.ControlModifier and event.button()==Qt.MouseButton.LeftButton:
            url=QUrl(self.anchorAt(event.position().toPoint()))
            if url.scheme() in ('http','https') and url.host(): QDesktopServices.openUrl(url); return
        super().mouseReleaseEvent(event)
    def contextMenuEvent(self,event):
        self.setTextCursor(self.cursorForPosition(event.pos()))
        menu=self.createStandardContextMenu()
        act=menu.addAction('Redimensionar imagem…'); act.triggered.connect(self.resize_image)
        menu.exec(event.globalPos())
