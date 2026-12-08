"""Gera o banco de exemplo para apresentação: example/exemplo.db e example/documentos/.

Todos os dados são fictícios. Os registros passam pela camada de serviços, então
o histórico de alterações (RS016) é preenchido como no uso real.

As datas são relativas ao dia em que o script roda, para que sempre existam
demandas vencidas, próximas do prazo e folgadas (RS019). Os anexos guardam o
caminho absoluto desta máquina: rode o script de novo no computador da
apresentação para que "Abrir" funcione lá.

    uv run python example/gerar_exemplo.py
"""
import datetime
import sys
from pathlib import Path

PASTA = Path(__file__).resolve().parent
sys.path.insert(0, str(PASTA.parent))

from src.database.base import criar_engine, criar_fabrica_sessoes, criar_tabelas  # noqa: E402
from src.services import (  # noqa: E402
    DemandaService, DocumentoService, ParecerService, SubsidioService, TagService,
)

CAMINHO_DB = PASTA / "exemplo.db"
PASTA_DOCUMENTOS = PASTA / "documentos"
HOJE = datetime.date.today()


def dia(deslocamento: int) -> datetime.date:
    return HOJE + datetime.timedelta(days=deslocamento)


# --- Arquivos de exemplo ------------------------------------------------------

def pdf_simples(linhas: list[str]) -> bytes:
    """PDF de uma página com texto, sem dependências."""
    def escapar(texto: str) -> str:
        return texto.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    texto = "BT /F1 12 Tf 72 770 Td 16 TL " + " ".join(f"({escapar(l)}) '" for l in linhas) + " ET"
    conteudo = texto.encode("latin-1")
    objetos = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>",
        b"<< /Length " + str(len(conteudo)).encode() + b" >>\nstream\n" + conteudo + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
    ]
    saida = bytearray(b"%PDF-1.4\n")
    posicoes = []
    for numero, objeto in enumerate(objetos, start=1):
        posicoes.append(len(saida))
        saida += f"{numero} 0 obj\n".encode() + objeto + b"\nendobj\n"
    inicio_xref = len(saida)
    saida += f"xref\n0 {len(objetos) + 1}\n0000000000 65535 f \n".encode()
    for posicao in posicoes:
        saida += f"{posicao:010d} 00000 n \n".encode()
    saida += f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{inicio_xref}\n%%EOF\n".encode()
    return bytes(saida)


def criar_arquivo(nome: str, linhas: list[str]) -> str:
    caminho = PASTA_DOCUMENTOS / nome
    linhas = ["DOCUMENTO FICTÍCIO - EXEMPLO PARA APRESENTAÇÃO", "", *linhas]
    if caminho.suffix == ".pdf":
        caminho.write_bytes(pdf_simples(linhas))
    else:
        caminho.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    return str(caminho)


# --- Dados ----------------------------------------------------------------------

TAGS = {
    "Licitações": "#3A7BD5",
    "Pessoal": "#8E44AD",
    "Estudantes": "#27AE60",
    "Contratos": "#E67E22",
    "Urgente": "#E74C3C",
    "Ministério Público": "#C0392B",
    "Convênios": "#16A085",
    "Processo seletivo": "#F1C40F",
}

