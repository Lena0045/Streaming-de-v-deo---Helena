#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meu Streaming - servidor web local em Python puro (somente biblioteca padrao)
com banco de dados SQLite criado automaticamente.

Como usar (a partir da RAIZ do projeto):
    python interface/app.py
Depois abra no navegador:  http://127.0.0.1:8000

Estrutura esperada:
    interface/app.py      -> este arquivo
    interface/index.html  -> modelo da pagina (deve ficar ao lado do app.py)

Tudo que o programa grava fica na pasta "dados", criada na raiz do projeto:
    dados/meu_streaming.db   -> banco SQLite
    dados/videos/            -> o video cadastrado
    dados/tmp/               -> envios em andamento (limpa sozinha)
"""

import html
import os
import re
import shutil
import socket
import sqlite3
import sys
import tempfile
import threading
import traceback
import uuid
from contextlib import contextmanager
from datetime import datetime
from email.utils import formatdate
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlsplit

# ----------------------------------------------------------------------------
# Configuracao
# ----------------------------------------------------------------------------
HOST = os.environ.get("MEU_STREAMING_HOST", "127.0.0.1")
PORT = int(os.environ.get("MEU_STREAMING_PORT", "8000"))
MAX_UPLOAD_BYTES = int(os.environ.get("MEU_STREAMING_MAX_MB", "10240")) * 1024 * 1024  # 10 GB

BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # pasta interface/
RAIZ_DIR = os.path.dirname(BASE_DIR)                    # raiz do projeto
DATA_DIR = os.path.join(RAIZ_DIR, "dados")
VIDEOS_DIR = os.path.join(DATA_DIR, "videos")
TMP_DIR = os.path.join(DATA_DIR, "tmp")
DB_PATH = os.path.join(DATA_DIR, "meu_streaming.db")
TEMPLATE_PATH = os.path.join(BASE_DIR, "index.html")

BLOCO_ENVIO = 1024 * 1024          # leitura do upload em blocos de 1 MB
BLOCO_STREAM = 256 * 1024          # envio do video em blocos de 256 KB
MARGEM_CORPO = 1024 * 1024         # folga para campos de texto do formulario
RESERVA_DISCO = 64 * 1024 * 1024   # espaco livre minimo que sobra apos o envio
LIMITE_DESCARTE = 256 * 1024 * 1024
TAM_MAX_NOME = 120
TAM_MAX_DESCRICAO = 2000

PADRAO_ARQUIVO = re.compile(r"[0-9a-f]{32}\.mp4")
PADRAO_CONTROLE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

LOCK = threading.Lock()  # serializa as operacoes que mexem em banco + arquivo

MENSAGENS_OK = {
    "adicionado": "Vídeo adicionado com sucesso!",
    "editado": "Nome e descrição atualizados.",
    "substituido": "Vídeo substituído com sucesso. O arquivo antigo foi removido.",
    "excluido": "Vídeo excluído. O registro e o arquivo foram removidos.",
}
MENSAGENS_ERRO = {
    "ja_existe": "Já existe um vídeo cadastrado. Use “Substituir vídeo” ou exclua o atual antes de adicionar outro.",
    "sem_video": "Não há vídeo cadastrado para essa operação.",
    "sem_arquivo": "Escolha um arquivo MP4 antes de enviar.",
    "extensao": "O arquivo precisa ter a extensão .mp4.",
    "invalido": "O arquivo não é um MP4 válido (ou o envio chegou incompleto). Nada foi alterado.",
    "grande": "O arquivo é maior que o limite permitido. Nada foi alterado.",
    "sem_espaco": "Não há espaço livre suficiente em disco para receber esse arquivo.",
    "envio": "O envio foi interrompido ou o formulário é inválido. Tente novamente.",
    "nome": "Informe um nome com até %d caracteres." % TAM_MAX_NOME,
    "descricao": "A descrição pode ter no máximo %d caracteres." % TAM_MAX_DESCRICAO,
    "origem": "Requisição bloqueada por segurança (origem diferente do servidor).",
    "banco": "Falha ao acessar o banco de dados. Veja o terminal para detalhes.",
    "disco": "Falha ao gravar ou remover o arquivo no disco. Veja o terminal para detalhes.",
    "interno": "Erro interno inesperado. Veja o terminal para detalhes.",
}


class ErroApp(Exception):
    """Erro previsto; 'codigo' escolhe a mensagem exibida ao usuario."""

    def __init__(self, codigo):
        Exception.__init__(self, codigo)
        self.codigo = codigo


def log(msg):
    sys.stderr.write("[meu_streaming] %s\n" % msg)


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------
def limpar_texto(valor, multilinha=False):
    valor = (valor or "").replace("\r\n", "\n").replace("\r", "\n")
    valor = PADRAO_CONTROLE.sub("", valor)
    if not multilinha:
        valor = " ".join(valor.split())
    return valor.strip()


def nome_seguro(nome):
    nome = (nome or "").replace("\\", "/").split("/")[-1]
    return limpar_texto(nome)[:255]


def formatar_tamanho(n):
    n = float(n)
    for unidade in ("B", "KB", "MB", "GB"):
        if n < 1024 or unidade == "GB":
            return ("%d %s" % (n, unidade)) if unidade == "B" else ("%.2f %s" % (n, unidade))
        n /= 1024.0


def formatar_data(iso):
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m/%Y às %H:%M")
    except (ValueError, TypeError):
        return iso or ""


def remover_arquivo(caminho):
    try:
        os.remove(caminho)
        return True
    except FileNotFoundError:
        return True
    except OSError as e:
        log("Aviso: não foi possível remover %s (%s). Será limpo na próxima inicialização." % (caminho, e))
        return False


def caminho_video(registro):
    """Caminho absoluto do arquivo; None se o nome guardado no banco for suspeito."""
    nome = registro["arquivo"]
    if not PADRAO_ARQUIVO.fullmatch(nome):
        return None
    return os.path.join(VIDEOS_DIR, nome)


def validar_mp4(caminho):
    """
    Percorre as 'caixas' (atoms) de nivel superior do arquivo. Um MP4 integro
    comeca com 'ftyp', possui 'moov' e dados ('mdat' ou 'moof'), e nenhuma
    caixa declara mais bytes do que o arquivo realmente tem (envio truncado).
    """
    try:
        total = os.path.getsize(caminho)
        if total < 32:
            return False
        achados = set()
        pos = 0
        primeira = True
        voltas = 0
        with open(caminho, "rb") as f:
            while pos < total and voltas < 2000000:
                f.seek(pos)
                cab = f.read(16)
                if len(cab) < 8:
                    break
                tam = int.from_bytes(cab[0:4], "big")
                tipo = cab[4:8]
                tam_cab = 8
                if tam == 1:
                    if len(cab) < 16:
                        return False
                    tam = int.from_bytes(cab[8:16], "big")
                    tam_cab = 16
                elif tam == 0:
                    tam = total - pos
                if primeira:
                    if tipo != b"ftyp":
                        return False
                    primeira = False
                if tam < tam_cab:
                    break  # lixo/zeros no final: aceito se o essencial ja apareceu
                if pos + tam > total:
                    return False  # arquivo truncado
                achados.add(tipo)
                pos += tam
                voltas += 1
        return (b"ftyp" in achados and b"moov" in achados
                and (b"mdat" in achados or b"moof" in achados))
    except OSError:
        return False


# ----------------------------------------------------------------------------
# Banco de dados SQLite
# (a mesma estrutura esta documentada em banco_de_dados/estrutura.sql)
# ----------------------------------------------------------------------------
@contextmanager
def conexao():
    con = sqlite3.connect(DB_PATH, timeout=15, isolation_level=None)  # autocommit; transacoes explicitas
    con.row_factory = sqlite3.Row
    try:
        yield con
    finally:
        con.close()


@contextmanager
def transacao(con):
    con.execute("BEGIN IMMEDIATE")
    try:
        yield
        con.execute("COMMIT")
    except BaseException:
        try:
            con.execute("ROLLBACK")
        except sqlite3.Error:
            pass
        raise


def iniciar_armazenamento():
    os.makedirs(VIDEOS_DIR, exist_ok=True)
    os.makedirs(TMP_DIR, exist_ok=True)
    with conexao() as con:
        # id fixo em 1 + CHECK garantem no maximo UM registro de video.
        con.execute("""
            CREATE TABLE IF NOT EXISTS videos (
                id            INTEGER PRIMARY KEY CHECK (id = 1),
                nome          TEXT    NOT NULL CHECK (length(nome) BETWEEN 1 AND %d),
                descricao     TEXT    NOT NULL DEFAULT '',
                data_cadastro TEXT    NOT NULL,
                arquivo       TEXT    NOT NULL UNIQUE,
                nome_original TEXT    NOT NULL DEFAULT '',
                tamanho       INTEGER NOT NULL CHECK (tamanho > 0),
                formato       TEXT    NOT NULL DEFAULT 'mp4'
            )""" % TAM_MAX_NOME)
    reconciliar_armazenamento()


def reconciliar_armazenamento():
    """Na inicializacao: remove sobras de envios interrompidos e arquivos orfaos."""
    registro = obter_video()
    manter = registro["arquivo"] if registro else None
    for nome in os.listdir(VIDEOS_DIR):
        if PADRAO_ARQUIVO.fullmatch(nome) and nome != manter:
            remover_arquivo(os.path.join(VIDEOS_DIR, nome))
    for nome in os.listdir(TMP_DIR):
        if nome.endswith(".part"):
            remover_arquivo(os.path.join(TMP_DIR, nome))


def obter_video():
    with conexao() as con:
        linha = con.execute("SELECT * FROM videos WHERE id = 1").fetchone()
        return dict(linha) if linha else None


def cadastrar_video(nome, descricao, caminho_tmp, nome_original, tamanho):
    arquivo = uuid.uuid4().hex + ".mp4"
    destino = os.path.join(VIDEOS_DIR, arquivo)
    with LOCK:
        if obter_video():
            raise ErroApp("ja_existe")
        os.replace(caminho_tmp, destino)  # mesmo disco: troca atomica
        try:
            with conexao() as con, transacao(con):
                con.execute(
                    "INSERT INTO videos (id, nome, descricao, data_cadastro, arquivo, nome_original, tamanho, formato) "
                    "VALUES (1, ?, ?, ?, ?, ?, ?, 'mp4')",
                    (nome, descricao, datetime.now().isoformat(timespec="seconds"), arquivo, nome_original, tamanho))
        except sqlite3.IntegrityError:
            remover_arquivo(destino)
            # So informa "ja_existe" se isso for mesmo a causa; outras violacoes de
            # restricao (CHECK/NOT NULL) seguem como erro de banco, sem mensagem enganosa.
            if obter_video():
                raise ErroApp("ja_existe")
            raise
        except BaseException:
            remover_arquivo(destino)
            raise


def substituir_video(caminho_tmp, nome_original, tamanho):
    arquivo = uuid.uuid4().hex + ".mp4"
    destino = os.path.join(VIDEOS_DIR, arquivo)
    with LOCK:
        atual = obter_video()
        if not atual:
            raise ErroApp("sem_video")
        os.replace(caminho_tmp, destino)  # novo arquivo ja salvo e validado...
        try:
            with conexao() as con, transacao(con):
                con.execute(
                    "UPDATE videos SET arquivo = ?, nome_original = ?, tamanho = ?, formato = 'mp4' WHERE id = 1",
                    (arquivo, nome_original, tamanho))
        except BaseException:
            remover_arquivo(destino)  # ...se o banco falhar, o antigo continua intacto
            raise
        antigo = caminho_video(atual)
        if antigo and antigo != destino:
            remover_arquivo(antigo)  # so agora o arquivo antigo e apagado


def editar_video(nome, descricao):
    with LOCK, conexao() as con, transacao(con):
        cur = con.execute("UPDATE videos SET nome = ?, descricao = ? WHERE id = 1", (nome, descricao))
        if cur.rowcount == 0:
            raise ErroApp("sem_video")


def excluir_video():
    with LOCK:
        atual = obter_video()
        if not atual:
            raise ErroApp("sem_video")
        with conexao() as con, transacao(con):
            con.execute("DELETE FROM videos WHERE id = 1")
        caminho = caminho_video(atual)
        if caminho:
            remover_arquivo(caminho)


# ----------------------------------------------------------------------------
# Leitor de multipart/form-data em fluxo (nunca carrega o video inteiro na RAM)
# ----------------------------------------------------------------------------
class LeitorMultipart(object):
    def __init__(self, rfile, boundary, tamanho_corpo, limite_arquivo):
        self.rfile = rfile
        self.delim = b"\r\n--" + boundary
        self.restante = tamanho_corpo
        self.limite = limite_arquivo
        self.buf = b"\r\n"       # o "\r\n" inicial deixa a 1a fronteira igual as demais
        self.campos = {}
        self.arquivo = None      # {"nome_original", "caminho", "tamanho"}

    def _ler_mais(self):
        if self.restante <= 0:
            raise ErroApp("envio")
        dados = self.rfile.read(min(BLOCO_ENVIO, self.restante))
        if not dados:
            raise ErroApp("envio")
        self.restante -= len(dados)
        self.buf += dados

    def processar(self):
        estado = "preambulo"
        parte = None
        try:
            while estado != "fim":
                if estado == "preambulo":
                    i = self.buf.find(self.delim)
                    if i < 0:
                        self.buf = self.buf[-len(self.delim):]
                        self._ler_mais()
                        continue
                    self.buf = self.buf[i + len(self.delim):]
                    estado = "apos"
                elif estado == "apos":
                    if len(self.buf) < 2:
                        self._ler_mais()
                        continue
                    marca = self.buf[:2]
                    if marca == b"--":
                        estado = "fim"
                    elif marca == b"\r\n":
                        self.buf = self.buf[2:]
                        estado = "cabecalho"
                    else:
                        raise ErroApp("envio")
                elif estado == "cabecalho":
                    i = self.buf.find(b"\r\n\r\n")
                    if i < 0:
                        if len(self.buf) > 16384:
                            raise ErroApp("envio")
                        self._ler_mais()
                        continue
                    parte = self._abrir_parte(self.buf[:i])
                    self.buf = self.buf[i + 4:]
                    estado = "corpo"
                else:  # corpo
                    i = self.buf.find(self.delim)
                    if i >= 0:
                        self._escrever(parte, self.buf[:i])
                        self._fechar_parte(parte)
                        parte = None
                        self.buf = self.buf[i + len(self.delim):]
                        estado = "apos"
                    else:
                        manter = len(self.delim) - 1  # a fronteira pode estar dividida entre blocos
                        if len(self.buf) > manter:
                            self._escrever(parte, self.buf[:-manter])
                            self.buf = self.buf[-manter:]
                        self._ler_mais()
            self._descartar_resto()
        except BaseException:
            self._cancelar_parte(parte)
            self.limpar()
            raise

    def _descartar_resto(self):
        while self.restante > 0:
            dados = self.rfile.read(min(BLOCO_ENVIO, self.restante))
            if not dados:
                break
            self.restante -= len(dados)

    def _abrir_parte(self, cabecalhos):
        texto = cabecalhos.decode("utf-8", "replace")
        disp = ""
        for linha in texto.split("\r\n"):
            if linha.lower().startswith("content-disposition:"):
                disp = linha
        m_nome = re.search(r'(?:^|[;\s])name="([^"]*)"', disp)
        if not m_nome:
            raise ErroApp("envio")
        m_arq = re.search(r'(?:^|[;\s])filename="([^"]*)"', disp)
        parte = {"nome": m_nome.group(1), "arquivo": None, "fh": None,
                 "caminho": None, "tamanho": 0, "texto": bytearray()}
        if m_arq is not None:
            parte["arquivo"] = m_arq.group(1)
            if parte["nome"] == "arquivo" and parte["arquivo"] != "":
                if self.arquivo is not None:
                    raise ErroApp("envio")
                fd, caminho = tempfile.mkstemp(dir=TMP_DIR, suffix=".part")
                parte["fh"] = os.fdopen(fd, "wb")
                parte["caminho"] = caminho
        return parte

    def _escrever(self, parte, dados):
        if not dados:
            return
        if parte["fh"] is not None:
            parte["tamanho"] += len(dados)
            if parte["tamanho"] > self.limite:
                raise ErroApp("grande")
            parte["fh"].write(dados)
        elif parte["arquivo"] is None:
            parte["texto"].extend(dados)
            if len(parte["texto"]) > 65536:
                raise ErroApp("envio")

    def _fechar_parte(self, parte):
        if parte["fh"] is not None:
            parte["fh"].flush()
            os.fsync(parte["fh"].fileno())
            parte["fh"].close()
            parte["fh"] = None
            if parte["tamanho"] > 0:
                self.arquivo = {"nome_original": nome_seguro(parte["arquivo"]),
                                "caminho": parte["caminho"], "tamanho": parte["tamanho"]}
            else:
                remover_arquivo(parte["caminho"])
        elif parte["arquivo"] is None and parte["nome"] not in self.campos:
            self.campos[parte["nome"]] = parte["texto"].decode("utf-8", "replace")

    def _cancelar_parte(self, parte):
        if parte and parte["fh"] is not None:
            try:
                parte["fh"].close()
            except OSError:
                pass
            parte["fh"] = None
            remover_arquivo(parte["caminho"])

    def limpar(self):
        """Remove o arquivo temporario, se ainda existir (apos sucesso ele ja foi movido)."""
        if self.arquivo is not None:
            remover_arquivo(self.arquivo["caminho"])


# ----------------------------------------------------------------------------
# HTML (modelo index.html)
# ----------------------------------------------------------------------------
def renderizar(modelo, flags, valores):
    """Blocos <!--SE:nome-->...<!--/SE:nome--> e marcadores {{CHAVE}} (valores ja escapados)."""
    padrao = re.compile(r"<!--SE:(\w+)-->(.*?)<!--/SE:\1-->", re.S)
    for _ in range(8):
        novo = padrao.sub(lambda m: m.group(2) if flags.get(m.group(1)) else "", modelo)
        if novo == modelo:
            break
        modelo = novo
    return re.sub(r"\{\{(\w+)\}\}", lambda m: valores.get(m.group(1), ""), modelo)


def montar_pagina(cod_ok, cod_erro):
    with open(TEMPLATE_PATH, "r", encoding="utf-8") as f:
        modelo = f.read()
    esc = lambda s: html.escape(str(s), quote=True)
    msg_ok = MENSAGENS_OK.get(cod_ok, "")
    msg_erro = MENSAGENS_ERRO.get(cod_erro, "")
    registro = None
    try:
        registro = obter_video()
    except sqlite3.Error as e:
        log("Erro ao ler o banco: %s" % e)
        msg_erro = MENSAGENS_ERRO["banco"]
        erro_banco = True
    else:
        erro_banco = False

    disponivel = False
    status = ""
    if registro:
        caminho = caminho_video(registro)
        if not caminho or not os.path.isfile(caminho):
            status = "Arquivo não encontrado no disco"
        elif os.path.getsize(caminho) != registro["tamanho"]:
            status = "Tamanho do arquivo diferente do cadastrado"
        else:
            status = "Disponível"
            disponivel = True

    flags = {
        "ok": bool(msg_ok), "erro": bool(msg_erro),
        "video": bool(registro), "vazio": (registro is None and not erro_banco),
        "disponivel": disponivel, "indisponivel": bool(registro) and not disponivel,
    }
    valores = {"MENSAGEM_OK": esc(msg_ok), "MENSAGEM_ERRO": esc(msg_erro),
               "LIMITE": esc(formatar_tamanho(MAX_UPLOAD_BYTES)), "ANO": str(datetime.now().year),
               "NOME_MAX": str(TAM_MAX_NOME), "DESCRICAO_MAX": str(TAM_MAX_DESCRICAO)}
    if registro:
        valores.update({
            "NOME": esc(registro["nome"]),
            "DESCRICAO": esc(registro["descricao"]),
            "DESCRICAO_TEXTO": esc(registro["descricao"] or "Sem descrição."),
            "NOME_ORIGINAL": esc(registro["nome_original"] or "—"),
            "FORMATO": esc(registro["formato"].upper()),
            "TAMANHO": esc(formatar_tamanho(registro["tamanho"])),
            "DATA": esc(formatar_data(registro["data_cadastro"])),
            "STATUS": esc(status),
            "VIDEO_URL": esc("/video?v=" + registro["arquivo"]),
        })
    return renderizar(modelo, flags, valores).encode("utf-8")


# ----------------------------------------------------------------------------
# Servidor HTTP
# ----------------------------------------------------------------------------
def interpretar_range(valor, tamanho):
    """Retorna (inicio, fim), None (ignorar o cabecalho -> 200) ou '416'."""
    m = re.fullmatch(r"\s*bytes\s*=\s*(\d*)\s*-\s*(\d*)\s*", valor)
    if not m:
        return None  # sintaxe invalida ou varias faixas: responde o arquivo inteiro
    a, b = m.groups()
    if a == "" and b == "":
        return None
    if a == "":
        n = int(b)
        if n == 0:
            return "416"
        return max(0, tamanho - n), tamanho - 1
    ini = int(a)
    fim = int(b) if b != "" else tamanho - 1
    if ini >= tamanho:
        return "416"
    if fim < ini:
        return None
    return ini, min(fim, tamanho - 1)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "MeuStreaming/1.0"
    timeout = 120

    _restante = 0
    _leitor = None

    # ---------- envio de respostas ----------
    def _enviar(self, status, corpo=b"", tipo=None, extra=None, head=False, comprimento=None):
        self.send_response(status)
        if tipo:
            self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(corpo) if comprimento is None else comprimento))
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        if corpo and not head:
            self.wfile.write(corpo)

    def _texto(self, status, texto, head=False):
        self._enviar(status, texto.encode("utf-8"), "text/plain; charset=utf-8", head=head)

    def _redirecionar(self, tipo, codigo):
        self._enviar(303, b"", extra={"Location": "/?%s=%s" % (tipo, quote(codigo)),
                                      "Cache-Control": "no-store"}, comprimento=0)

    # ---------- seguranca basica ----------
    def _host_ok(self):
        if HOST not in ("127.0.0.1", "localhost", "::1"):
            return True
        h = self.headers.get("Host", "")
        h = (h.split("]")[0] + "]") if h.startswith("[") else h.split(":")[0]
        return h.lower() in ("localhost", "127.0.0.1", "[::1]")

    def _origem_ok(self):
        origem = self.headers.get("Origin") or self.headers.get("Referer")
        if not origem:
            return True
        return urlsplit(origem).netloc == self.headers.get("Host", "")

    # ---------- GET / HEAD ----------
    def do_GET(self):
        self._atender(False)

    def do_HEAD(self):
        self._atender(True)

    def _atender(self, head):
        try:
            if not self._host_ok():
                return self._texto(403, "Host não permitido.", head)
            consulta = urlsplit(self.path)
            if consulta.path in ("/", "/index.html"):
                self._pagina(consulta.query, head)
            elif consulta.path == "/video":
                self._video(head)
            else:
                self._texto(404, "Página não encontrada.", head)
        except OSError:
            self.close_connection = True  # navegador fechou a conexao (comum ao avancar o video)
        except Exception:
            log(traceback.format_exc())
            self.close_connection = True
            try:
                self._texto(500, "Erro interno do servidor.", head)
            except OSError:
                pass

    def _pagina(self, consulta, head):
        q = parse_qs(consulta)
        try:
            corpo = montar_pagina(q.get("m", [""])[0], q.get("e", [""])[0])
        except OSError as e:
            log("Não foi possível ler %s: %s" % (TEMPLATE_PATH, e))
            return self._texto(500, "index.html não encontrado ao lado do app.py.", head)
        csp = ("default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; media-src 'self'; "
               "form-action 'self'; base-uri 'none'; frame-ancestors 'none'")
        self._enviar(200, corpo, "text/html; charset=utf-8",
                     {"Cache-Control": "no-store", "Content-Security-Policy": csp}, head)

    def _video(self, head):
        registro = obter_video()
        caminho = caminho_video(registro) if registro else None
        if not caminho:
            return self._texto(404, "Nenhum vídeo cadastrado.", head)
        try:
            arq = open(caminho, "rb")
        except OSError:
            return self._texto(404, "Arquivo de vídeo indisponível.", head)
        with arq:
            st = os.fstat(arq.fileno())
            tamanho = st.st_size
            etag = '"%s-%d-%d"' % (registro["arquivo"][:12], tamanho, st.st_mtime_ns)
            base = {"Accept-Ranges": "bytes", "ETag": etag,
                    "Last-Modified": formatdate(st.st_mtime, usegmt=True),
                    "Cache-Control": "no-cache"}
            tipo = "video/mp4"
            faixa = None
            rng = self.headers.get("Range")
            if rng:
                cond = self.headers.get("If-Range")
                if cond and cond.strip() not in (etag, base["Last-Modified"]):
                    rng = None  # o arquivo mudou: manda tudo de novo
            if rng:
                faixa = interpretar_range(rng, tamanho)
                if faixa == "416":
                    base["Content-Range"] = "bytes */%d" % tamanho
                    return self._enviar(416, b"", tipo, base, comprimento=0)
            elif self.headers.get("If-None-Match") == etag:
                return self._enviar(304, b"", None, base, comprimento=0)

            if faixa:
                ini, fim = faixa
                base["Content-Range"] = "bytes %d-%d/%d" % (ini, fim, tamanho)
                status = 206
            else:
                ini, fim = 0, tamanho - 1
                status = 200
            total = fim - ini + 1
            self._enviar(status, b"", tipo, base, comprimento=total)
            if head:
                return
            arq.seek(ini)
            faltam = total
            while faltam > 0:
                bloco = arq.read(min(BLOCO_STREAM, faltam))
                if not bloco:
                    self.close_connection = True  # arquivo encolheu durante o envio
                    break
                self.wfile.write(bloco)
                faltam -= len(bloco)

    # ---------- POST ----------
    def do_POST(self):
        self._leitor = None
        self._restante = 0
        try:
            if not self._host_ok() or not self._origem_ok():
                raise ErroApp("origem")
            rota = urlsplit(self.path).path
            acoes = {"/adicionar": self._adicionar, "/substituir": self._substituir,
                     "/editar": self._editar, "/excluir": self._excluir}
            if rota not in acoes:
                self.close_connection = True
                return self._texto(404, "Página não encontrada.")
            cl = self.headers.get("Content-Length", "")
            if not cl.isdigit():
                raise ErroApp("envio")
            self._restante = int(cl)
            self._redirecionar("m", acoes[rota]())
        except ErroApp as e:
            self._falhar(e.codigo)
        except (ConnectionError, TimeoutError, socket.timeout):
            self.close_connection = True
        except sqlite3.Error:
            log(traceback.format_exc())
            self._falhar("banco")
        except OSError:
            log(traceback.format_exc())
            self._falhar("disco")
        except Exception:
            log(traceback.format_exc())
            self._falhar("interno")
        finally:
            if self._leitor is not None:
                self._leitor.limpar()

    def _falhar(self, codigo):
        restante = self._leitor.restante if self._leitor is not None else self._restante
        self.close_connection = True
        try:
            if 0 < restante <= LIMITE_DESCARTE:  # le o resto do envio para o navegador receber a resposta
                while restante > 0:
                    dados = self.rfile.read(min(BLOCO_ENVIO, restante))
                    if not dados:
                        break
                    restante -= len(dados)
            self._redirecionar("e", codigo)
        except OSError:
            pass

    def _boundary(self):
        tipo = self.headers.get("Content-Type", "")
        m = re.search(r'boundary=(?:"([^"]+)"|([^;\s]+))', tipo, re.I)
        if not tipo.lower().startswith("multipart/form-data") or not m:
            raise ErroApp("envio")
        return (m.group(1) or m.group(2)).encode("utf-8")

    def _receber_multipart(self):
        boundary = self._boundary()
        if self._restante > MAX_UPLOAD_BYTES + MARGEM_CORPO:
            raise ErroApp("grande")
        if shutil.disk_usage(DATA_DIR).free < self._restante + RESERVA_DISCO:
            raise ErroApp("sem_espaco")
        self._leitor = LeitorMultipart(self.rfile, boundary, self._restante, MAX_UPLOAD_BYTES)
        self._leitor.processar()
        return self._leitor.campos, self._leitor.arquivo

    def _ler_form(self):
        if "application/x-www-form-urlencoded" not in self.headers.get("Content-Type", "").lower():
            raise ErroApp("envio")
        if self._restante > 100000:
            raise ErroApp("envio")
        bruto = self.rfile.read(self._restante)
        self._restante = 0
        dados = parse_qs(bruto.decode("utf-8", "replace"), keep_blank_values=True)
        return dict((k, v[0]) for k, v in dados.items())

    @staticmethod
    def _checar_arquivo(arq):
        if not arq:
            raise ErroApp("sem_arquivo")
        if not arq["nome_original"].lower().endswith(".mp4"):
            raise ErroApp("extensao")
        if not validar_mp4(arq["caminho"]):
            raise ErroApp("invalido")

    def _adicionar(self):
        if obter_video():
            raise ErroApp("ja_existe")
        campos, arq = self._receber_multipart()
        self._checar_arquivo(arq)
        nome = limpar_texto(campos.get("nome"))
        if not nome:
            nome = limpar_texto(os.path.splitext(arq["nome_original"])[0]) or "Meu vídeo"
        descricao = limpar_texto(campos.get("descricao"), True)
        if len(nome) > TAM_MAX_NOME:
            raise ErroApp("nome")
        if len(descricao) > TAM_MAX_DESCRICAO:
            raise ErroApp("descricao")
        cadastrar_video(nome, descricao, arq["caminho"], arq["nome_original"], arq["tamanho"])
        return "adicionado"

    def _substituir(self):
        if not obter_video():
            raise ErroApp("sem_video")
        campos, arq = self._receber_multipart()
        self._checar_arquivo(arq)
        substituir_video(arq["caminho"], arq["nome_original"], arq["tamanho"])
        return "substituido"

    def _editar(self):
        form = self._ler_form()
        nome = limpar_texto(form.get("nome"))
        descricao = limpar_texto(form.get("descricao"), True)
        if not nome or len(nome) > TAM_MAX_NOME:
            raise ErroApp("nome")
        if len(descricao) > TAM_MAX_DESCRICAO:
            raise ErroApp("descricao")
        editar_video(nome, descricao)
        return "editado"

    def _excluir(self):
        form = self._ler_form()
        if form.get("confirmar") != "sim":
            raise ErroApp("envio")
        excluir_video()
        return "excluido"


# ----------------------------------------------------------------------------
# Inicio
# ----------------------------------------------------------------------------
def main():
    if not os.path.isfile(TEMPLATE_PATH):
        print("ERRO: index.html não encontrado em %s" % BASE_DIR)
        print("Coloque o index.html na mesma pasta do app.py (interface/).")
        sys.exit(1)
    try:
        iniciar_armazenamento()
    except (sqlite3.Error, OSError) as e:
        print("ERRO ao preparar o banco/pastas em %s: %s" % (DATA_DIR, e))
        sys.exit(1)
    ThreadingHTTPServer.daemon_threads = True
    try:
        servidor = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as e:
        print("ERRO ao abrir %s:%d (%s). A porta pode estar em uso; defina MEU_STREAMING_PORT." % (HOST, PORT, e))
        sys.exit(1)
    print("Meu Streaming rodando em http://%s:%d  (Ctrl+C para encerrar)" % (HOST, PORT))
    print("Dados em: %s" % DATA_DIR)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nEncerrando...")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
