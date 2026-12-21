"""EXEMPLOS VISUAIS FICTÍCIOS. Não há leitura, gravação nem cálculos de negócio."""
AULA_04 = """
<p><b>Objetivo:</b> Falar sobre idade, sobrenome e profissão.</p>
<h2>Palavras e frases aprendidas</h2>
<p><b>Yourself</b> — você mesmo<br>
<b>About</b> — sobre<br>
<b>Us</b> — nós<br>
<b>Tell</b> — dizer<br>
<b>Interview</b> — entrevista<br>
<b>Job</b> — trabalho<br>
<b>Polite</b> — educado<br>
<b>Age</b> — idade</p>
<h2>Exemplos</h2>
<p><span style="color:#80d6aa">Can you tell us about yourself?</span><br>
Você pode nos dizer sobre você mesmo?</p>
<p>Job interview — Entrevista de emprego</p>
<p><b>How old are you?</b> — Quantos anos você tem?</p>
"""

DADOS_EXEMPLO = {
    "pagina_inicial": 3,
    "materias": ["Inglês", "Programação", "Python", "Git e GitHub"],
    "cursos": ["Inglês", "Python", "Git e GitHub"],
    "cadernos": [
        {"id":1,"parent":None,"kind":"Caderno","title":"Inglês","path":"Inglês"},
        {"id":2,"parent":1,"kind":"Pasta","title":"Módulo 01","path":"Inglês › Módulo 01"},
        {"id":3,"parent":2,"kind":"Página","title":"Aula 04 — Idade, sobrenome e ocupação","path":"Inglês › Módulo 01",
         "created":"19/12/2026","body":AULA_04,
         "tags":[{"id":1,"term":"Yourself"},{"id":2,"term":"About"},{"id":3,"term":"Us"},{"id":4,"term":"Tell"},{"id":5,"term":"Interview"},{"id":6,"term":"Job"},{"id":7,"term":"Polite"},{"id":8,"term":"Age"},{"id":9,"term":"Job interview"}]},
        {"id":4,"parent":2,"kind":"Página","title":"Aula 05 — Everyday English","path":"Inglês › Módulo 01","created":"20/12/2026",
         "body":"<h2>Everyday English</h2><p>Exemplo de uma segunda anotação.</p>"},
        {"id":5,"parent":None,"kind":"Caderno","title":"Programação","path":"Programação"},
        {"id":6,"parent":5,"kind":"Pasta","title":"Python — Curso em Vídeo","path":"Programação › Python — Curso em Vídeo"},
        {"id":7,"parent":6,"kind":"Pasta","title":"Mundo 2","path":"Programação › Python › Mundo 2"},
        {"id":8,"parent":7,"kind":"Página","title":"Estruturas de repetição","path":"Programação › Python › Mundo 2",
         "created":"18/12/2026","body":"<h2>Estruturas de repetição</h2><p>for e while permitem repetir instruções.</p>"},
        {"id":9,"parent":6,"kind":"Pasta","title":"Mundo 3","path":"Programação › Python › Mundo 3"},
        {"id":10,"parent":5,"kind":"Pasta","title":"Git e GitHub","path":"Programação › Git e GitHub"},
        {"id":11,"parent":10,"kind":"Página","title":"Controle de versão","path":"Programação › Git e GitHub",
         "created":"20/12/2026","body":"<h2>Git</h2><p>git status mostra o estado do repositório.</p>"}
    ],
    "conhecimentos":[
        {"id":1,"term":"Yourself","meaning":"Você mesmo","kind":"Palavra","subject":"Inglês","status":"Estudado",
         "example":"Can you tell us about yourself?","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":2,"term":"About","meaning":"Sobre","kind":"Palavra","subject":"Inglês","status":"Estudado","example":"Tell me about yourself.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":3,"term":"Us","meaning":"Nós","kind":"Palavra","subject":"Inglês","status":"Estudado","example":"Tell us.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":4,"term":"Tell","meaning":"Dizer, contar","kind":"Palavra","subject":"Inglês","status":"Em revisão","example":"Tell me your name.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":5,"term":"Interview","meaning":"Entrevista","kind":"Palavra","subject":"Inglês","status":"Estudado","example":"Job interview.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":6,"term":"Job","meaning":"Trabalho","kind":"Palavra","subject":"Inglês","status":"Estudado","example":"I have a new job.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":7,"term":"Polite","meaning":"Educado","kind":"Palavra","subject":"Inglês","status":"Em revisão","example":"Be polite.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":8,"term":"Age","meaning":"Idade","kind":"Palavra","subject":"Inglês","status":"Estudado","example":"What is your age?","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":9,"term":"Job interview","meaning":"Entrevista de emprego","kind":"Frase","subject":"Inglês","status":"Estudado","example":"I have a job interview.","origins":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"}]},
        {"id":10,"term":"while","meaning":"Laço de repetição condicional","kind":"Conceito","subject":"Python","status":"Estudado","example":"while condição:","origins":[{"id":8,"title":"Estruturas de repetição"}]}
    ],
    "resumo_biblioteca":"10 conteúdos de exemplo · 2 em revisão",
    "resultados_busca":[],
    "planejamento":[
        {"id":1,"title":"Tuplas","course":"Python","module":"Mundo 3","lesson":"Aula 16","status":"A aprender","node":None},
        {"id":2,"title":"Listas","course":"Python","module":"Mundo 3","lesson":"Aula 17","status":"A aprender","node":None},
        {"id":3,"title":"Estruturas de repetição","course":"Python","module":"Mundo 2","lesson":"Aula 14","status":"Estudado","node":8,"page_title":"Estruturas de repetição"},
        {"id":4,"title":"Conversação","course":"Inglês","module":"Módulo 01","lesson":"Aula 05","status":"Em estudo","node":4,"page_title":"Everyday English"},
        {"id":5,"title":"Controle de versão","course":"Git e GitHub","module":"Fundamentos","lesson":"Inicial","status":"Estudado","node":11,"page_title":"Controle de versão"}
    ],
    "contagens_plano":{"A aprender":2,"Em estudo":1,"Estudado":2},
    "progresso_cursos":[{"title":"Python","description":"1 de 3 estudados · 33%","percent":33},
                         {"title":"Inglês","description":"0 de 1 estudados · 0%","percent":0},
                         {"title":"Git e GitHub","description":"1 de 1 estudados · 100%","percent":100}],
    "sessoes":[
        {"id":1,"day":"2026-12-21","date_label":"21/12/2026","subject":"Inglês","topic":"Conversação","minutes":60,"duration_label":"1h 00min","notes":"Exemplo"},
        {"id":2,"day":"2026-12-20","date_label":"20/12/2026","subject":"Python","topic":"Repetições","minutes":90,"duration_label":"1h 30min","notes":"Exemplo"},
        {"id":3,"day":"2026-12-19","date_label":"19/12/2026","subject":"Git e GitHub","topic":"Commits","minutes":45,"duration_label":"45min","notes":"Exemplo"}
    ],
    "total_sessoes":"3 sessões · 3h 15min",
    "configuracoes":{"daily_goal":120,"weekly_goal":600},
    "resumo_hoje":"Hoje: 1h / 2h",
    "visao_geral":{
        "metrics":[{"title":"Estudado hoje","value":"1h","note":"Meta diária: 2h"},
                   {"title":"Nesta semana","value":"3h 15min","note":"Meta semanal: 10h"},
                   {"title":"Conteúdos registrados","value":"10","note":"Biblioteca"},
                   {"title":"A aprender","value":"2","note":"Conteúdos pendentes"}],
        "goals":[{"title":"Diária","value":"1h / 2h","percent":50,"note":"Falta 1h"},
                 {"title":"Semanal","value":"3h 15min / 10h","percent":32,"note":"Faltam 6h 45min"}],
        "series":[("15/12",0),("16/12",0),("17/12",0),("18/12",0),("19/12",45),("20/12",90),("21/12",60)],
        "recent":[{"id":3,"title":"Aula 04 — Idade, sobrenome e ocupação"},{"id":8,"title":"Estruturas de repetição"},{"id":11,"title":"Controle de versão"}],
        "upcoming":[{"title":"Tuplas","status":"A aprender"},{"title":"Listas","status":"A aprender"},{"title":"Conversação","status":"Em estudo"}]
    },
    "estatisticas":{
        "metrics":[{"title":"Tempo total","value":"3h 15min"},{"title":"Sessões","value":"3"},{"title":"Dias de estudo","value":"3"},{"title":"Média por dia","value":"1h 05min"}],
        "series":[("15/12",0),("16/12",0),("17/12",0),("18/12",0),("19/12",45),("20/12",90),("21/12",60)],
        "subjects":[{"title":"Python","value":"1h 30min","percent":46},
                    {"title":"Inglês","value":"1h","percent":31},
                    {"title":"Git e GitHub","value":"45min","percent":23}],
        "goals":[{"title":"Diária","value":"1h / 2h","percent":50,"note":"Falta 1h"},
                 {"title":"Semanal","value":"3h 15min / 10h","percent":32,"note":"Faltam 6h 45min"}]
    }
}