# (dados da demanda, tags, deslocamento da entrada, deslocamento do limite)
DEMANDAS = [
    (dict(titulo="Ofício MPF 87/2026 - acessibilidade nos campi",
          alvo_motivo="Solicitação de informações sobre adequações de acessibilidade nos campi",
          status="Aguardando subsídios", origem_canal="Ofício",
          origem_remetente="Procuradoria da República em Blumenau", origem_destinatario="Reitoria",
          origem_documento="Ofício nº 87/2026", segredo_justica=False,
          observacoes="Pedir levantamento à Diretoria de Infraestrutura de cada campus."),
     ["Ministério Público", "Urgente"], -12, -2),
    (dict(titulo="Recurso contra resultado do Edital 15/2026",
          alvo_motivo="Candidato questiona a pontuação da prova de títulos",
          status="Em análise", origem_canal="E-mail",
          origem_remetente="Comissão do Processo Seletivo", origem_destinatario="Assessoria Jurídica",
          observacoes="Conferir se o recurso foi apresentado dentro do prazo do edital."),
     ["Processo seletivo", "Estudantes"], -6, 1),
    (dict(titulo="Consulta sobre prorrogação de contrato de limpeza",
          alvo_motivo="Possibilidade de prorrogar o contrato de serviços de limpeza por mais 12 meses",
          status="Em andamento", origem_canal="SIGAA",
          origem_remetente="Pró-Reitoria de Administração", origem_destinatario="Assessoria Jurídica",
          origem_documento="Memorando 112/2026"),
     ["Contratos", "Licitações"], -4, 3),
    (dict(titulo="Pedido de redistribuição de servidor",
          alvo_motivo="Análise da legalidade de redistribuição entre institutos federais",
          status="Aguardando Procuradoria", origem_canal="Presencial",
          origem_remetente="Diretoria de Gestão de Pessoas", origem_destinatario="Assessoria Jurídica"),
     ["Pessoal"], -15, 4),
    (dict(titulo="Termo de cooperação com prefeitura municipal",
          alvo_motivo="Minuta de acordo de cooperação técnica para estágios",
          status="Aguardando assinatura do Reitor", origem_canal="E-mail",
          origem_remetente="Coordenação de Extensão", origem_destinatario="Reitoria",
          observacoes="Minuta revisada; falta a assinatura."),
     ["Convênios"], -20, 10),
    (dict(titulo="Mandado de segurança - matrícula fora do prazo",
          alvo_motivo="Subsídios para defesa em mandado de segurança sobre matrícula",
          status="Em andamento", origem_canal="Ofício",
          origem_remetente="Procuradoria Federal junto ao IFC", origem_destinatario="Assessoria Jurídica",
          origem_documento="Ofício PF 33/2026", segredo_justica=True,
          observacoes="Processo em segredo de justiça: não divulgar o nome do estudante."),
     ["Estudantes", "Urgente"], -3, 2),
    (dict(titulo="Dispensa de licitação para equipamentos de laboratório",
          alvo_motivo="Enquadramento da compra de equipamentos de pesquisa como dispensa",
          status="Em análise", origem_canal="SIGAA",
          origem_remetente="Coordenação de Pesquisa", origem_destinatario="Assessoria Jurídica"),
     ["Licitações"], -2, 18),
    (dict(titulo="Acúmulo de cargos - docente",
          alvo_motivo="Verificar compatibilidade de horários em acúmulo de cargos públicos",
          status="Em análise", origem_canal="E-mail",
          origem_remetente="Comissão de Acúmulo de Cargos", origem_destinatario="Assessoria Jurídica"),
     ["Pessoal"], -1, 25),
    (dict(titulo="Ofício MPT sobre terceirizados",
          alvo_motivo="Informações sobre pagamento de verbas a trabalhadores terceirizados",
          status="Em análise", origem_canal="Ofício",
          origem_remetente="Ministério Público do Trabalho", origem_destinatario="Reitoria",
          origem_documento="Ofício MPT 210/2026"),
     ["Ministério Público", "Contratos"], -9, -1),
    (dict(titulo="Revisão do regulamento de estágio",
          alvo_motivo="Análise jurídica da nova resolução de estágios curriculares",
          status="Em andamento", origem_canal="Outro",
          origem_remetente="Pró-Reitoria de Ensino", origem_destinatario="Assessoria Jurídica"),
     ["Estudantes", "Convênios"], -10, 30),
    (dict(titulo="Penalidade a fornecedor por atraso na entrega",
          alvo_motivo="Aplicação de multa contratual por atraso na entrega de mobiliário",
          status="Concluída", origem_canal="SIGAA",
          origem_remetente="Coordenação de Contratos", origem_destinatario="Assessoria Jurídica"),
     ["Contratos"], -60, -40),
    (dict(titulo="Consulta sobre auxílio estudantil",
          alvo_motivo="Critérios de renda para concessão de auxílio permanência",
          status="Concluída", origem_canal="E-mail",
          origem_remetente="Coordenação de Assistência Estudantil", origem_destinatario="Assessoria Jurídica"),
     ["Estudantes"], -45, -30),
]

