#!/usr/bin/env python3
"""Gera o site estático de hormoniosenutrientes.com.br.

Uso:  python3 tools/build.py            (na raiz do repositório, depois de `npm install`)

Lê os modelos em src/ e escreve, na raiz do repositório, os arquivos publicados
pelo GitHub Pages: index.html, uma pasta por página, assets/css/site.css,
assets/js/site.js, sitemap.xml, robots.txt, site.webmanifest e 404.html.

Dependências: Python 3 com Jinja2 (`pip install jinja2`) e Node (Tailwind CSS via npx).
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = json.loads((SRC / "site.json").read_text(encoding="utf-8"))
IMG = json.loads((SRC / "img" / "manifest.json").read_text(encoding="utf-8"))
ORIGIN = SITE["origin"]
TODAY = dt.date.today().isoformat()

# --------------------------------------------------------------------------- links

def wa_url(message: str) -> str:
    return f"https://wa.me/{SITE['whatsapp']['number']}?text=" + quote(message, safe="!.()")


def maps_url(query: str) -> str:
    return "https://www.google.com/maps/search/?api=1&query=" + quote(query, safe=".")


# A mensagem inicial identifica o local, nunca o motivo clínico da consulta.
messages = SITE["whatsapp"]["messages"]
WA = {key: wa_url(msg if key in {"praia_grande", "santos", "telemedicina", "bioimpedancia"} else messages["geral"])
      for key, msg in messages.items()}
MAPS = {key: maps_url(loc["maps_query"]) for key, loc in SITE["locations"].items()}
F = SITE["faq"]
L = SITE["locations"]
D = SITE["doctor"]
WHATS = SITE["whatsapp"]["display"]

# --------------------------------------------------------------------------- páginas

PAGES = [
    {
        "key": "home",
        "template": "pages/home.j2",
        "path": "",
        "nav": "Início",
        "group": "atendimento",
        "title": "Endocrinologista e nutrólogo em Santos e Praia Grande | Dr. David",
        "og_title": "Endocrinologista e nutrólogo em Santos e Praia Grande | Dr. David Brito Jr",
        "description": "Endocrinologista e nutrólogo em Santos, Praia Grande e na Baixada Santista. Bioimpedância, obesidade, diabetes, tireoide e telemedicina. CRM-SP 112.166.",
        "faq": [F["diferenca"], F["convenio"], F["levar"], F["duracao"], F["telemedicina"], F["valor"], F["preparo"]],
    },
    {
        "key": "aplicativo",
        "template": "pages/aplicativo.j2",
        "path": "nutroterapia-de-bolso/",
        "nav": "Nutroterapia de Bolso",
        "crumb": "Nutroterapia de Bolso",
        "group": "atendimento",
        "title": "Nutroterapia de Bolso | Dr. David Brito Jr",
        "description": "Conheça o aplicativo do consultório: veja exemplos de refeições, substituições, organização da semana e acompanhamento das metas entre consultas.",
        "faq": [],
    },
    {
        "key": "santos",
        "template": "pages/santos.j2",
        "path": "endocrinologista-nutrologo-santos/",
        "nav": "Endocrinologista e Nutrólogo em Santos",
        "crumb": "Santos",
        "group": "atendimento",
        "title": "Endocrinologista e Nutrólogo em Santos | Dr. David Brito Jr",
        "description": "Consultas de Endocrinologia e Nutrologia no Gonzaga, em Santos, com o Dr. David Brito Jr (CRM-SP 112.166). Bioimpedância no local. Agende pelo WhatsApp.",
        "geo_place": "Santos",
        "wa": "santos",
        "faq": [
            {"q": "Onde o Dr. David Brito Jr atende em Santos?",
             "a": f"No bairro do Gonzaga, em dois endereços: Instituto Mendonça Costa ({L['mendonca_costa']['street']}) e Clínica Angiocorpore ({L['angiocorpore']['street']}), esta aos sábados."},
            {"q": "Qual a diferença entre os dois endereços de atendimento em Santos?",
             "a": f"No Instituto Mendonça Costa, o atendimento inclui bioimpedanciometria no local e o agendamento pode ser feito pelo WhatsApp {WHATS} ou telefone {L['mendonca_costa']['phone_display']}. Na Clínica Angiocorpore, o atendimento ocorre aos sábados, sem bioimpedância no local, com agendamento direto pela recepção pelo telefone {L['angiocorpore']['phone_display']}.",
             "link": ["Agendar em Santos pelo WhatsApp", "santos"]},
            {"q": "Pacientes de São Vicente, Guarujá e Cubatão também podem se consultar em Santos?",
             "a": "Sim. Os dois endereços ficam no bairro do Gonzaga, em Santos, com fácil acesso para toda a Baixada Santista. Para quem prefere evitar deslocamentos, há também o atendimento por telemedicina."},
            F["diferenca"], F["convenio"], F["levar"], F["duracao"], F["valor"],
        ],
    },
    {
        "key": "praia_grande",
        "template": "pages/praia-grande.j2",
        "path": "endocrinologista-nutrologo-praia-grande/",
        "nav": "Endocrinologista e Nutrólogo em Praia Grande",
        "crumb": "Praia Grande",
        "group": "atendimento",
        "title": "Endocrinologista e Nutrólogo em Praia Grande | Dr. David Brito Jr",
        "description": "Consultas de Endocrinologia e Nutrologia no Boqueirão, em Praia Grande, com o Dr. David Brito Jr (CRM-SP 112.166). Bioimpedância no consultório.",
        "geo_place": "Praia Grande",
        "wa": "praia_grande",
        "faq": [
            {"q": "Onde fica o consultório em Praia Grande?",
             "a": f"Na {L['praia_grande']['street']}, no bairro Boqueirão, em Praia Grande – SP, uma região central e de fácil acesso para toda a cidade e para o Litoral Sul."},
            {"q": "Como agendar uma consulta em Praia Grande?",
             "a": f"Pelo WhatsApp {WHATS} ou pelo telefone {L['praia_grande']['phone_display']}. A disponibilidade é mediante agendamento.",
             "link": ["Agendar pelo WhatsApp", "praia_grande"]},
            {"q": "A bioimpedância é feita no consultório de Praia Grande?",
             "a": "Sim. A bioimpedanciometria é feita no próprio consultório do Boqueirão, durante a consulta, sem necessidade de agendar o exame à parte."},
            {"q": "Moradores de São Vicente, Mongaguá e Itanhaém também podem se consultar em Praia Grande?",
             "a": "Sim. O consultório no Boqueirão recebe com frequência pacientes de Praia Grande, São Vicente, Mongaguá, Itanhaém e demais cidades da Baixada Santista, além da opção de acompanhamento por telemedicina."},
            F["convenio"], F["levar"], F["duracao"], F["valor"],
        ],
    },
    {
        "key": "bioimpedancia",
        "template": "pages/bioimpedancia.j2",
        "path": "bioimpedancia/",
        "nav": "Bioimpedância",
        "crumb": "Bioimpedância",
        "group": "atendimento",
        "title": "Bioimpedância em Santos e Praia Grande | Dr. David Brito Jr",
        "description": "Bioimpedanciometria feita na consulta: massa muscular, gordura corporal e visceral, água e taxa metabólica basal. Veja preparo, indicações e onde fazer.",
        "wa": "bioimpedancia",
        "faq": [
            F["preparo"],
            {"q": "O exame de bioimpedância dói ou demora?",
             "a": "Não. É um exame rápido, não invasivo e indolor, feito em poucos minutos durante a própria consulta."},
            {"q": "Quem não deve fazer a bioimpedanciometria?",
             "a": "Pessoas com marca-passo cardíaco ou outros dispositivos eletrônicos implantados não devem realizar o exame, pois ele utiliza uma corrente elétrica de baixíssima intensidade. Gestantes também exigem avaliação específica. Informe sempre qualquer dispositivo ou condição clínica ao agendar."},
            {"q": "Com que frequência vale repetir a bioimpedância?",
             "a": "Em geral, o intervalo de 60 a 90 dias permite observar mudanças reais de massa muscular e gordura corporal, evitando confundir resultados com oscilações normais de água de um dia para o outro."},
            {"q": "Onde é feita a bioimpedância?",
             "a": "No Consultório Praia Grande, no Boqueirão, e no Instituto Mendonça Costa, no Gonzaga, em Santos. Nos dois endereços o exame é feito no local."},
            {"q": "Dá para fazer bioimpedância na consulta por telemedicina?",
             "a": "Não há bioimpedância durante a consulta remota. Na telemedicina, a avaliação é adaptada à distância, utilizando peso, circunferência abdominal, exames laboratoriais e rotina clínica para orientar o acompanhamento."},
        ],
    },
    {
        "key": "telemedicina",
        "template": "pages/telemedicina.j2",
        "path": "telemedicina/",
        "nav": "Telemedicina",
        "crumb": "Telemedicina",
        "group": "atendimento",
        "title": "Endocrinologista e Nutrólogo Online | Dr. David Brito Jr",
        "description": "Consulta por vídeo com endocrinologista e nutrólogo para todo o Brasil. Envio prévio de exames e receita digital quando indicada. Agende pelo WhatsApp.",
        "geo_place": "Brasil",
        "wa": "telemedicina",
        "faq": [
            F["telemedicina"],
            {"q": "Posso fazer a primeira consulta por telemedicina ou preciso ir presencialmente antes?",
             "a": "Você pode realizar a primeira consulta on-line sem necessidade de atendimento presencial prévio, conforme regulamentação do Conselho Federal de Medicina. Quando o exame físico presencial for indispensável para alguma investigação específica, essa orientação é feita na própria consulta."},
            {"q": "A receita da consulta on-line vale na minha cidade?",
             "a": "Sim. Quando indicada, a receita digital é emitida com assinatura eletrônica válida em farmácias de todo o Brasil, assim como os pedidos de exames laboratoriais e de imagem."},
            {"q": "O que devo ter em mãos na consulta on-line?",
             "a": "Exames recentes enviados com antecedência, a lista de medicamentos e suplementos em uso, o questionário preenchido e, se tiver em casa, seu peso recente e medida de cintura."},
            F["duracao"], F["valor"],
        ],
    },
    {
        "key": "emagrecimento",
        "template": "pages/emagrecimento.j2",
        "path": "emagrecimento-e-obesidade/",
        "nav": "Emagrecimento e obesidade",
        "crumb": "Emagrecimento e obesidade",
        "group": "especialidades",
        "title": "Obesidade e emagrecimento em Santos e Praia Grande | Dr. David",
        "description": "Tratamento médico da obesidade e emagrecimento em Santos, Praia Grande e telemedicina: bioimpedância, proteção muscular, nutroterapia e Projeto 90 Dias.",
        "wa": "emagrecimento",
        "faq": [
            {"q": "Preciso chegar ao \"peso ideal\" para ter benefícios na saúde?",
             "a": "Não. Em pessoas com excesso de peso, perder de 5% a 10% do peso corporal costuma já melhorar glicemia, pressão arterial, colesterol, triglicerídeos e gordura no fígado."},
            {"q": "Como evitar a perda de massa muscular durante o emagrecimento?",
             "a": "Combinando aporte proteico adequado distribuído nas refeições, déficit calórico bem calculado, treino de força regular e acompanhamento periódico por bioimpedância para ajustar a nutroterapia conforme a resposta do corpo."},
            {"q": "O tratamento sempre inclui medicamento?",
             "a": "Não. A base do cuidado é a nutroterapia individualizada e a mudança de estilo de vida. As terapias farmacológicas entram quando há indicação clínica, sempre após avaliação médica detalhada."},
            {"q": "Por que o acompanhamento é organizado em ciclos de 90 dias?",
             "a": "É o intervalo médio em que conseguimos comparar, com dados objetivos, a evolução de exames laboratoriais, composição corporal e sintomas, ajustando a estratégia para a etapa seguinte."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "diabetes",
        "template": "pages/diabetes.j2",
        "path": "diabetes-e-pre-diabetes/",
        "nav": "Diabetes e pré-diabetes",
        "crumb": "Diabetes e pré-diabetes",
        "group": "especialidades",
        "title": "Diabetes e Pré-diabetes em Santos e PG | Dr. David Brito Jr",
        "og_title": "Diabetes, Pré-diabetes e Resistência à Insulina | Dr. David Brito Jr",
        "description": "Acompanhamento médico de diabetes tipo 2, pré-diabetes e resistência à insulina em Santos, Praia Grande e telemedicina. Metas, HbA1c e nutroterapia.",
        "wa": "diabetes",
        "faq": [
            {"q": "Qual a diferença entre pré-diabetes e diabetes tipo 2?",
             "a": "No pré-diabetes, a glicose no sangue e a hemoglobina glicada já estão acima do ideal, sinalizando resistência à insulina, mas ainda abaixo do critério de diabetes. É uma janela importante em que mudanças no estilo de vida, na composição corporal e, quando indicado, tratamento médico podem prevenir ou retardar a progressão para o diabetes tipo 2."},
            {"q": "Por que a massa muscular ajuda a controlar a glicemia?",
             "a": "Os músculos esqueléticos são o principal destino da glicose circulante após as refeições. Manter ou ganhar massa magra melhora a sensibilidade à insulina e facilita o controle da glicemia ao longo do dia."},
            {"q": "O que mostra o exame de hemoglobina glicada (HbA1c)?",
             "a": "A hemoglobina glicada reflete a média estimada da glicose no sangue nos últimos 2 a 3 meses. Por isso, reavaliar exames e composição corporal em ciclos de 90 dias permite medir com clareza se a estratégia está funcionando."},
            {"q": "Quem tem diabetes pode fazer nutroterapia individualizada?",
             "a": "Sim. A nutroterapia ajusta porções, distribuição de carboidratos, fibras e proteínas à rotina real do paciente e às medicações em uso, evitando restrições radicais difíceis de manter."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "tireoide",
        "template": "pages/tireoide.j2",
        "path": "tireoide-e-hormonios/",
        "nav": "Tireoide e distúrbios hormonais",
        "crumb": "Tireoide e hormônios",
        "group": "especialidades",
        "title": "Tireoide e hormônios em Santos e Praia Grande | Dr. David",
        "og_title": "Tireoide, Menopausa e Distúrbios Hormonais | Dr. David Brito Jr",
        "description": "Endocrinologista em Santos, Praia Grande e telemedicina para hipotireoidismo, hipertireoidismo, nódulos, climatério, menopausa, SOMP (SOP) e saúde hormonal.",
        "wa": "tireoide",
        "faq": [
            {"q": "Quais sintomas costumam levar à investigação da tireoide?",
             "a": "Cansaço persistente, sonolência, intolerância ao frio ou ao calor, palpitações, alterações no intestino, queda de cabelo, irregularidade menstrual e variações inesperadas de peso podem motivar a avaliação clínica e laboratorial (como TSH e T4 livre). Como esses sinais têm várias causas possíveis, o diagnóstico depende sempre de consulta e exames."},
            {"q": "Todo nódulo na tireoide precisa de cirurgia?",
             "a": "Não. A grande maioria dos nódulos tireoidianos é benigna e exige apenas acompanhamento clínico e ultrassonográfico periódico. A necessidade de punção ou outro procedimento depende das características do nódulo no ultrassom e da avaliação do endocrinologista."},
            {"q": "Quando a reposição hormonal na menopausa ou da testosterona é indicada?",
             "a": "Somente após confirmação clínica e laboratorial do diagnóstico e avaliação cuidadosa de riscos, benefícios e contraindicações individuais. Na prática médica baseada em evidências, hormônios não são indicados para fins puramente estéticos ou sem deficiência comprovada."},
            {"q": "O endocrinologista acompanha a síndrome ovariana metabólica poliendócrina (SOMP) e a osteoporose?",
             "a": "Sim. A SOMP, antes chamada síndrome dos ovários policísticos (SOP), frequentemente se liga à resistência à insulina e a alterações hormonais. A osteopenia e a osteoporose também fazem parte do acompanhamento endocrinológico, com exames, tratamento clínico e nutroterapia."},
            F["diferenca"], F["convenio"],
        ],
    },
    {
        "key": "nutrologia",
        "template": "pages/nutrologia.j2",
        "path": "nutrologia-e-massa-magra/",
        "nav": "Nutrologia e massa magra",
        "crumb": "Nutrologia e massa magra",
        "group": "especialidades",
        "title": "Nutrólogo em Santos e Praia Grande | Dr. David Brito Jr",
        "og_title": "Nutrologia Médica, Massa Magra e Metabolismo | Dr. David Brito Jr",
        "description": "Médico nutrólogo (RQE 33.420) em Santos, Praia Grande e telemedicina: ganho de massa magra, sarcopenia, vitaminas, colesterol, triglicerídeos e fígado.",
        "wa": "nutrologia",
        "faq": [
            {"q": "O que trata um médico nutrólogo?",
             "a": "O médico nutrólogo (RQE 33.420) diagnostica e trata alterações ligadas à alimentação e ao metabolismo: obesidade, perda de massa muscular (sarcopenia), dificuldades para ganho de massa magra, deficiências de vitaminas e minerais, dislipidemias (colesterol e triglicerídeos), esteatose hepática e suporte nutricional em doenças crônicas."},
            F["diferenca"],
            {"q": "Todo paciente precisa tomar suplementos ou vitaminas?",
             "a": "Não. Suplementos são ferramentas úteis quando há deficiência confirmada em exames, dificuldade de atingir metas proteicas pela alimentação ou necessidade clínica específica. A base continua sendo a comida de verdade adaptada à sua rotina."},
            {"q": "O que é sarcopenia e por que ela merece atenção?",
             "a": "Sarcopenia é a perda progressiva de massa e força muscular, mais comum com o avançar da idade, no sedentarismo ou após emagrecimentos mal conduzidos. Ela afeta autonomia, metabolismo da glicose e saúde óssea — e pode ser prevenida e tratada com treino de força, proteína adequada e acompanhamento por bioimpedância."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "colesterol",
        "template": "pages/colesterol.j2",
        "path": "colesterol-e-gordura-no-figado/",
        "nav": "Colesterol e gordura no fígado",
        "crumb": "Colesterol e gordura no fígado",
        "group": "especialidades",
        "title": "Colesterol e gordura no fígado em Santos e Praia Grande | Dr. David",
        "og_title": "Colesterol, Triglicerídeos e Gordura no Fígado | Dr. David Brito Jr",
        "description": "Colesterol alto, triglicerídeos e esteatose hepática (gordura no fígado) em Santos, Praia Grande e telemedicina: metas por risco, exames e nutroterapia.",
        "wa": "colesterol",
        "faq": [
            {"q": "Colesterol alto dá sintomas?",
             "a": "Na grande maioria das vezes, não. O colesterol elevado age de forma silenciosa nas artérias ao longo dos anos, e a primeira manifestação pode ser um infarto ou um AVC. Por isso o diagnóstico depende de exames de sangue periódicos, e não da espera por sintomas."},
            {"q": "Qual é o valor ideal de colesterol LDL?",
             "a": "Não há um valor único. A meta depende do risco cardiovascular de cada pessoa: quanto maior o risco — por exemplo, em quem tem diabetes, doença renal ou já teve infarto —, menor deve ser o LDL. A definição da meta é feita na consulta, a partir dos exames e do histórico."},
            {"q": "Gordura no fígado pode regredir?",
             "a": "Em muitos casos, sim. A esteatose hepática metabólica costuma melhorar com a redução da gordura corporal, a mudança da alimentação, a prática de exercícios e o controle da glicemia e dos triglicerídeos. Em pessoas com excesso de peso, perdas de 5% a 10% do peso já costumam reduzir a gordura no fígado. O acompanhamento também verifica se há inflamação ou fibrose, que pedem atenção maior."},
            {"q": "Quem precisa tomar remédio para o colesterol?",
             "a": "A indicação depende do risco cardiovascular, do valor do LDL e da resposta às mudanças de estilo de vida. Pessoas de risco alto ou muito alto geralmente se beneficiam de medicamento desde o início, junto com a nutroterapia; no risco baixo, muitas vezes as mudanças de rotina são suficientes. A decisão é individual e revista periodicamente."},
            {"q": "É preciso jejum para fazer o exame de colesterol?",
             "a": "Na maioria dos casos, não. O perfil lipídico pode ser colhido sem jejum; quando os triglicerídeos vêm muito elevados, o exame pode ser repetido em jejum para confirmação. Siga sempre a orientação do pedido médico e do laboratório."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "menopausa",
        "template": "pages/menopausa.j2",
        "path": "menopausa-e-climaterio/",
        "nav": "Menopausa e climatério",
        "crumb": "Menopausa e climatério",
        "group": "especialidades",
        "title": "Menopausa e Climatério em Santos e Praia Grande | Dr. David Brito Jr",
        "og_title": "Menopausa e Climatério: Avaliação Endocrinológica | Dr. David Brito Jr",
        "description": "Endocrinologista para climatério e menopausa em Santos, Praia Grande e telemedicina: sintomas, peso, massa muscular, ossos e terapia hormonal com critério.",
        "wa": "menopausa",
        "faq": [
            {"q": "Qual a diferença entre climatério e menopausa?",
             "a": "Menopausa é a data da última menstruação, confirmada depois de 12 meses seguidos sem menstruar. Climatério é todo o período de transição: começa alguns anos antes, com ciclos irregulares e sintomas como ondas de calor, e se estende pelos anos seguintes."},
            {"q": "Toda mulher precisa de reposição hormonal na menopausa?",
             "a": "Não. A terapia hormonal é indicada principalmente para mulheres com sintomas que afetam a qualidade de vida, sem contraindicações e, de preferência, antes dos 60 anos ou nos primeiros 10 anos após a menopausa. A decisão é individual e considera riscos, benefícios e a preferência de cada mulher."},
            {"q": "Menopausa engorda?",
             "a": "A queda do estrogênio muda a distribuição da gordura, que passa a se concentrar mais no abdômen, e favorece a perda de massa muscular, o que reduz o gasto de energia. O ganho de peso nessa fase também tem relação com a idade, o sono e a rotina. Por isso acompanhamos a composição corporal, e não só o peso."},
            {"q": "Quais exames são feitos na avaliação do climatério?",
             "a": "Depende da idade e dos sintomas. Em geral avaliamos glicemia, colesterol, função da tireoide, vitamina D e, conforme o risco, a densitometria óssea. Dosagens hormonais ajudam em situações específicas, como a suspeita de menopausa antes dos 45 anos. Os exames ginecológicos de rotina seguem com o ginecologista."},
            {"q": "Quem não pode fazer terapia hormonal tem alternativa?",
             "a": "Sim. Existem medicamentos não hormonais para as ondas de calor, tratamentos locais para o ressecamento vaginal e medidas de estilo de vida que ajudam no sono, no peso e na saúde dos ossos. A escolha é feita na consulta, conforme os sintomas e o histórico."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "sop",
        "template": "pages/sop.j2",
        "path": "sindrome-dos-ovarios-policisticos/",
        "nav": "Síndrome ovariana metabólica poliendócrina (SOMP)",
        "crumb": "Síndrome ovariana metabólica poliendócrina (SOMP)",
        "group": "especialidades",
        "title": "SOMP: síndrome ovariana metabólica poliendócrina | Dr. David Brito Jr",
        "og_title": "SOMP, antes SOP: síndrome ovariana metabólica poliendócrina | Dr. David Brito Jr",
        "description": "Síndrome ovariana metabólica poliendócrina (SOMP), antes chamada SOP, em Santos, Praia Grande e telemedicina: diagnóstico, insulina, peso, pele e nutroterapia.",
        "wa": "sop",
        "faq": [
            {"q": "Quais são os sintomas da SOMP?",
             "a": "Os mais comuns são menstruação irregular ou ausente, acne persistente, aumento de pelos no rosto, no abdômen ou nas costas, queda de cabelo e tendência a ganhar peso na região abdominal. A intensidade varia muito de uma mulher para outra, e nem todos os sinais precisam estar presentes."},
            {"q": "Dá para ter SOMP sem ter cistos no ovário?",
             "a": "Sim. O diagnóstico considera também a irregularidade dos ciclos e os sinais de excesso de andrógenos; a imagem do ultrassom é apenas um dos três critérios. Da mesma forma, ovários de aspecto policístico em uma mulher com ciclos regulares e sem outros sinais não significam SOMP."},
            {"q": "SOMP tem cura?",
             "a": "A SOMP é uma condição crônica, mas tem controle. O tratamento busca regular os ciclos, melhorar a acne e o excesso de pelos, reduzir o risco de diabetes e apoiar o planejamento da gravidez, e muda ao longo da vida conforme os objetivos de cada fase."},
            {"q": "Quem tem SOMP sempre tem resistência à insulina?",
             "a": "Não, mas ela é frequente e pode ocorrer mesmo em mulheres com peso normal. Por isso a avaliação inclui glicemia, hemoglobina glicada, colesterol e triglicerídeos, repetidos periodicamente."},
            {"q": "A SOP mudou de nome?",
             "a": "Sim. Desde maio de 2026, o nome adotado é síndrome ovariana metabólica poliendócrina (SOMP). Síndrome dos ovários policísticos (SOP) continua em uso durante uma transição de três anos. O diagnóstico e o cuidado são os mesmos."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "humor",
        "template": "pages/humor.j2",
        "path": "ansiedade-humor-e-alimentacao/",
        "nav": "Ansiedade, humor e alimentação",
        "crumb": "Ansiedade, humor e alimentação",
        "group": "especialidades",
        "title": "Ansiedade, Humor e Alimentação: Fome Emocional | Dr. David Brito Jr",
        "description": "Fome emocional, vontade de doce e beliscos por ansiedade: como sono, hormônios e nutrientes influenciam o apetite e o humor. Avaliação médica e nutroterapia.",
        "wa": "humor",
        "faq": [
            {"q": "Como diferenciar fome física de fome emocional?",
             "a": "A fome física surge aos poucos, horas depois da última refeição, e é saciada por diferentes alimentos. A fome emocional costuma aparecer de repente, ligada a tensão, tédio ou cansaço, pede um alimento específico e muitas vezes continua mesmo depois de comer. As duas podem coexistir, e observar o momento em que a vontade aparece ajuda a reconhecê-las."},
            {"q": "Ansiedade engorda?",
             "a": "Pode contribuir. O estresse prolongado e as noites mal dormidas alteram hormônios ligados ao apetite, aumentam a preferência por alimentos calóricos e reduzem a disposição para se movimentar. Em outras pessoas, a ansiedade tira o apetite. Por isso a avaliação é individual."},
            {"q": "Remédios para ansiedade ou depressão alteram o peso?",
             "a": "Alguns podem aumentar o apetite ou o peso, outros têm efeito neutro ou contrário, e a resposta varia de pessoa para pessoa. Nunca interrompa um medicamento por conta própria: quando o peso preocupa, conversamos com o psiquiatra que acompanha o caso para ajustar o cuidado em conjunto."},
            {"q": "Falta de vitaminas pode afetar o humor?",
             "a": "Deficiências de ferro, vitamina B12 e folato, entre outras, podem causar cansaço, desânimo e dificuldade de concentração. O diagnóstico é feito por exames, e a reposição só é indicada quando há deficiência comprovada. Suplementos não substituem o tratamento de ansiedade ou depressão."},
            {"q": "Quando a compulsão alimentar precisa de tratamento especializado?",
             "a": "Quando os episódios de comer em excesso com sensação de perda de controle são frequentes e causam sofrimento, pode tratar-se do transtorno de compulsão alimentar. Ele tem tratamento, feito em equipe com psiquiatra e psicólogo; o acompanhamento endocrinológico e nutrológico cuida do metabolismo e da alimentação sem reforçar ciclos de restrição."},
            F["convenio"], F["valor"],
        ],
    },
    {
        "key": "guia",
        "template": "pages/guia.j2",
        "path": "medicamentos-antiobesidade/",
        "nav": "Guia: medicamentos antiobesidade",
        "crumb": "Medicamentos antiobesidade",
        "group": "especialidades",
        "title": "Medicamentos antiobesidade: guia educativo | Dr. David Brito Jr",
        "description": "Como os medicamentos antiobesidade agem no corpo, classes estudadas, indicações, contraindicações e proteção da massa muscular. Guia de endocrinologista.",
        "wa": "emagrecimento",
        "faq": [
            {"q": "Como agem as classes mais modernas de medicamentos antiobesidade?",
             "a": "Classes como os agonistas do receptor de GLP-1 e os duplos agonistas de GIP e GLP-1 atuam em receptores ligados à sinalização de saciedade entre intestino e cérebro, ajudando a reduzir a fome e o chamado ruído alimentar, além de retardar o esvaziamento gástrico e auxiliar no controle glicêmico conforme a classe."},
            {"q": "Quem pode e quem não deve usar medicamentos antiobesidade?",
             "a": "Eles podem integrar o tratamento da obesidade ou do sobrepeso com comorbidades após avaliação médica. Gestantes e lactantes não devem utilizá-los; histórico pessoal ou familiar de carcinoma medular de tireoide ou NEM-2 é contraindicação para certas classes, e o uso puramente estético não é indicação."},
            {"q": "Por que acompanhar a massa muscular durante o uso desses medicamentos?",
             "a": "Em qualquer processo de perda de peso expressiva, parte do peso perdido pode vir de massa magra se não houver cuidado. Garantir aporte proteico adequado, praticar treino de força e acompanhar a composição corporal por bioimpedância ajuda a priorizar a redução de gordura preservando o músculo."},
            {"q": "É necessário acompanhamento médico durante todo o tratamento?",
             "a": "Sim. O acompanhamento médico permite escolher a classe adequada, ajustar doses gradualmente, manejar eventuais efeitos gastrointestinais, monitorar exames e planejar a manutenção de longo prazo, já que a obesidade é uma doença crônica."},
        ],
    },
    {
        "key": "privacidade",
        "template": "pages/privacidade.j2",
        "path": "politica-de-privacidade/",
        "nav": "Política de Privacidade (LGPD)",
        "crumb": "Política de Privacidade",
        "title": "Política de Privacidade (LGPD) | Dr. David Brito Jr",
        "description": "Como o site do Dr. David Brito Jr trata dados pessoais, de acordo com a LGPD.",
        "footer": False,
        "faq": [],
    },
]

# --------------------------------------------------------------------------- dados estruturados (schema.org)

DOCTOR_ID = f"{ORIGIN}/#dr-david-brito-jr"
WEBSITE_ID = f"{ORIGIN}/#website"
PHOTO = f"{ORIGIN}/assets/img/dr-david-brito-jr-endocrinologista-nutrologo-900.jpg"
SPECIALTIES = ["https://schema.org/Endocrine", "https://schema.org/DietNutrition"]
LOCATION_PAGE = {
    "praia_grande": "endocrinologista-nutrologo-praia-grande/",
    "mendonca_costa": "endocrinologista-nutrologo-santos/",
    "angiocorpore": "endocrinologista-nutrologo-santos/",
}
LOCATION_AREAS = {
    "praia_grande": ["Praia Grande", "São Vicente", "Mongaguá", "Itanhaém"],
    "mendonca_costa": ["Santos", "São Vicente", "Guarujá", "Cubatão"],
    "angiocorpore": ["Santos", "São Vicente", "Guarujá", "Cubatão"],
}
MEDICAL_PAGE_ABOUT = {
    "guia": {"@type": "MedicalCondition", "name": "Obesidade"},
    "emagrecimento": {"@type": "MedicalCondition", "name": "Obesidade"},
    "bioimpedancia": {"@type": "MedicalTest", "name": "Bioimpedanciometria"},
    "diabetes": {"@type": "MedicalCondition", "name": "Diabetes mellitus tipo 2 e pré-diabetes"},
    "tireoide": {"@type": "MedicalCondition", "name": "Distúrbios da tireoide e doenças endócrinas"},
    "nutrologia": {"@type": "MedicalSpecialty", "name": "Nutrologia"},
    "colesterol": {"@type": "MedicalCondition", "name": "Dislipidemia e esteatose hepática metabólica",
                   "alternateName": ["Colesterol alto", "Triglicerídeos altos", "Gordura no fígado"]},
    "menopausa": {"@type": "MedicalCondition", "name": "Climatério e menopausa"},
    "sop": {"@type": "MedicalCondition", "name": "Síndrome ovariana metabólica poliendócrina",
            "alternateName": ["SOMP", "PMOS", "Síndrome dos ovários policísticos", "SOP"]},
    "humor": {"@type": "Thing", "name": "Relação entre alimentação, sono, hormônios e bem-estar emocional",
              "alternateName": ["Fome emocional"]},
}


def location_id(key: str) -> str:
    return f"{ORIGIN}/{LOCATION_PAGE[key]}#{L[key]['id']}"


def phone_intl(tel: str) -> str:
    # +551334739109 -> +55-13-3473-9109 ; +5513996655999 -> +55-13-99665-5999
    digits = tel.lstrip("+")
    cc, area, rest = digits[:2], digits[2:4], digits[4:]
    return f"+{cc}-{area}-{rest[:-4]}-{rest[-4:]}"


def node_person() -> dict:
    return {
        "@type": "Person",
        "@id": DOCTOR_ID,
        "name": "David Brito Jr",
        "honorificPrefix": "Dr.",
        "alternateName": [D["name"], D["full_name"]],
        "jobTitle": "Médico endocrinologista e nutrólogo",
        "description": "Médico com Registro de Qualificação de Especialista em Endocrinologia e Metabologia e em Nutrologia. Atende em Santos, Praia Grande e por telemedicina.",
        "url": f"{ORIGIN}/",
        "image": {"@type": "ImageObject", "url": PHOTO, "width": 900, "height": 865},
        "sameAs": [D["instagram_url"], D["linkedin_url"]],
        "knowsLanguage": "pt-BR",
        "knowsAbout": [
            "Endocrinologia e Metabologia", "Nutrologia", "Obesidade", "Emagrecimento",
            "Diabetes mellitus", "Pré-diabetes", "Resistência à insulina",
            "Tireoide", "Hipotireoidismo", "Hipertireoidismo",
            "Climatério e menopausa", "Síndrome ovariana metabólica poliendócrina (SOMP)",
            "Osteoporose", "Colesterol e triglicerídeos", "Esteatose hepática metabólica",
            "Sarcopenia", "Deficiências nutricionais",
            "Bioimpedanciometria", "Composição corporal", "Nutroterapia",
        ],
        "identifier": {"@type": "PropertyValue", "propertyID": "CRM-SP", "value": D["crm_number"]},
        "hasCredential": [
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro profissional",
             "name": D["crm"],
             "recognizedBy": {"@type": "Organization", "name": "Conselho Regional de Medicina do Estado de São Paulo (CREMESP)"}},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro de Qualificação de Especialista",
             "name": f"{D['rqe_endo']} – Endocrinologia e Metabologia"},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Registro de Qualificação de Especialista",
             "name": f"{D['rqe_nutro']} – Nutrologia"},
            {"@type": "EducationalOccupationalCredential", "credentialCategory": "Formação complementar",
             "name": "Preceptorship in Obesity Medicine and Nutrition",
             "recognizedBy": {"@type": "Organization", "name": "Massachusetts General Hospital"}},
        ],
        "memberOf": [
            {"@type": "Organization", "name": "Sociedade Brasileira de Endocrinologia e Metabologia (SBEM)"},
            {"@type": "Organization", "name": "Associação Brasileira de Nutrologia (ABRAN)"},
        ],
        "workLocation": [{"@id": location_id(k)} for k in L],
        "areaServed": [
            {"@type": "City", "name": city}
            for city in ("Santos", "Praia Grande", "São Vicente", "Guarujá", "Cubatão", "Mongaguá", "Itanhaém")
        ],
    }


def node_website() -> dict:
    return {
        "@type": "WebSite",
        "@id": WEBSITE_ID,
        "url": f"{ORIGIN}/",
        "name": "Dr. David Brito Jr",
        "alternateName": [SITE["site_name"], "Hormônios e Nutrientes"],
        "inLanguage": "pt-BR",
        "publisher": {"@id": DOCTOR_ID},
    }


def node_location(key: str) -> dict:
    loc = L[key]
    services = [
        {"@type": "MedicalTherapy", "name": "Consulta em Endocrinologia e Metabologia"},
        {"@type": "MedicalTherapy", "name": "Consulta em Nutrologia e Nutroterapia individualizada"},
    ]
    if loc["bio"]:
        services.append({"@type": "MedicalTest", "name": "Bioimpedanciometria (avaliação da composição corporal)"})
    node = {
        "@type": "Physician",
        "@id": location_id(key),
        "name": f"Dr. David Brito Jr – Endocrinologia e Nutrologia – {loc['name']}",
        "description": f"Consultas de Endocrinologia e Metabologia e de Nutrologia com o Dr. David Brito Jr ({D['crm']}) em {loc['city']} – SP.",
        "url": f"{ORIGIN}/{LOCATION_PAGE[key]}",
        "image": PHOTO,
        "telephone": phone_intl(loc["phone_tel"]),
        "address": {
            "@type": "PostalAddress",
            "streetAddress": loc["street"],
            "addressLocality": loc["city"],
            "addressRegion": loc["state"],
            "postalCode": loc["postal_code"],
            "addressCountry": "BR",
        },
        "hasMap": MAPS[key],
        "medicalSpecialty": SPECIALTIES,
        "areaServed": [{"@type": "City", "name": city} for city in LOCATION_AREAS[key]],
        "employee": {"@id": DOCTOR_ID},
        "availableService": services,
    }
    if loc["whatsapp_message"]:
        node["contactPoint"] = {
            "@type": "ContactPoint",
            "contactType": "Agendamento de consultas (WhatsApp)",
            "telephone": phone_intl(SITE["whatsapp"]["tel"]),
            "url": WA[loc["whatsapp_message"]],
            "availableLanguage": "pt-BR",
        }
    else:
        node["contactPoint"] = {
            "@type": "ContactPoint",
            "contactType": "Agendamento direto pela recepção da clínica",
            "telephone": phone_intl(loc["phone_tel"]),
            "availableLanguage": "pt-BR",
        }
    return node


def node_telemedicine_service() -> dict:
    return {
        "@type": "Service",
        "@id": f"{ORIGIN}/telemedicina/#servico-telemedicina",
        "name": "Teleconsulta de Endocrinologia e Nutrologia",
        "serviceType": "Telemedicina médica em Endocrinologia e Metabologia e Nutrologia",
        "provider": {"@id": DOCTOR_ID},
        "areaServed": {"@type": "Country", "name": "Brasil"},
        "availableChannel": {
            "@type": "ServiceChannel",
            "serviceUrl": f"{ORIGIN}/telemedicina/",
            "servicePhone": phone_intl(SITE["whatsapp"]["tel"]),
            "availableLanguage": "pt-BR",
        },
    }


def node_breadcrumb(page: dict) -> dict:
    return {
        "@type": "BreadcrumbList",
        "@id": f"{page['url']}#breadcrumb",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Início", "item": f"{ORIGIN}/"},
            {"@type": "ListItem", "position": 2, "name": page["crumb"], "item": page["url"]},
        ],
    }


def node_webpage(page: dict) -> dict:
    types = ["WebPage"]
    node = {
        "@id": f"{page['url']}#webpage",
        "url": page["url"],
        "name": page["title"],
        "description": page["description"],
        "inLanguage": "pt-BR",
        "isPartOf": {"@id": WEBSITE_ID},
        "about": {"@id": DOCTOR_ID},
        "primaryImageOfPage": {"@type": "ImageObject", "url": PHOTO},
        "dateModified": page["lastmod"],
    }
    if page["key"] in MEDICAL_PAGE_ABOUT:
        types = ["MedicalWebPage"]
        node["author"] = {"@id": DOCTOR_ID}
        node["reviewedBy"] = {"@id": DOCTOR_ID}
        node["lastReviewed"] = page["lastmod"]
        node["audience"] = {"@type": "Patient"}
        node["about"] = MEDICAL_PAGE_ABOUT[page["key"]]
    if page.get("crumb"):
        node["breadcrumb"] = {"@id": f"{page['url']}#breadcrumb"}
    if page["faq"]:
        types.append("FAQPage")
        node["mainEntity"] = [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in page["faq"]
        ]
    node = {"@type": types if len(types) > 1 else types[0], **node}
    return node


def jsonld(page: dict) -> str:
    graph = [node_webpage(page), node_website(), node_person()]
    if page.get("crumb"):
        graph.append(node_breadcrumb(page))
    if page["key"] == "home":
        graph += [node_location(k) for k in L]
    elif page["key"] == "santos":
        graph += [node_location("mendonca_costa"), node_location("angiocorpore")]
    elif page["key"] == "praia_grande":
        graph.append(node_location("praia_grande"))
    elif page["key"] == "bioimpedancia":
        graph += [node_location("praia_grande"), node_location("mendonca_costa")]
    elif page["key"] == "telemedicina":
        graph.append(node_telemedicine_service())
    data = {"@context": "https://schema.org", "@graph": graph}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


# --------------------------------------------------------------------------- construção

def run(cmd: list[str]) -> None:
    result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    if result.returncode != 0:
        sys.stderr.write(result.stdout + result.stderr)
        raise SystemExit(f"falhou: {' '.join(cmd)}")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:10]


def main() -> None:
    # CSS (Tailwind) e JS
    (ROOT / "assets/css").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets/js").mkdir(parents=True, exist_ok=True)
    run(["npx", "tailwindcss", "-c", "tailwind.config.js", "-i", "src/css/site.css", "-o", "assets/css/site.css", "--minify"])
    shutil.copyfile(SRC / "js/site.js", ROOT / "assets/js/site.js")
    css_version, js_version = digest(ROOT / "assets/css/site.css"), digest(ROOT / "assets/js/site.js")
    # O CSS vai embutido em cada página (uma requisição a menos antes de o conteúdo aparecer).
    css_text = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")

    env = Environment(
        loader=FileSystemLoader(SRC),
        autoescape=select_autoescape(enabled_extensions=("j2",), default=True),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    footer_pages = [p for p in PAGES if p.get("footer", True)]
    footer_groups = {
        "atendimento": [p for p in footer_pages if p.get("group") == "atendimento"],
        "especialidades": [p for p in footer_pages if p.get("group") == "especialidades"],
    }

    # data da última alteração real de cada página (para o sitemap)
    lastmod_file = SRC / "lastmod.json"
    lastmod = json.loads(lastmod_file.read_text()) if lastmod_file.exists() else {}

    def render(page: dict) -> str:
        depth = page["path"].count("/")
        root = "../" * depth
        ctx = dict(site=SITE, img=IMG, wa=WA, maps=MAPS, page=page, root=root, home=root,
                   css_version=css_version, js_version=js_version, footer_pages=footer_pages,
                   footer_groups=footer_groups, jsonld=jsonld(page),
                   inline_css=css_text.replace("../fonts/", f"{root}assets/fonts/"))
        return env.get_template(page["template"]).render(**ctx)

    for page in PAGES:
        page.setdefault("wa", None)
        page.setdefault("geo_place", None)
        page.setdefault("og_title", None)
        page.setdefault("robots", None)
        page["url"] = f"{ORIGIN}/{page['path']}"
        # 1ª passada com data provisória só para medir se o conteúdo mudou
        page["lastmod"] = "0000-00-00"
        stable = re.sub(r"\?v=[0-9a-f]+", "", render(page))  # ignora a versão do JS
        stable = re.sub(r"<style>.*?</style>", "", stable, flags=re.S)  # e o CSS embutido
        fingerprint = hashlib.sha256(stable.encode("utf-8")).hexdigest()[:16]
        record = lastmod.get(page["path"] or "/", {})
        if record.get("hash") != fingerprint:
            record = {"hash": fingerprint, "date": TODAY}
        lastmod[page["path"] or "/"] = record
        page["lastmod"] = record["date"]
        html = render(page)
        out = ROOT / page["path"] / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(html, encoding="utf-8")
        print(f"{page['path'] or '/':45} {len(html.encode('utf-8')) / 1024:6.1f} KB  título {len(page['title'])} car. · descrição {len(page['description'])} car.")
    lastmod_file.write_text(json.dumps(lastmod, indent=1, ensure_ascii=False) + "\n")

    # página de erro (endereços absolutos, pois é servida em qualquer caminho)
    not_found = {
        "key": "404", "template": "pages/404.j2", "path": "404.html", "title": "Página não encontrada | Dr. David Brito Jr",
        "description": "A página procurada não existe ou mudou de endereço.", "url": f"{ORIGIN}/404.html",
        "wa": None, "geo_place": None, "og_title": None, "robots": "noindex, follow", "faq": [], "lastmod": TODAY,
    }
    # CSS embutido: a página de erro funciona em qualquer endereço, mesmo fora do domínio oficial
    inline_css = css_text.replace("../fonts/", f"{ORIGIN}/assets/fonts/")
    ctx = dict(site=SITE, img=IMG, wa=WA, maps=MAPS, page=not_found, root=f"{ORIGIN}/", home=f"{ORIGIN}/",
               css_version=css_version, js_version=js_version, footer_pages=footer_pages,
               footer_groups=footer_groups, jsonld="{}", inline_css=inline_css)
    (ROOT / "404.html").write_text(env.get_template("pages/404.j2").render(**ctx), encoding="utf-8")

    # sitemap, robots e manifesto
    urls = "\n".join(
        f"  <url>\n    <loc>{p['url']}</loc>\n    <lastmod>{p['lastmod']}</lastmod>\n  </url>" for p in PAGES
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + urls + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        "# hormoniosenutrientes.com.br\nUser-agent: *\nAllow: /\nDisallow: /src/\nDisallow: /tools/\n\n"
        f"Sitemap: {ORIGIN}/sitemap.xml\n", encoding="utf-8")
    manifest = {
        "name": SITE["site_name"],
        "short_name": "Dr. David Brito Jr",
        "lang": "pt-BR",
        "start_url": "./",
        "display": "browser",
        "background_color": "#F6F5EF",
        "theme_color": "#1B4D3E",
        "icons": [
            {"src": "assets/img/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "assets/img/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "assets/img/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (ROOT / "site.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"CSS {(ROOT / 'assets/css/site.css').stat().st_size / 1024:.1f} KB · JS {(ROOT / 'assets/js/site.js').stat().st_size / 1024:.1f} KB · {len(PAGES)} páginas")


if __name__ == "__main__":
    main()
