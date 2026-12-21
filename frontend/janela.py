"""Interface nativa. O backend recebe sinais e fornece dados de apresentação."""
from .componentes import (
    ALIGN, Bars, Form, KINDS, KNOW_STATES, NoteEditor, QButtonGroup, QColor, QColorDialog,
    QComboBox, QDate, QDateEdit, QFileDialog, QFont, QFormLayout, QGridLayout, QHBoxLayout,
    QImage, QInputDialog, QKeySequence, QMainWindow, QMenu, QMessageBox, QScrollArea,
    QShortcut, QSizePolicy, QSpinBox, QSplitter, QStackedWidget, QStatusBar,
    QTextCharFormat, QTextCursor, QTextListFormat, QTreeWidget, QTreeWidgetItem, QUrl,
    QVBoxLayout, QWidget, Qt, ROLE, STATES, Signal, THEMES, button, clear, combo, label,
    layout_widget, line, panel, populate, progress, selected, set_combo_items, stylesheet,
    table,
)


class JanelaPrincipal(QMainWindow):
    acao_solicitada = Signal(str, object)

    def __init__(self, dados=None):
        super().__init__(); self.c=THEMES['interativa']; self.dados={}; self.rascunhos={}; self.envios={}; self._atualizando=False
        self.is_original=True
        self.setWindowTitle('Diário de Estudos — '+('Nova versão interativa' if self.is_original else 'Atlas'))
        self.resize(1340,880); self.setMinimumSize(950,720)
        self.setStyleSheet(stylesheet(self.c))
        self.page_id=None; self.loading_note=False; self.note_dirty=False
        self.nav_buttons={}; self.views={}
        root=QWidget(); root.setObjectName('root'); self.setCentralWidget(root)
        outer=QVBoxLayout(root); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        self.stack=QStackedWidget()
        keys=[('notes','▤  Cadernos'),('knowledge','⌕  Biblioteca'),('plan','☷  A aprender'),('overview','⌂  Visão geral'),
              ('sessions','◷  Sessões'),('stats','▥  Estatísticas'),('settings','⚙  Configurações')]
        main=QVBoxLayout(); main.setContentsMargins(0,0,0,0); main.setSpacing(0)
        self.global_search=line('Pesquisar em todos os seus estudos…')
        self.global_search.returnPressed.connect(self.search_global); self.global_search.setMinimumWidth(230)
        search_btn=button('Pesquisar',self.search_global)
        top=QHBoxLayout(); top.setContentsMargins(16,10,16,10); top.setSpacing(8)
        if self.is_original:
            top.addWidget(button('▤',lambda:self.navigate('notes'),'primary'))
            top.addWidget(label('Diário de Estudos','heading')); top.addStretch(1)
            top.addWidget(self.global_search,1); top.addWidget(search_btn)
            outer.addWidget(layout_widget(top,'top',12,8))
            nav=QHBoxLayout()
            for key,name in keys: nav.addWidget(self.make_nav(key,name))
            nav.addStretch(); outer.addWidget(layout_widget(nav,'top',10,3))
            main.addWidget(self.stack,1)
            outer.addLayout(main,1)
        self.nav_group=QButtonGroup(self); self.nav_group.setExclusive(True)
        for b in self.nav_buttons.values(): self.nav_group.addButton(b)
        self.status=QStatusBar(); self.status.setSizeGripEnabled(False); self.setStatusBar(self.status)
        self.mode_label=label('Interface PySide6 · Backend não conectado','small')
        self.status.addWidget(self.mode_label,1)
        self.goal_status=label('','small'); self.status.addPermanentWidget(self.goal_status)
        self.note_status=label('','small'); self.status.addPermanentWidget(self.note_status)
        for k,f in [('notes',self.build_notes),('knowledge',self.build_knowledge),('plan',self.build_plan),
                    ('overview',self.build_overview),('sessions',self.build_sessions),('stats',self.build_stats),('settings',self.build_settings)]:
            self.views[k]=f(); self.stack.addWidget(self.views[k])
        QShortcut(QKeySequence('Ctrl+S'),self).activated.connect(self.flush_note)
        QShortcut(QKeySequence('Ctrl+K'),self).activated.connect(lambda:self.global_search.setFocus())
        self.exibir_dados({"cadernos": [], "conhecimentos": [], "planejamento": [], "sessoes": [], **(dados or {})})
        self.navigate('notes')

    def make_nav(self,key,name):
        b=button(name,lambda checked=False,k=key:self.navigate(k),'nav')
        b.setCheckable(True); self.nav_buttons[key]=b
        if self.is_original: b.setStyleSheet('QPushButton {padding:9px 12px;font-size:12px;}')
        return b

    def screen(self,title,description=None):
        l=QVBoxLayout(); w=layout_widget(l,None,18,12)
        if title: l.addWidget(label(title,'title'))
        if description: l.addWidget(label(description,'subtitle'))
        return w,l

    def notify(self,message): self.status.showMessage(message,3500)

    def confirm(self,text):
        return QMessageBox.question(self,'Confirmar',text,QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes

    def build_notes(self):
        w,v=self.screen('Cadernos' if self.is_original else 'Seu caderno digital','Organize suas aulas, imagens, conceitos e anotações.')
        split=QSplitter(Qt.Orientation.Horizontal); split.setChildrenCollapsible(False); split.setHandleWidth(9); v.addWidget(split,1)
        left,ll=panel(12,7); left.setMinimumWidth(185 if self.is_original else 240)
        ll.addWidget(label('Meus cadernos','heading'))
        buttons=QGridLayout(); buttons.setSpacing(5)
        for i,(txt,kind) in enumerate([('+ Caderno','Caderno'),('+ Pasta','Pasta'),('+ Página','Página')]):
            b=button(txt,lambda _,k=kind:self.create_node(k),'primary' if kind=='Página' else None)
            buttons.addWidget(b,i//2,i%2)
        ll.addLayout(buttons)
        self.tree=QTreeWidget(); self.tree.setHeaderHidden(True); self.tree.setIndentation(15)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu); self.tree.customContextMenuRequested.connect(self.tree_menu)
        self.tree.currentItemChanged.connect(self.on_tree_change); ll.addWidget(self.tree,1)
        ll.addWidget(label('Organização','small'))
        self.rename_btn=button('Renomear item',self.rename_current); ll.addWidget(self.rename_btn)
        self.move_btn=button('Mover item',self.move_current); ll.addWidget(self.move_btn)
        self.delete_btn=button('Excluir item',self.delete_current,'danger'); ll.addWidget(self.delete_btn)
        split.addWidget(left)
        center,cl=panel(12,8); split.addWidget(center)
        split.setStretchFactor(0,0); split.setStretchFactor(1,1)
        split.setSizes([260 if self.is_original else 280,900])
        self.crumb=label('Selecione ou crie uma página','small'); cl.addWidget(self.crumb)
        self.note_title=line('Título da página'); self.note_title.setProperty('role','noteTitle'); self.note_title.textEdited.connect(self.on_note_changed); cl.addWidget(self.note_title)
        title_row=QHBoxLayout(); self.note_date=label('','small'); title_row.addWidget(self.note_date); title_row.addStretch()
        self.move_page_btn=button('Mover página',self.move_current); self.del_page_btn=button('Excluir',self.delete_current,'danger')
        title_row.addWidget(self.move_page_btn); title_row.addWidget(self.del_page_btn); cl.addLayout(title_row)
        self.editor=NoteEditor(self); self.editor.textChanged.connect(self.on_note_changed)
        tools=QHBoxLayout(); tools.setSpacing(4)
        for text,fn,tip in [('B',self.bold,'Negrito'),('𝑰',self.italic,'Itálico'),('U',self.underline,'Sublinhado')]:
            x=button(text,fn,tip=tip); x.setFixedWidth(32); tools.addWidget(x)
        self.size_combo=QComboBox()
        for title,size in [('Normal',12),('Pequeno',10),('Grande',16),('Título',24)]: self.size_combo.addItem(title,size)
        self.size_combo.activated.connect(lambda _:self.change_size(self.size_combo.currentData())); self.size_combo.setFixedWidth(90); tools.addWidget(self.size_combo)
        self.size_custom=QSpinBox(); self.size_custom.setRange(8,72); self.size_custom.setValue(12); self.size_custom.setSuffix(' pt'); self.size_custom.setMaximumWidth(73)
        self.size_custom.editingFinished.connect(lambda:self.change_size(self.size_custom.value()))
        if not self.is_original: tools.addWidget(self.size_custom)
        self.color_btn=button('■',self.change_color,tip='Cor do texto'); self.color_btn.setStyleSheet(f'color:{self.c["accent"]}'); self.color_btn.setFixedWidth(34); tools.addWidget(self.color_btn)
        for text,fn,tip in [('• Lista',lambda:self.make_list(False),'Lista com marcadores'),('1. Lista',lambda:self.make_list(True),'Lista numerada'),('▧ Imagem',self.insert_file,'Inserir imagem do computador'),('↔',self.editor.resize_image,'Redimensionar a imagem selecionada'),('🔗',self.insert_link,'Inserir link (Ctrl+clique para abrir)'),('↶',self.editor.undo,'Desfazer'),('↷',self.editor.redo,'Refazer')]:
            x=button(text,fn,tip=tip)
            x.setStyleSheet('padding:6px 7px;'); tools.addWidget(x)
        tools.addStretch()
        self.tools_frame=layout_widget(tools,'bar',5,4); self.tools_frame.setMinimumWidth(self.tools_frame.sizeHint().width())
        tool_scroll=QScrollArea(); tool_scroll.setWidgetResizable(True); tool_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff); tool_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded); tool_scroll.setWidget(self.tools_frame); tool_scroll.setFixedHeight(self.tools_frame.sizeHint().height()+11); cl.addWidget(tool_scroll)
        cl.addWidget(self.editor,1)
        footer=QHBoxLayout(); self.saved_note_label=label('','small'); footer.addWidget(self.saved_note_label); footer.addStretch()
        self.register_btn=button('+ Registrar conhecimento',self.register_from_note,'primary'); footer.addWidget(button('Salvar', self.flush_note)); footer.addWidget(self.register_btn); cl.addLayout(footer)
        self.tag_widget=QWidget(); self.tag_widget.setObjectName('tagBody'); self.tag_widget.setStyleSheet('QWidget#tagBody {background:'+self.c['surface']+';}'); self.tag_l=QHBoxLayout(self.tag_widget); self.tag_l.setContentsMargins(0,0,0,0); self.tag_l.setSpacing(5)
        tag_scroll=QScrollArea(); tag_scroll.setWidgetResizable(True); tag_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded); tag_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tag_scroll.setStyleSheet('QScrollArea {background:'+self.c['surface']+';}'); tag_scroll.setFixedHeight(42); tag_scroll.setWidget(self.tag_widget); cl.addWidget(tag_scroll)
        return w

    def current_id(self):
        item=self.tree.currentItem(); return item.data(0,ROLE) if item else None

    def tree_menu(self,pos):
        item=self.tree.itemAt(pos)
        if item: self.tree.setCurrentItem(item)
        menu=QMenu(self)
        for title,fn in [('Novo caderno',lambda:self.create_node('Caderno')),('Nova pasta',lambda:self.create_node('Pasta')),('Nova página',lambda:self.create_node('Página')),('Renomear',self.rename_current),('Mover',self.move_current),('Excluir',self.delete_current)]:
            menu.addAction(title,fn)
        menu.exec(self.tree.viewport().mapToGlobal(pos))

    def change_format(self,fmt):
        if not self.page_id:return
        self.editor.mergeCurrentCharFormat(fmt); self.editor.setFocus()

    def active_format(self):
        cur=self.editor.textCursor()
        if cur.hasSelection():
            cur.setPosition(cur.selectionStart()+1)
            return cur.charFormat()
        return self.editor.currentCharFormat()

    def bold(self):
        fmt=QTextCharFormat(); fmt.setFontWeight(QFont.Weight.Normal if self.active_format().fontWeight()>=QFont.Weight.Bold else QFont.Weight.Bold); self.change_format(fmt)

    def italic(self):
        fmt=QTextCharFormat(); fmt.setFontItalic(not self.active_format().fontItalic()); self.change_format(fmt)

    def underline(self):
        fmt=QTextCharFormat(); fmt.setFontUnderline(not self.active_format().fontUnderline()); self.change_format(fmt)

    def change_size(self,size):
        fmt=QTextCharFormat(); fmt.setFontPointSize(size); self.change_format(fmt)

    def change_color(self):
        c=QColorDialog.getColor(self.editor.textColor(),self,'Cor das letras')
        if c.isValid(): fmt=QTextCharFormat(); fmt.setForeground(c); self.change_format(fmt)

    def make_list(self,numbered):
        cur=self.editor.textCursor(); f=QTextListFormat()
        f.setStyle(QTextListFormat.Style.ListDecimal if numbered else QTextListFormat.Style.ListDisc); cur.createList(f); self.editor.setFocus()

    def insert_file(self):
        p,_=QFileDialog.getOpenFileName(self,'Inserir imagem','','Imagens (*.png *.jpg *.jpeg *.bmp *.webp)')
        if p:
            im=QImage(p)
            if im.isNull(): QMessageBox.warning(self,'Imagem','Não foi possível abrir a imagem.')
            else: self.editor.insert_image(im)

    def insert_link(self):
        cur=self.editor.textCursor(); url,ok=QInputDialog.getText(self,'Inserir link','Endereço (https://):',text='https://')
        if ok and QUrl(url).scheme() in ('http','https') and QUrl(url).host():
            fmt=QTextCharFormat(); fmt.setAnchor(True); fmt.setAnchorHref(url); fmt.setForeground(QColor(self.c['accent'])); fmt.setFontUnderline(True)
            if cur.hasSelection(): cur.mergeCharFormat(fmt)
            else: cur.insertText(url,fmt)
            self.editor.setFocus()

    def build_knowledge(self):
        w,v=self.screen('Biblioteca de conhecimento','Encontre palavras, frases e conceitos; abra as anotações em que aparecem.')
        row=QHBoxLayout(); self.k_query=line('Ex.: Verb to be, Tell ou while'); self.k_type=combo(['Todos os tipos']+KINDS); self.k_subject=combo(['Todas as matérias'])
        self.k_status=combo(['Todos os estados']+KNOW_STATES)
        for x,stretch in [(self.k_query,1),(self.k_type,0),(self.k_subject,0),(self.k_status,0)]: row.addWidget(x,stretch)
        row.addWidget(button('+ Novo conteúdo',lambda:self.edit_knowledge(),'primary')); v.addLayout(row)
        self.k_count=label('','small'); v.addWidget(self.k_count)
        split=QSplitter(Qt.Orientation.Horizontal); split.setChildrenCollapsible(False); split.setHandleWidth(9); v.addWidget(split,3)
        list_panel,l=panel(10,6)
        self.k_table=table(['Conteúdo','Significado','Tipo','Matéria','Situação'],0); l.addWidget(self.k_table,1); split.addWidget(list_panel)
        detail,d=panel(14,9); detail.setMinimumWidth(240); self.k_detail_title=label('Selecione um conteúdo','heading'); self.k_detail_title.setWordWrap(True); d.addWidget(self.k_detail_title)
        self.k_meaning=label('','accent'); self.k_meaning.setWordWrap(True); d.addWidget(self.k_meaning)
        self.k_example=label('','subtitle'); self.k_example.setWordWrap(True); d.addWidget(self.k_example)
        d.addWidget(label('Origem nas anotações','eyebrow')); link_scroll=QScrollArea(); link_scroll.setWidgetResizable(True); link_body=QWidget(); link_body.setObjectName('linkBody'); link_body.setStyleSheet('QWidget#linkBody {background:'+self.c['surface']+';}'); self.k_links=QVBoxLayout(link_body); self.k_links.setContentsMargins(0,0,0,0); link_scroll.setWidget(link_body); d.addWidget(link_scroll,1)
        self.k_edit=button('Editar',lambda:self.edit_knowledge(selected(self.k_table)))
        self.k_link=button('Vincular aula',self.link_knowledge)
        self.k_delete=button('Excluir',self.delete_knowledge,'danger')
        d.addWidget(self.k_edit); d.addWidget(self.k_link); d.addWidget(self.k_delete)
        split.addWidget(detail); split.setSizes([760,300]); split.setStretchFactor(0,3); split.setStretchFactor(1,1)
        results,r=panel(10,6); r.addWidget(label('Resultados dentro das anotações','heading'))
        self.k_notes=table(['Anotação','Localização'],0); self.k_notes.setMinimumHeight(90); r.addWidget(self.k_notes,1)
        row=QHBoxLayout(); self.k_notes_count=label('Digite uma palavra ou frase para pesquisar.','small'); row.addWidget(self.k_notes_count,1)
        row.addWidget(button('Abrir anotação',lambda:self.open_node(selected(self.k_notes)))); r.addLayout(row); v.addWidget(results,2)
        self.k_query.textChanged.connect(lambda _:self.request_knowledge())
        for x in (self.k_type,self.k_subject,self.k_status): x.currentTextChanged.connect(lambda _:self.request_knowledge())
        self.k_table.itemSelectionChanged.connect(self.show_knowledge)
        self.k_table.itemDoubleClicked.connect(lambda _:self.edit_knowledge(selected(self.k_table)))
        self.k_notes.itemDoubleClicked.connect(lambda _:self.open_node(selected(self.k_notes)))
        return w

    def build_plan(self):
        w,v=self.screen('A aprender' if self.is_original else 'Planejamento de estudos','Organize conteúdos futuros por curso e acompanhe seu progresso.')
        cards=QHBoxLayout(); self.plan_metrics={}
        for state in STATES:
            card,l=panel(12,3); l.addWidget(label(state,'small')); number=label('0','metric'); l.addWidget(number); self.plan_metrics[state]=number; cards.addWidget(card,1)
        v.addLayout(cards)
        top=QHBoxLayout(); self.plan_search=line('Pesquisar conteúdo…'); self.plan_course=combo(['Todos os cursos']); self.plan_state=combo(['Todos os estados']+STATES)
        top.addWidget(self.plan_search,1); top.addWidget(self.plan_course); top.addWidget(self.plan_state); top.addWidget(button('+ Novo conteúdo',lambda:self.edit_topic(),'primary')); v.addLayout(top)
        areas=QSplitter(Qt.Orientation.Horizontal); areas.setChildrenCollapsible(False); areas.setHandleWidth(9); v.addWidget(areas,1)
        courses,l=panel(12,8); l.addWidget(label('Progresso por curso','heading'))
        scroll=QScrollArea(); scroll.setWidgetResizable(True); c=QWidget(); c.setObjectName('courseBody'); c.setStyleSheet('QWidget#courseBody {background:'+self.c['surface']+';}'); self.course_layout=QVBoxLayout(c); self.course_layout.setContentsMargins(0,0,0,0); scroll.setWidget(c); l.addWidget(scroll,1); areas.addWidget(courses)
        listing,ls=panel(12,8); self.plan_table=table(['Conteúdo','Curso','Módulo / aula','Situação','Anotação'],0); ls.addWidget(self.plan_table,1)
        actions=QHBoxLayout()
        for text,fn,role in [('Editar',lambda:self.edit_topic(selected(self.plan_table)),None),('Alterar estado',self.change_topic_status,None),('Abrir anotação',self.open_topic,None),('Excluir',self.remove_topic,'danger')]: actions.addWidget(button(text,fn,role))
        actions.addStretch(); ls.addLayout(actions); areas.addWidget(listing); areas.setSizes([250,850]); areas.setStretchFactor(1,1)
        self.plan_search.textChanged.connect(lambda _:self.request_plan())
        self.plan_course.currentTextChanged.connect(lambda _:self.request_plan())
        self.plan_state.currentTextChanged.connect(lambda _:self.request_plan())
        self.plan_table.itemDoubleClicked.connect(lambda _:self.edit_topic(selected(self.plan_table)))
        return w

    def build_sessions(self):
        w,v=self.screen('Sessões de estudo','Registre seu tempo de estudo por dia e matéria.')
        r=QHBoxLayout(); self.s_period=combo(['Todos','Hoje','Esta semana','Este mês']); self.s_subject=combo(['Todas as matérias'])
        r.addWidget(self.s_period); r.addWidget(self.s_subject); r.addStretch(); self.s_total=label('','accent'); r.addWidget(self.s_total)
        r.addWidget(button('+ Registrar sessão',lambda:self.edit_session(),'primary')); v.addLayout(r)
        p,l=panel(); self.s_table=table(['Data','Matéria','Assunto','Duração','Observações'],2); l.addWidget(self.s_table,1)
        row=QHBoxLayout(); row.addWidget(button('Editar sessão',lambda:self.edit_session(selected(self.s_table)))); row.addWidget(button('Excluir',self.remove_session,'danger')); row.addStretch(); l.addLayout(row); v.addWidget(p,1)
        self.s_period.currentTextChanged.connect(lambda _:self.request_sessions()); self.s_subject.currentTextChanged.connect(lambda _:self.request_sessions())
        self.s_table.itemDoubleClicked.connect(lambda _:self.edit_session(selected(self.s_table)))
        return w

    def build_overview(self):
        w,v=self.screen('Visão geral' if self.is_original else 'Olá, Maik','Acompanhe seu ritmo, continue as anotações e organize o próximo estudo.')
        scroll=QScrollArea(); scroll.setWidgetResizable(True); body=QWidget(); body.setObjectName('scrollBody'); body.setStyleSheet('QWidget#scrollBody {background:'+self.c['bg']+';}'); self.overview_layout=QVBoxLayout(body); self.overview_layout.setContentsMargins(0,0,3,0); self.overview_layout.setSpacing(12)
        scroll.setWidget(body); v.addWidget(scroll,1); return w

    def metric_card(self,title,value,note=''):
        c,l=panel(14,6); l.addWidget(label(title,'small')); l.addWidget(label(value,'metric'))
        if note:
            x=label(note,'small'); x.setWordWrap(True); l.addWidget(x)
        return c

    def build_stats(self):
        w,v=self.screen('Estatísticas','Analise o tempo estudado, as matérias e seu progresso.')
        h=QHBoxLayout(); self.stat_period=combo(['Todos','Hoje','Esta semana','Este mês'],'Esta semana'); self.stat_subject=combo(['Todas as matérias'])
        h.addWidget(self.stat_period); h.addWidget(self.stat_subject); h.addStretch(); v.addLayout(h)
        scroll=QScrollArea(); scroll.setWidgetResizable(True); b=QWidget(); b.setObjectName('scrollBody'); b.setStyleSheet('QWidget#scrollBody {background:'+self.c['bg']+';}'); self.stat_layout=QVBoxLayout(b); self.stat_layout.setContentsMargins(0,0,3,0); scroll.setWidget(b); v.addWidget(scroll,1)
        self.stat_period.currentTextChanged.connect(lambda _:self.request_stats()); self.stat_subject.currentTextChanged.connect(lambda _:self.request_stats())
        return w


    # API pública: sinais de intenção e atualização dos widgets.
    def solicitar(self, acao, **dados):
        self.acao_solicitada.emit(acao, dados)

    def mostrar_status(self, mensagem):
        self.status.showMessage(str(mensagem), 6500)

    def definir_backend_conectado(self, conectado=True):
        self.mode_label.setText('Diário de Estudos' if conectado else 'Demonstração · Dados fictícios · Backend não conectado')

    def exibir_dados(self, dados):
        """Recebe uma atualização parcial dos dados de apresentação (veja INTEGRACAO.md)."""
        self._atualizando = True
        self.dados.update(dados)
        try:
            if 'cadernos' in dados or 'pagina_inicial' in dados:
                self.refresh_tree(dados.get('pagina_inicial'))
            if 'conhecimentos' in dados or 'materias' in dados or 'resultados_busca' in dados or 'resumo_biblioteca' in dados or 'resumo_busca' in dados:
                self.refresh_knowledge()
            if 'planejamento' in dados or 'progresso_cursos' in dados or 'contagens_plano' in dados or 'cursos' in dados:
                self.refresh_plan()
            if 'sessoes' in dados or 'materias' in dados or 'total_sessoes' in dados:
                self.refresh_sessions()
            self.refresh_overview()
            self.refresh_stats()
            if 'configuracoes' in dados:
                self.refresh_settings()
            self.goal_status.setText(self.dados.get('resumo_hoje', ''))
        finally:
            self._atualizando = False

    def confirmar_salvamento(self, pagina_id, mensagem='Alterações salvas'):
        """Chamar pelo backend somente depois de salvar com sucesso."""
        draft = self.envios.pop(pagina_id, None)
        if draft:
            if self.rascunhos.get(pagina_id) == draft:
                self.rascunhos.pop(pagina_id, None)
            # Atualiza apenas a cópia visual com o documento que foi enviado.
            self.exibir_dados({'cadernos': self._atualizar_pagina_visual(pagina_id, draft)})
        if pagina_id == self.page_id and pagina_id not in self.rascunhos:
            self.saved_note_label.setText(mensagem)
            self.note_status.setText('Salvo')

    def _atualizar_pagina_visual(self, id, draft):
        return [{**n, **{k: draft[k] for k in ('title', 'body', 'plain')}} if n['id']==id else n
                for n in self.dados.get('cadernos', [])]

    def _item(self, grupo, id):
        return next((x for x in self.dados.get(grupo, []) if x['id'] == id), None)

    def _nodes(self):
        return self.dados.get('cadernos', [])

    def navigate(self, key):
        self.stack.setCurrentWidget(self.views[key])
        self.nav_buttons[key].setChecked(True)
        self.current = key

    def open_node(self, id):
        if self._item('cadernos', id):
            self.navigate('notes')
            self.refresh_tree(id)
            self.tree.setFocus()

    def refresh_tree(self, pick=None):
        old = self.current_id()
        self.tree.blockSignals(True)
        self.tree.clear()
        mapping = {}
        nodes = self._nodes()
        # Apenas renderização da hierarquia fornecida; validação pertence ao backend.
        def add_children(parent=None, tree_parent=None, ancestors=()):
            for n in nodes:
                if n.get('parent') != parent or n['id'] in ancestors or n['id'] in mapping:
                    continue
                icon = {'Caderno':'▣', 'Pasta':'▰', 'Página':'▤'}.get(n['kind'], '▤')
                item = QTreeWidgetItem([f'{icon}  {n["title"]}'])
                item.setData(0, ROLE, n['id'])
                item.setToolTip(0, n['title'])
                if tree_parent:
                    tree_parent.addChild(item)
                else:
                    self.tree.addTopLevelItem(item)
                mapping[n['id']] = item
                add_children(n['id'], item, ancestors + (n['id'],))
        add_children()
        self.tree.expandAll()
        target = pick if pick in mapping else old if old in mapping else next(
            (n['id'] for n in nodes if n['kind']=='Página' and n['id'] in mapping), None)
        if target in mapping:
            self.tree.setCurrentItem(mapping[target])
            self.tree.scrollToItem(mapping[target])
        elif mapping:
            self.tree.setCurrentItem(next(iter(mapping.values())))
        self.tree.blockSignals(False)
        self.on_tree_change(self.tree.currentItem(), None)

    def on_tree_change(self, new, old):
        self.loading_note = True
        id = new.data(0, ROLE) if new else None
        row = self._item('cadernos', id)
        page = bool(row and row['kind']=='Página')
        self.page_id = id if page else None
        self.editor.page_id = self.page_id
        for x in (self.rename_btn, self.delete_btn):
            x.setEnabled(bool(row))
        self.move_btn.setEnabled(bool(row and row['kind']!='Caderno'))
        kind = row['kind'] if row else 'Item'
        self.rename_btn.setText(kind+': renomear')
        self.move_btn.setText('Mover '+kind.lower())
        self.delete_btn.setText('Excluir '+kind.lower())
        for x in (self.note_title, self.tools_frame, self.move_page_btn, self.del_page_btn, self.register_btn):
            x.setEnabled(page)
        self.note_title.setReadOnly(not page)
        self.editor.setReadOnly(not page)
        self.note_status.setText('')
        if page:
            view = {**row, **self.rascunhos.get(id, {})}
            self.crumb.setText(row.get('path', 'Meus cadernos'))
            self.note_title.setText(view['title'])
            self.note_date.setText(row.get('created', ''))
            self.editor.document().setDefaultFont(QFont('Segoe UI', 12))
            self.editor.document().setDefaultStyleSheet('h2 {font-size: 15pt; font-weight: 700;} p {margin-top: 5px; margin-bottom: 7px;}')
            self.editor.setHtml(view.get('body', ''))
            self.editor.moveCursor(QTextCursor.MoveOperation.Start)
            self.saved_note_label.setText('Rascunho temporário' if id in self.rascunhos else 'Editor de anotações')
        else:
            self.crumb.setText(row.get('path','Meus cadernos') if row else 'Meus cadernos')
            self.note_title.setText(row['title'] if row else 'Seu primeiro caderno')
            self.note_date.clear()
            self.editor.setPlainText('Crie uma pasta ou página neste local.' if row else 'Comece com + Caderno no painel à esquerda.')
            self.saved_note_label.clear()
        self.loading_note = False
        self.refresh_tags()

    def on_note_changed(self, *_):
        if self.loading_note or self.page_id is None:
            return
        self.rascunhos[self.page_id] = dict(title=self.note_title.text(), body=self.editor.toHtml(), plain=self.editor.toPlainText())
        self.saved_note_label.setText('Rascunho temporário · não salvo')

    def flush_note(self):
        if self.page_id is not None and self.page_id in self.rascunhos:
            self.saved_note_label.setText('Rascunho enviado · aguardando confirmação')
            self.envios[self.page_id] = dict(self.rascunhos[self.page_id])
            self.solicitar('salvar_anotacao', id=self.page_id, **self.envios[self.page_id])

    def create_node(self, kind):
        title, ok = QInputDialog.getText(self, 'Novo '+kind.lower(), 'Nome:')
        if ok:
            self.solicitar('criar_item', kind=kind, title=title, selecionado=self.current_id())

    def rename_current(self):
        row = self._item('cadernos', self.current_id())
        if row:
            title, ok = QInputDialog.getText(self, 'Renomear', 'Nome:', text=row['title'])
            if ok:
                self.solicitar('renomear_item', id=row['id'], title=title)

    def move_current(self):
        row = self._item('cadernos', self.current_id())
        if not row:
            return
        dest = QComboBox()
        dest.setProperty('useData', True)
        for n in self._nodes():
            if n['kind'] != 'Página' and n['id'] != row['id']:
                dest.addItem(n.get('path', n['title']), n['id'])
        if not dest.count():
            self.mostrar_status('Nenhum destino para exibir.')
            return
        f = Form(self, 'Mover '+row['kind'].lower(), [('Destino', dest)])
        if f.exec():
            self.solicitar('mover_item', id=row['id'], parent=f.values()[0])

    def delete_current(self):
        row = self._item('cadernos', self.current_id())
        if row and self.confirm(f'Excluir “{row["title"]}”?'):
            self.solicitar('excluir_item', id=row['id'])

    def refresh_tags(self):
        clear(self.tag_l)
        row = self._item('cadernos', self.page_id)
        for tag in row.get('tags', []) if row else []:
            self.tag_l.addWidget(button(tag['term'], lambda _, id=tag['id']:self.open_knowledge(id), 'tag'))
        self.tag_l.addStretch()

    def pick_page(self, include_none=True, selected_id=None):
        x = QComboBox()
        x.setProperty('useData', True)
        if include_none:
            x.addItem('Sem vínculo', None)
        for row in self._nodes():
            if row['kind']=='Página':
                x.addItem(row.get('path', '')+' / '+row['title'], row['id'])
        i = x.findData(selected_id)
        if i >= 0:
            x.setCurrentIndex(i)
        return x

    def editable_subject(self, initial=''):
        x = combo(self.dados.get('materias', []))
        x.setEditable(True)
        x.setCurrentText(initial)
        return x

    # Biblioteca — busca, cadastro e vínculos são pedidos ao backend.
    def refresh_knowledge(self, select=None):
        set_combo_items(self.k_subject, ['Todas as matérias']+self.dados.get('materias', []))
        records = self.dados.get('conhecimentos', [])
        populate(self.k_table, [(r['id'], [r['term'], r['meaning'], r['kind'], r['subject'], r['status']]) for r in records],
                 select if select is not None else selected(self.k_table))
        self.k_count.setText(self.dados.get('resumo_biblioteca', ''))
        populate(self.k_notes, [(n['id'], [n['title'], n.get('path', '')]) for n in self.dados.get('resultados_busca', [])])
        self.k_notes_count.setText(self.dados.get('resumo_busca', 'Os resultados da pesquisa serão fornecidos pelo backend.'))
        self.show_knowledge()
        self.refresh_tags()

    def request_knowledge(self):
        if not self._atualizando:
            self.solicitar('buscar_conhecimentos', query=self.k_query.text(), kind=self.k_type.currentText(),
                           subject=self.k_subject.currentText(), status=self.k_status.currentText())

    def search_global(self):
        self.navigate('knowledge')
        self.k_query.blockSignals(True)
        self.k_query.setText(self.global_search.text())
        self.k_query.blockSignals(False)
        self.request_knowledge()

    def show_knowledge(self):
        id = selected(self.k_table)
        row = self._item('conhecimentos', id)
        clear(self.k_links)
        for b in (self.k_edit, self.k_link, self.k_delete):
            b.setEnabled(bool(row))
        self.k_detail_title.setText(row['term'] if row else 'Selecione um conteúdo')
        self.k_meaning.setText(row['meaning'] if row else '')
        self.k_example.setText(f"{row['kind']} · {row['subject']} · {row['status']}\n{row.get('example','')}" if row else '')
        if row:
            for origin in row.get('origins', []):
                h = QHBoxLayout()
                b = button(origin['title'], lambda _, p=origin['id']:self.open_node(p), 'tag')
                b.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
                h.addWidget(b, 1)
                h.addWidget(button('×', lambda _, p=origin['id'], k=id:self.unlink_knowledge(k,p), tip='Remover vínculo'))
                self.k_links.addLayout(h)
        self.k_links.addStretch()

    def register_from_note(self):
        self.edit_knowledge(None, self.editor.textCursor().selectedText().replace('\u2029',' '), self.page_id)

    def _form_action(self, titulo, acao, campos, **extra):
        f = Form(self, titulo, [(legenda, widget) for chave, legenda, widget in campos])
        if f.exec():
            payload = dict(zip([chave for chave, _, _ in campos], f.values()))
            self.solicitar(acao, **extra, **payload)

    def edit_knowledge(self, id=None, term='', page=None):
        row = self._item('conhecimentos', id) or {}
        self._form_action('Editar conhecimento' if row else 'Registrar conhecimento', 'salvar_conhecimento', [
            ('term','Conteúdo',line('Palavra, frase ou conceito',row.get('term',term))),
            ('meaning','Significado',line('Tradução ou definição',row.get('meaning',''))),
            ('kind','Tipo',combo(KINDS,row.get('kind','Palavra'))),
            ('subject','Matéria',self.editable_subject(row.get('subject',''))),
            ('status','Situação',combo(KNOW_STATES,row.get('status','Estudado'))),
            ('example','Exemplo',line('Uma frase de exemplo',row.get('example',''))),
            ('page','Vincular anotação',self.pick_page(True,page))], id=id)

    def open_knowledge(self, id):
        self.navigate('knowledge')
        if self._item('conhecimentos', id):
            self.refresh_knowledge(id)
        else:
            self.solicitar('abrir_conhecimento', id=id)

    def link_knowledge(self):
        id = selected(self.k_table)
        if id is not None:
            self._form_action('Vincular aula', 'vincular_conhecimento',
                              [('page','Anotação',self.pick_page(False))], id=id)

    def unlink_knowledge(self, id, page):
        if self.confirm('Remover o vínculo com esta anotação?'):
            self.solicitar('desvincular_conhecimento', id=id, page=page)

    def delete_knowledge(self):
        id = selected(self.k_table)
        if id is not None and self.confirm('Excluir este conteúdo da biblioteca?'):
            self.solicitar('excluir_conhecimento', id=id)

    # Planejamento
    def refresh_plan(self):
        set_combo_items(self.plan_course, ['Todos os cursos']+self.dados.get('cursos', []))
        for state, metric in self.plan_metrics.items():
            metric.setText(str(self.dados.get('contagens_plano', {}).get(state, '—')))
        clear(self.course_layout)
        for course in self.dados.get('progresso_cursos', []):
            card, l = panel(10,7)
            l.addWidget(label(course['title'],'heading'))
            l.addWidget(label(course.get('description',''),'small'))
            l.addWidget(progress(course.get('percent',0)))
            self.course_layout.addWidget(card)
        self.course_layout.addStretch()
        populate(self.plan_table, [(r['id'],[r['title'],r['course'],r['module']+' / '+r['lesson'],r['status'],r.get('page_title','—')])
                                   for r in self.dados.get('planejamento', [])], selected(self.plan_table))

    def request_plan(self):
        if not self._atualizando:
            self.solicitar('buscar_planejamento', query=self.plan_search.text(),
                           course=self.plan_course.currentText(), status=self.plan_state.currentText())

    def edit_topic(self, id=None):
        r = self._item('planejamento', id) or {}
        self._form_action('Editar conteúdo' if r else 'Novo conteúdo a aprender', 'salvar_topico', [
            ('course','Curso / matéria',self.editable_subject(r.get('course',''))),
            ('module','Módulo',line('Ex.: Mundo 3',r.get('module',''))),
            ('title','Conteúdo',line('Ex.: Tuplas',r.get('title',''))),
            ('lesson','Aula',line('Ex.: Aula 16',r.get('lesson',''))),
            ('status','Situação',combo(STATES,r.get('status','A aprender'))),
            ('node','Anotação',self.pick_page(True,r.get('node')))], id=id)

    def change_topic_status(self):
        id = selected(self.plan_table)
        if id is not None:
            text, ok = QInputDialog.getItem(self,'Situação','Estado:',STATES,0,False)
            if ok:
                self.solicitar('alterar_estado_topico', id=id, status=text)

    def open_topic(self):
        row = self._item('planejamento', selected(self.plan_table))
        if row and row.get('node') is not None:
            self.open_node(row['node'])
        else:
            self.mostrar_status('Nenhuma anotação vinculada.')

    def remove_topic(self):
        id = selected(self.plan_table)
        if id is not None and self.confirm('Excluir este conteúdo do planejamento?'):
            self.solicitar('excluir_topico', id=id)

    # Sessões
    def refresh_sessions(self):
        set_combo_items(self.s_subject, ['Todas as matérias']+self.dados.get('materias', []))
        populate(self.s_table, [(r['id'],[r['date_label'],r['subject'],r['topic'],r['duration_label'],r.get('notes','')])
                               for r in self.dados.get('sessoes', [])], selected(self.s_table))
        self.s_total.setText(self.dados.get('total_sessoes', ''))

    def request_sessions(self):
        if not self._atualizando:
            self.solicitar('buscar_sessoes', period=self.s_period.currentText(), subject=self.s_subject.currentText())

    def edit_session(self,id=None):
        row = self._item('sessoes',id) or {}
        day = QDateEdit(QDate.fromString(row.get('day', QDate.currentDate().toString('yyyy-MM-dd')),'yyyy-MM-dd'))
        day.setCalendarPopup(True)
        day.setDisplayFormat('dd/MM/yyyy')
        minutes = QSpinBox()
        minutes.setRange(1,1440)
        minutes.setValue(row.get('minutes',45))
        minutes.setSuffix(' min')
        self._form_action('Editar sessão' if row else 'Registrar sessão', 'salvar_sessao', [
            ('day','Data',day), ('minutes','Duração',minutes),
            ('subject','Matéria',self.editable_subject(row.get('subject',''))),
            ('topic','Assunto',line('O que estudou?',row.get('topic',''))),
            ('notes','Observações',line('Opcional',row.get('notes','')))], id=id)

    def remove_session(self):
        id = selected(self.s_table)
        if id is not None and self.confirm('Excluir esta sessão?'):
            self.solicitar('excluir_sessao', id=id)

    # Gráficos e indicadores recebem os VALORES PRONTOS; não calculam estatísticas.
    def _metrics(self, metrics):
        r = QHBoxLayout()
        for metric in metrics:
            r.addWidget(self.metric_card(metric['title'], str(metric['value']), metric.get('note','')),1)
        return r

    def _goal_card(self, goals):
        p,l = panel(16,10)
        l.addWidget(label('Suas metas','heading'))
        for goal in goals:
            rr = QHBoxLayout()
            rr.addWidget(label(goal['title']))
            rr.addStretch()
            rr.addWidget(label(goal.get('value',''),'accent'))
            l.addLayout(rr)
            l.addWidget(progress(goal.get('percent',0)))
            l.addWidget(label(goal.get('note',''),'small'))
        l.addWidget(button('Ajustar metas',lambda:self.navigate('settings')))
        l.addStretch()
        return p

    def refresh_overview(self):
        v = self.overview_layout
        clear(v)
        d = self.dados.get('visao_geral',{})
        v.addLayout(self._metrics(d.get('metrics', [
            {'title':x,'value':'—'} for x in ['Estudado hoje','Nesta semana','Conteúdos registrados','A aprender']])))
        r = QHBoxLayout()
        r.addWidget(self._goal_card(d.get('goals',[])),2)
        chart,l = panel()
        l.addWidget(label('Últimos 7 dias · minutos','heading'))
        l.addWidget(Bars(self.c,d.get('series',[])),1)
        r.addWidget(chart,3)
        v.addLayout(r)
        r = QHBoxLayout()
        recent,l = panel()
        l.addWidget(label('Continue seus estudos','heading'))
        for n in d.get('recent',[]):
            l.addWidget(button('▤  '+n['title'],lambda _,id=n['id']:self.open_node(id)))
        l.addWidget(button('Abrir cadernos',lambda:self.navigate('notes'),'primary'))
        l.addStretch()
        r.addWidget(recent,1)
        next_,nl = panel()
        nl.addWidget(label('Próximos conteúdos','heading'))
        for t in d.get('upcoming',[]):
            rr = QHBoxLayout()
            rr.addWidget(label(t['title']),1)
            rr.addWidget(label(t['status'],'small'))
            nl.addLayout(rr)
        nl.addWidget(button('Ver planejamento',lambda:self.navigate('plan')))
        nl.addStretch()
        r.addWidget(next_,1)
        v.addLayout(r)
        v.addStretch()

    def refresh_stats(self):
        set_combo_items(self.stat_subject,['Todas as matérias']+self.dados.get('materias',[]))
        v = self.stat_layout
        clear(v)
        d = self.dados.get('estatisticas',{})
        v.addLayout(self._metrics(d.get('metrics',[
            {'title':x,'value':'—'} for x in ['Tempo total','Sessões','Dias de estudo','Média por dia']])))
        r = QHBoxLayout()
        chart,l = panel()
        l.addWidget(label('Últimos 7 dias · minutos','heading'))
        l.addWidget(Bars(self.c,d.get('series',[])),1)
        r.addWidget(chart,3)
        dist,dl = panel()
        dl.addWidget(label('Tempo por matéria','heading'))
        for item in d.get('subjects',[]):
            rr = QHBoxLayout()
            rr.addWidget(label(item['title']),1)
            rr.addWidget(label(item['value'],'accent'))
            dl.addLayout(rr)
            dl.addWidget(progress(item.get('percent',0)))
        dl.addStretch()
        r.addWidget(dist,2)
        v.addLayout(r)
        v.addWidget(self._goal_card(d.get('goals',[])))
        v.addStretch()

    def request_stats(self):
        if not self._atualizando:
            self.solicitar('buscar_estatisticas', period=self.stat_period.currentText(), subject=self.stat_subject.currentText())

    # Configurações
    def build_settings(self):
        w,v = self.screen('Configurações','Ajuste as metas e proteja suas anotações.')
        p,l = panel(18,12)
        l.addWidget(label('Metas de tempo','heading'))
        f = QFormLayout()
        self.goal_day = QSpinBox()
        self.goal_day.setRange(1,1440)
        self.goal_day.setSuffix(' min')
        self.goal_week = QSpinBox()
        self.goal_week.setRange(1,10080)
        self.goal_week.setSuffix(' min')
        f.addRow('Meta diária',self.goal_day)
        f.addRow('Meta semanal',self.goal_week)
        l.addLayout(f)
        l.addWidget(button('Salvar metas',self.save_goals,'primary'),0,ALIGN.AlignLeft)
        v.addWidget(p)
        p,l = panel(18,10)
        l.addWidget(label('Dados locais','heading'))
        l.addWidget(label('A persistência e a cópia de segurança dependem do backend.','subtitle'))
        l.addWidget(button('Exportar cópia de segurança…',self.backup,'primary'),0,ALIGN.AlignLeft)
        v.addWidget(p)
        p,l = panel()
        l.addWidget(label('Sobre esta versão','heading'))
        l.addWidget(label('Python + PySide6 · Interface desktop nativa'))
        v.addWidget(p)
        v.addStretch()
        return w

    def refresh_settings(self):
        d = self.dados.get('configuracoes',{})
        if 'daily_goal' in d:
            self.goal_day.setValue(d['daily_goal'])
        if 'weekly_goal' in d:
            self.goal_week.setValue(d['weekly_goal'])

    def save_goals(self):
        self.solicitar('salvar_metas', daily_goal=self.goal_day.value(), weekly_goal=self.goal_week.value())

    def backup(self):
        path,_ = QFileDialog.getSaveFileName(self,'Salvar cópia de segurança','diario-backup.sqlite3','Banco SQLite (*.sqlite3);;Todos os arquivos (*)')
        if path:
            self.solicitar('exportar_backup', path=path)

    def closeEvent(self, event):
        if self.rascunhos and not self.confirm('Existem rascunhos não confirmados pelo backend. Fechar e descartar esses rascunhos temporários?'):
            event.ignore()
        else:
            event.accept()