PARECERES = [
    (dict(numero="PJ-001/2026", assunto="Prorrogação excepcional de contrato de vigilância",
          conclusao="Favorável à prorrogação por até 12 meses", data=datetime.date(2026, 2, 10)),
     ["Contratos"]),
    (dict(numero="PJ-014/2026", assunto="Dispensa de licitação para insumos de pesquisa",
          conclusao="Favorável, observado o limite de valor", data=datetime.date(2026, 4, 3)),
     ["Licitações"]),
    (dict(numero="PJ-027/2026", assunto="Redistribuição de cargo efetivo entre institutos",
          conclusao="Favorável, com anuência das duas instituições", data=datetime.date(2026, 6, 18),
          observacoes="Usado como referência na demanda de redistribuição."),
     ["Pessoal"]),
    (dict(numero="PJ-033/2026", assunto="Acordo de cooperação técnica com município para estágios",
          conclusao="Favorável, com ajustes na cláusula de vigência", data=datetime.date(2026, 7, 22)),
     ["Convênios", "Estudantes"]),
    (dict(numero="PJ-041/2026", assunto="Matrícula fora do prazo por decisão judicial",
          conclusao="Cumprir a decisão e registrar a ressalva", data=datetime.date(2026, 9, 5)),
     ["Estudantes"]),
    (dict(numero="PJ-052/2026", assunto="Aplicação de multa moratória a fornecedor",
          conclusao="Desfavorável à multa máxima; aplicar multa proporcional", data=datetime.date(2026, 10, 14)),
     ["Contratos"]),
    (dict(numero="PJ-058/2026", assunto="Acúmulo de cargo de professor com cargo técnico da saúde",
          conclusao="Desfavorável por incompatibilidade de horários", data=datetime.date(2026, 11, 20)),
     ["Pessoal"]),
    (dict(numero="PJ-009/2025", assunto="Concessão de auxílio permanência a estudantes",
          conclusao="Favorável, conforme critérios do PNAES", data=datetime.date(2025, 8, 12)),
     ["Estudantes"]),
    (dict(numero="PJ-031/2025", assunto="Pregão eletrônico para aquisição de mobiliário",
          conclusao="Favorável à homologação", data=datetime.date(2025, 11, 4)),
     ["Licitações", "Contratos"]),
    (dict(numero="PJ-044/2024", assunto="Regulamento de estágio curricular obrigatório",
          conclusao="Favorável com recomendações", data=datetime.date(2024, 9, 30)),
     ["Estudantes", "Convênios"]),
]

# (índice da demanda, setor, deslocamento da aquisição, resposta)
SUBSIDIOS = [
    (0, "Diretoria de Infraestrutura - Campus Blumenau", -5,
     "Rampas e banheiros adaptados concluídos; elevador previsto para o próximo ano."),
    (0, "Diretoria de Infraestrutura - Campus Araquari", -3,
     "Piso tátil instalado no bloco administrativo; demais blocos em licitação."),
    (2, "Coordenação de Contratos", -2, "Contrato com desempenho satisfatório; preço compatível com o mercado."),
    (5, "Secretaria Acadêmica", -1, "Matrícula realizada em cumprimento à liminar; documentos anexados."),
    (10, "Almoxarifado", -50, "Entrega feita com 18 dias de atraso; nota fiscal anexada."),
]


def main() -> None:
    PASTA_DOCUMENTOS.mkdir(exist_ok=True)
    for arquivo in PASTA_DOCUMENTOS.iterdir():
        arquivo.unlink()
    CAMINHO_DB.unlink(missing_ok=True)

    engine = criar_engine(CAMINHO_DB)
    criar_tabelas(engine)
    fabrica = criar_fabrica_sessoes(engine)
    tags_srv, demandas_srv = TagService(fabrica), DemandaService(fabrica)
    pareceres_srv, subsidios_srv = ParecerService(fabrica), SubsidioService(fabrica)
    documentos_srv = DocumentoService(fabrica)

    tags = {nome: tags_srv.criar(nome=nome, cor=cor).id for nome, cor in TAGS.items()}

    demandas = []
    for dados, nomes_tags, entrada, limite in DEMANDAS:
        demanda = demandas_srv.criar(data_entrada=dia(entrada), data_limite=dia(limite), **dados)
        for nome in nomes_tags:
            demandas_srv.associar_tag(demanda.id, tags[nome])
        demandas.append(demanda.id)

    # Algumas edições, para o histórico mostrar valores anteriores (RF014).
    demandas_srv.editar(demandas[3], observacoes="Enviado à Procuradoria para manifestação.")
    demandas_srv.editar(demandas[2], data_limite=dia(3), observacoes="Prazo ajustado após contato com a PROAD.")
    demandas_srv.editar(demandas[10], observacoes="Multa proporcional aplicada conforme o PJ-052/2026.")

    pareceres = []
    for dados, nomes_tags in PARECERES:
        parecer = pareceres_srv.criar(**dados)
        for nome in nomes_tags:
            pareceres_srv.associar_tag(parecer.id, tags[nome])
        pareceres.append(parecer.id)

    subsidios = []
    for indice, setor, aquisicao, resposta in SUBSIDIOS:
        subsidio = subsidios_srv.criar(
            demanda_id=demandas[indice], setor_fonte=setor, data_aquisicao=dia(aquisicao), resposta=resposta,
        )
        subsidios.append(subsidio.id)
    subsidios_srv.associar_tag(subsidios[3], tags["Estudantes"])

    anexos = [
        ("oficio_mpf_87_2026.pdf", {"demanda_id": demandas[0]},
         ["Ofício nº 87/2026 - Procuradoria da República", "Assunto: acessibilidade nos campi do IFC"], None),
        ("levantamento_acessibilidade_blumenau.pdf", {"subsidio_id": subsidios[0]},
         ["Levantamento de acessibilidade - Campus Blumenau", "Rampas: concluídas", "Elevador: previsto"], None),
        ("recurso_edital_15_2026.eml", {"demanda_id": demandas[1]},
         ["From: comissao.selecao@exemplo.ifc.edu.br", "Subject: Recurso - Edital 15/2026", "",
          "Segue o recurso apresentado pelo candidato."], None),
        ("memorando_112_2026.pdf", {"demanda_id": demandas[2]},
         ["Memorando 112/2026 - PROAD", "Consulta sobre prorrogação do contrato de limpeza"],
         "https://drive.google.com/file/d/EXEMPLO-memorando-112/view"),
        ("minuta_cooperacao_prefeitura.pdf", {"demanda_id": demandas[4]},
         ["Minuta de acordo de cooperação técnica", "Objeto: oferta de vagas de estágio"], None),
        ("liminar_matricula.pdf", {"subsidio_id": subsidios[3]},
         ["Decisão liminar (dados omitidos)", "Processo em segredo de justiça"], None),
        ("parecer_PJ-014-2026.pdf", {"parecer_id": pareceres[1]},
         ["Parecer PJ-014/2026", "Dispensa de licitação para insumos de pesquisa"],
         "https://drive.google.com/file/d/EXEMPLO-parecer-014/view"),
        ("parecer_PJ-052-2026.pdf", {"parecer_id": pareceres[5]},
         ["Parecer PJ-052/2026", "Multa moratória a fornecedor"], None),
        ("nota_fiscal_mobiliario.png", {"subsidio_id": subsidios[4]}, None, None),
        ("anotacoes_reuniao.txt", {"demanda_id": demandas[3]},
         ["Reunião com a DGP sobre a redistribuição.", "Aguardar manifestação da Procuradoria."], None),
    ]
    for nome, dono, linhas, url in anexos:
        if linhas is None:
            caminho = PASTA_DOCUMENTOS / nome
            caminho.write_bytes(arquivo_binario(caminho.suffix))
            caminho = str(caminho)
        else:
            caminho = criar_arquivo(nome, linhas)
        documento = documentos_srv.criar(caminho_arquivo=caminho, **dono)
        if url:
            documentos_srv.editar(documento.id, url_drive=url)
    documentos_srv.associar_tag(documentos_srv.listar()[0].id, tags["Ministério Público"])

    engine.dispose()
    print(f"Banco de exemplo criado em {CAMINHO_DB}")
    print(f"{len(DEMANDAS)} demandas, {len(PARECERES)} pareceres, {len(SUBSIDIOS)} subsídios, "
          f"{len(anexos)} documentos, {len(TAGS)} tags")


def arquivo_binario(extensao: str) -> bytes:
    """PNG 1x1 cinza (único anexo de exemplo que não é texto nem PDF)."""
    assert extensao == ".png"
    return bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108000000003a7e9b55"
        "0000000a49444154789c6360000000020001e221bc330000000049454e44ae426082"
    )


if __name__ == "__main__":
    main()
