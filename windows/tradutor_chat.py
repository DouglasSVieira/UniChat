#!/usr/bin/env python3
"""
UniChat - tradutor universal de chat de jogos (v1.2)
v1.0: primeira versao publica. Nasceu das versoes de
teste v15 a v25, testadas em chat real de jogo.
Windows: mesmo codigo, camada de plataforma separada —
captura com Pillow, OCR com Tesseract embutido no .exe,
selecao de area desenhada na tela, deteccao da janela do
jogo e envio pro chat pelas APIs do Windows. Na primeira
abertura baixa os modelos offline (~161 MB) sozinho; ate
la, traduz pela internet. Voz por enquanto so no Linux.
v25 (teste): visual proprio "forja noturna" (referencias:
HUD de jogo, Discord/Steam escuros e o Cavaleiro do
Douglas): fundo indigo quase preto, ouro velho nos
detalhes, verde-agua nas traducoes, escudo desenhado
no topo e cartoes com borda. Janela do jeito que o
usuario quiser, escolha salva em
~/.config/unichat_visual.json: Compacta (menor, so o
essencial), Normal (arrastavel e redimensionavel) e
Tela cheia (Esc volta). Overlay no mesmo visual.
v24: limpa sozinho quando o chat do jogo fecha. Depois
de 5 capturas seguidas sem nenhuma linha de jogador
(chat fechado / so lixo de textura na area), a tela de
traducoes e o overlay sao limpos uma unica vez e volta
pra "Aguardando chat...". Nao apaga historico, notas
nem as linhas ja vistas (senao retraduzia tudo quando o
chat reabrisse). Traducao que ainda estava na fila e
descartada e liberada, pra nao sujar a tela depois da
limpeza nem sumir pra sempre. Botao "Excluir nota" e
"Excluir todas" no painel de Notas.
v23: rede de seguranca + correcoes P0, depois de ler
codigo aberto de tradutores que funcionam (OpenCircle
MIT; AurexTranslator GPL so como ideia, sem copiar
codigo; RSTGameTranslation so ideias do README):
- "blood moon"/"pobx cash" na mensagem de jogador nao
  sao mais descartados (linha de servidor sai pelo
  formato/nome, nao pela palavra do assunto);
- mensagem de uma palavra ("help", "gg") traduz;
- nome nao e mais mutilado pelo cargo ("proplayer"
  nao vira "player", "godlike" nao vira "like"): cargo
  so casa como palavra separada ou entre colchetes;
- linha so vira "vista" DEPOIS de traduzir com sucesso
  (antes: se a traducao falhasse, sumia pra sempre);
  enquanto traduz fica "em voo" pra nao duplicar, e
  fila maior que 15 nao descarta mais o resto;
- segunda leitura OCR com limiar tambem quando ALGUMA
  linha de chat ficou de fora (antes so quando nenhuma
  entrava, ex. a linha do [MOD] no video), mesclando
  com a primeira sem duplicar, com espera de 2s entre
  leituras extras pra nao dobrar o OCR toda captura.
Testes automaticos em testes_unichat.py (rodar antes
de cada versao): python3 testes_unichat.py
v22: glossario Pobx (nome de item/mod nao traduz:
High Voltage, Tactical AR, LSS-1, PoBx Cash etc. sao
protegidos antes de traduzir e voltam intactos);
historico no overlay (ultimas 50 traducoes com hora,
salvas em ~/.config/unichat_historico.json, overlay
mostra as ultimas 20 e tem botao Copiar historico).
RapidOCR testado lado a lado: le o texto colorido, mas
pesa ~500 MB de dependencias e leva ~2s por captura
na VM de teste (o loop e de 0,4s) e cola as palavras
sem espaco. Pesado/lento pro UniChat: mantido o
Tesseract, que ja le o chat com a segunda leitura
com limiar da v21.
v21: overlay ja abre mostrando as ultimas traducoes
(antes abria vazio: so mostrava traducao nova depois
de aberto); area de captura mais alta (as linhas de
baixo do chat, ex. [MOD] eeasygoing, ficavam fora);
filtro aceita linha de mod/cargo com colchete garblado
pelo OCR e linha de continuacao (frase quebrada em
dois), sem abrir pra lixo de textura.
v20: velocidade. Dedup com teto de 60 linhas recentes
(antes comparava com TODAS as linhas da sessao e ia
ficando lento com o tempo), beam=1 no offline, captura
a cada 0,4s. Versao pequenininha no titulo e no topo.
v19: traducao OFFLINE PT<->EN com modelos Argos/Opus-MT
(161 MB os dois sentidos) rodando direto no CTranslate2,
sem internet e sem o pacote pesado do Argos. Se o modelo
offline nao estiver instalado, cai pro `trans` (internet)
como antes. Nova aba de Notas: salvar frase traduzida pra
copiar/usar depois. Base v18 intacta: auto-pausa, Alt+T,
overlay arrastavel, frases rapidas, voz.
Correcao da v11 (2026-12-11 01:41): na v11 o Detectar usava
a area salva se ela existisse, entao a selecao nao aparecia
— o Douglas clicou e nada abriu. A ideia dele era: o
Detectar SEMPRE abre a caixa de selecao para registrar a
area exata; depois disso, basta clicar em Iniciar que ele
usa a area salva sozinho, todas as vezes. Entao agora:
- Detectar = abre a selecao, registra e salva a area exata.
- Iniciar = usa a area salva, sem precisar detectar de novo.
"""
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import urllib.request
import zipfile
import time
import tkinter as tk
from tkinter import ttk, scrolledtext
import difflib
import re
import os
import signal
import shutil
import queue
import glob
import json
from collections import deque

import unichat_universal as uni

# --- camada de plataforma (Linux / Windows) ---
# O resto do programa nao sabe em qual sistema esta: quem
# muda e captura de tela, OCR, selecao de area, deteccao da
# janela do jogo e envio pro chat (funcoes mais abaixo).
E_WINDOWS = sys.platform.startswith("win")
FONTE = "Segoe UI" if E_WINDOWS else "DejaVu Sans"


def pasta_config():
    """Onde ficam geometria, historico, notas e preferencias."""
    if E_WINDOWS:
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "UniChat")
    return os.path.expanduser("~/.config")


def pasta_dados():
    """Onde ficam os modelos offline baixados."""
    if E_WINDOWS:
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "UniChat")
    return os.path.expanduser("~/.local/share/argos-translate")


def pasta_programa():
    """Pasta do .exe (Windows empacotado) ou do script."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def pasta_recursos():
    """Pasta dos arquivos embutidos no .exe (PyInstaller)."""
    return getattr(sys, "_MEIPASS", pasta_programa())


GEOMETRIA_FILE = os.path.join(pasta_config(), "tradutor_chat_geometria.txt")
PID_FILE = os.path.join(pasta_config(), "tradutor_chat.pid")
IDIOMAS_SAIDA = dict(uni.NOMES_MENU)
VERSAO = "v1.2"
INTERVALO = 0.4  # segundos entre capturas (v20; era 0.8 na v19)

# --- v25: visual "forja noturna" + modos de janela ---
# Referencias misturadas de proposito pra nao parecer
# clone de nenhum: HUD de jogo (contraste alto), apps
# escuros tipo Discord/Steam (cartoes, pilulas) e o
# Cavaleiro do Douglas (escudo + ouro velho).
COR = {
    "fundo": "#12101d",      # indigo quase preto
    "cartao": "#1b1830",     # cartao sobre o fundo
    "cartao2": "#241f42",    # cartao em destaque/hover
    "borda": "#3a3266",
    "ouro": "#d9a441",       # ouro velho (detalhe/acento)
    "ouro_claro": "#f2c96d",
    "texto": "#f3ead8",      # pergaminho
    "suave": "#a79fc4",      # texto secundario
    "traducao": "#5eead4",   # verde-agua: linha traduzida
    "perigo": "#f87171",
}
VISUAL_FILE = os.path.join(pasta_config(), "unichat_visual.json")
MODOS_JANELA = ("Compacta", "Normal", "Tela cheia")


def normalizar_modo(modo):
    """Modo salvo invalido cai pra Normal (nunca quebra)."""
    return modo if modo in MODOS_JANELA else "Normal"


def geometria_modo(modo, largura_tela, altura_tela):
    """Tamanho/posicao de cada modo (None = tela cheia).

    Compacta: menor, canto inferior direito.
    Normal: tamanho de sempre, arrastavel/redimensionavel.
    Tela cheia: sem geometria, usa -fullscreen do Tk.
    """
    modo = normalizar_modo(modo)
    if modo == "Tela cheia":
        return None
    if modo == "Compacta":
        w, h = 420, 360
    else:
        w, h = 560, 540
    w = min(w, max(320, largura_tela - 20))
    h = min(h, max(280, altura_tela - 40))
    x = max(0, largura_tela - w - 16)
    y = max(0, altura_tela - h - 36)
    return f"{w}x{h}+{x}+{y}"


def carregar_modo_janela(caminho=VISUAL_FILE):
    try:
        with open(caminho) as f:
            return normalizar_modo(json.load(f).get("modo"))
    except Exception:
        return "Normal"


def salvar_modo_janela(modo, caminho=VISUAL_FILE):
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        with open(caminho, "w") as f:
            json.dump({"modo": normalizar_modo(modo)}, f)
        return True
    except Exception:
        return False

def rodar(cmd, entrada=None, timeout=20):
    try:
        extra = {}
        if E_WINDOWS:
            # sem piscar janela preta de console a cada OCR
            extra["creationflags"] = subprocess.CREATE_NO_WINDOW
        r = subprocess.run(cmd, input=entrada, capture_output=True,
                           text=True, timeout=timeout, **extra)
        return r.stdout.strip()
    except Exception:
        return ""

# --- v19: traducao offline (Argos/Opus-MT via CTranslate2) ---
# So PT<->EN tem modelo offline (161 MB). Outros idiomas e
# qualquer falha caem pro `trans` online, igual a v18.
_MODELOS = {}
_MODELOS_LOCK = threading.Lock()
_OFFLINE_OK = None  # None=nao testou, True/False depois

def _achar_modelo(origem, destino):
    padroes = [
        os.path.join(pasta_dados(), "packages",
                     f"translate-{origem}_{destino}*"),
        os.path.join(pasta_dados(), "modelos",
                     f"translate-{origem}_{destino}*"),
        os.path.join(pasta_programa(), "modelos",
                     f"translate-{origem}_{destino}*"),
        os.path.expanduser(
            f"~/tradutor-7dtd/modelos/translate-{origem}_{destino}*"),
    ]
    for padrao in padroes:
        for pasta in sorted(glob.glob(padrao)):
            if os.path.exists(os.path.join(pasta, "model", "model.bin")):
                return pasta
    return ""

def _carregar_modelo(origem, destino):
    """Carrega (uma vez so) o modelo offline do par, ou None."""
    global _OFFLINE_OK
    chave = (origem, destino)
    with _MODELOS_LOCK:
        if chave in _MODELOS:
            return _MODELOS[chave]
        modelo = None
        pasta = _achar_modelo(origem, destino)
        if pasta:
            try:
                import ctranslate2
                import sentencepiece as spm
                sp = spm.SentencePieceProcessor(
                    model_file=os.path.join(pasta, "sentencepiece.model"))
                tr = ctranslate2.Translator(
                    os.path.join(pasta, "model"), device="cpu",
                    inter_threads=1, intra_threads=2)
                modelo = (sp, tr)
            except Exception:
                modelo = None
        _MODELOS[chave] = modelo
        if modelo:
            _OFFLINE_OK = True
        elif _OFFLINE_OK is None:
            _OFFLINE_OK = False
        return modelo

def traduzir_offline(linhas, origem, destino):
    """Traduz uma lista de linhas offline. Devolve lista do
    mesmo tamanho, ou None se nao der (ai usa internet)."""
    if origem == destino:
        return list(linhas)
    if f"{origem}_{destino}" not in MODELOS_ARGOS:
        # pivo pelo ingles: es->en->pt, pt->en->de etc.
        meio = traduzir_offline(linhas, origem, "en") \
            if origem != "en" else list(linhas)
        if meio is None:
            return None
        return traduzir_offline(meio, "en", destino)
    modelo = _carregar_modelo(origem, destino)
    if not modelo:
        return None
    sp, tr = modelo
    try:
        # modelo treinado por frase: quebra frase longa em pedacos
        pedacos, mapa = [], []
        for i, linha in enumerate(linhas):
            partes = [p.strip() for p in
                      re.split(r"(?<=[.!?])\s+", linha) if p.strip()]
            if not partes:
                partes = [linha]
            for parte in partes:
                pedacos.append(parte)
                mapa.append(i)
        toks = [sp.encode(p, out_type=str) for p in pedacos]
        res = tr.translate_batch(toks, beam_size=1)
        saida = [""] * len(linhas)
        for i, r in zip(mapa, res):
            t = sp.decode(r.hypotheses[0]).replace("\u2581", " ").strip()
            saida[i] = (saida[i] + " " + t).strip()
        if any(saida):
            return saida
    except Exception:
        pass
    return None



# --- v1.1: mais linguas do chat (pedido do Douglas 19/12) ---
# Servidor europeu: alemao, espanhol, frances, italiano,
# russo e chines alem do ingles. A deteccao e local e leve
# (alfabeto + palavras comuns, sem baixar nada). A traducao
# offline usa os modelos Argos com pivo pelo ingles
# (ex.: es->en->pt), baixados SOB DEMANDA so da lingua e do
# sentido usados pela primeira vez: cada modelo pesa de
# ~65 a ~285 MB, baixar todos de uma vez passaria de 1 GB.
# Enquanto o modelo nao chega, a reserva online traduz.
IDIOMAS_CHAT = ("en", "es", "fr", "de", "it", "ru", "zh", "pt")
NOME_IDIOMA = {"en": "ingles", "es": "espanhol", "fr": "frances",
               "de": "alemao", "it": "italiano", "ru": "russo",
               "zh": "chines", "pt": "portugues"}
# par -> (versao do pacote Argos, tamanho aprox. MB)
MODELOS_ARGOS = {
    "en_pt": ("1_9", 81), "pt_en": ("1_9", 80),
    "es_en": ("1_9", 285), "en_es": ("1_0", 88),
    "fr_en": ("1_9", 67), "en_fr": ("1_9", 65),
    "de_en": ("1_3", 151), "en_de": ("1_3", 151),
    "it_en": ("1_0", 87), "en_it": ("1_0", 88),
    "ru_en": ("1_9", 156), "en_ru": ("1_9", 196),
    "zh_en": ("1_9", 74), "en_zh": ("1_9", 71),
}
_PALAVRAS_IDIOMA = {
    "en": "the and you are with this that have for not but can "
          "need help please thanks where when what selling "
          "anyone come here good night morning trade price",
    "es": "el la los las una uno con para por que gracias "
          "hola donde cuando necesito ayuda vendo compro "
          "buenas noches amigo tengo quiero",
    "fr": "le la les une des avec pour merci bonjour ou "
          "quand besoin aide vends achete bonne nuit ami "
          "je tu nous vous est dans",
    "de": "der die das und ich du wir mit fur danke hallo "
          "wo wann brauche hilfe verkaufe kaufe gute nacht "
          "freund habe will nicht ist ein eine",
    "it": "il lo la gli le una uno con per grazie ciao dove "
          "quando bisogno aiuto vendo compro buona notte "
          "amico ho voglio non che di",
    "pt": "o a os as um uma com para obrigado ola onde "
          "quando preciso ajuda vendo compro boa noite "
          "amigo tenho quero nao que de",
}
_SINAIS_IDIOMA = {  # letras que so aparecem numa lingua
    "es": "ñ¡¿", "de": "ß", "fr": "êëîïùûÿœ",
    "it": "ìò", "pt": "ãõç",
}

def detectar_idioma(texto):
    """Lingua provavel da linha: en/es/fr/de/it/ru/zh/pt.

    Russo e chines pelo alfabeto (certeiro). Latinas por
    palavras comuns + letras tipicas; linha curta/ambigua
    cai pra ingles, que e o padrao do servidor."""
    t = (texto or "").lower()
    letras = [c for c in t if c.isalpha()]
    if not letras:
        return "en"
    cirilico = sum("\u0400" <= c <= "\u04ff" for c in letras)
    if cirilico / len(letras) > 0.3:
        return "ru"
    cjk = sum("\u4e00" <= c <= "\u9fff" for c in letras)
    if cjk / len(letras) > 0.2:
        return "zh"
    palavras = re.findall(r"[a-zà-ÿ]+", t)
    pontos = {}
    for idioma, lista in _PALAVRAS_IDIOMA.items():
        conjunto = set(lista.split())
        pontos[idioma] = sum(2 for p in palavras if p in conjunto)
    for idioma, sinais in _SINAIS_IDIOMA.items():
        pontos[idioma] = pontos.get(idioma, 0) + 3 * sum(
            t.count(s) for s in sinais)
    # acento agudo/circunflexo generico: pt/es/fr/it, nao en/de
    if any(c in t for c in "áéíóúâêôàè"):
        for idioma in ("pt", "es", "fr", "it"):
            pontos[idioma] = pontos.get(idioma, 0) + 1
    melhor = max(pontos, key=lambda i: pontos[i])
    return melhor if pontos[melhor] >= 2 else "en"

def rota_modelos(origem, destino):
    """Pares offline pra traduzir, com pivo pelo ingles."""
    if origem == destino:
        return []
    if f"{origem}_{destino}" in MODELOS_ARGOS:
        return [(origem, destino)]
    return [(origem, "en"), ("en", destino)]

def modelos_faltando(origem, destino):
    return [(o, d) for o, d in rota_modelos(origem, destino)
            if not _achar_modelo(o, d)]

def tamanho_download_mb(origem, destino):
    return sum(MODELOS_ARGOS[f"{o}_{d}"][1]
               for o, d in modelos_faltando(origem, destino))

_BAIXANDO = set()
_BAIXANDO_LOCK = threading.Lock()
_AVISAR_DOWNLOAD = None  # a interface registra aqui

def _baixar_arquivo(url, destino):
    """Baixa com identificacao: sem User-Agent o servidor
    dos modelos responde 403 (testado em 19/12/2026)."""
    req = urllib.request.Request(
        url, headers={"User-Agent": "UniChat/1.1"})
    with urllib.request.urlopen(req, timeout=120) as resp, \
            open(destino, "wb") as f:
        shutil.copyfileobj(resp, f)

def baixar_modelos_pares(pares, avisar=None):
    """Baixa so os modelos pedidos que faltam. True se ok."""
    destino = os.path.join(pasta_dados(), "packages")
    os.makedirs(destino, exist_ok=True)
    for origem, alvo in pares:
        if _achar_modelo(origem, alvo):
            continue
        par = f"{origem}_{alvo}"
        versao, mb = MODELOS_ARGOS[par]
        if avisar:
            avisar(f"Baixando traducao offline {par} "
                   f"(~{mb} MB, uma vez so)...\n")
        tmp = None
        try:
            fd, tmp = tempfile.mkstemp(suffix=".argosmodel")
            os.close(fd)
            _baixar_arquivo(
                f"https://argos-net.com/v1/translate-{par}"
                f"-{versao}.argosmodel", tmp)
            with zipfile.ZipFile(tmp) as z:
                z.extractall(destino)
        except Exception:
            return False
        finally:
            if tmp and os.path.exists(tmp):
                os.remove(tmp)
    with _MODELOS_LOCK:
        _MODELOS.clear()
    return all(_achar_modelo(o, d) for o, d in pares)

def garantir_modelos(origem, destino):
    """Primeiro uso de uma lingua: baixa o modelo dela em
    segundo plano (avisando o tamanho). A traducao de agora
    nao espera: usa a reserva online ate o modelo chegar."""
    faltando = modelos_faltando(origem, destino)
    if not faltando:
        return
    chave = tuple(faltando)
    with _BAIXANDO_LOCK:
        if chave in _BAIXANDO:
            return
        _BAIXANDO.add(chave)
    def _baixar():
        try:
            ok = baixar_modelos_pares(faltando, _AVISAR_DOWNLOAD)
            if _AVISAR_DOWNLOAD:
                lingua = NOME_IDIOMA.get(
                    origem if destino != "en" else destino, "")
                _AVISAR_DOWNLOAD(
                    f"Traducao offline de {lingua} pronta.\n"
                    if ok else
                    f"Nao consegui baixar o modelo de {lingua}; "
                    "continuo pela internet.\n")
        finally:
            with _BAIXANDO_LOCK:
                _BAIXANDO.discard(chave)
    threading.Thread(target=_baixar, daemon=True).start()

# --- v1.2: tradutor universal (lingua natural) ---
# Quem usa escolhe a lingua dele uma vez: o chat e traduzido
# PARA ela e a resposta sai DELA para a lingua escolhida.
# Nao e so brasileiro falando com estrangeiro: um alemao le
# portugues em alemao e responde em alemao, por exemplo.
def traduzir_entrada(linhas, natural):
    """[(traducao, idioma)] do chat para a lingua natural."""
    return traduzir_lote_com_idioma(linhas, "auto", natural)


def traduzir_saida(texto, natural, destino):
    """Resposta escrita na lingua natural -> destino."""
    if natural == destino:
        return texto
    return traduzir(texto, natural, destino)


# --- v22: glossario Pobx -------------------------------------
# Nome de item/mod/moeda do servidor NAO se traduz: "High
# Voltage" virando "Alta Tensao" so confunde. Antes de
# traduzir, cada termo vira um marcador (XG0X, XG1X...) que
# o modelo offline mantem intacto (testado PT<->EN); depois
# da traducao o termo original volta no lugar.
# (termo no jogo, como o Douglas escreve em PT ou None)
GLOSSARIO = (
    ("Legendary Mod Token", None),
    ("Ancient Mod Token", None),
    ("God Mod Token", None),
    ("Legendary Suppressor", None),
    ("Surge Capacitor", "capacitor"),
    ("Static Discharge", None),
    ("Voltage Amplifier", None),
    ("High Voltage", None),
    ("Tactical AR", None),
    ("Drum Magazine", "tambor"),
    ("Muzzle Brake", "freio de boca"),
    ("Fore Grip", None),
    ("Full Auto", None),
    ("Defender-Z", None),
    ("LSS-1", None),
    ("Overclock", None),
    ("Hard Target", None),
    ("Heavy Armor", None),
    ("Perfection", None),
    ("Nightmare Cash", None),
    ("PoBx Cash", None),
    ("PoBx Token", None),
    ("PoBxPass", None),
    ("PoBx Pass", None),
    ("Mod Dust", None),
    ("Upgrade Token", None),
    ("Rift Stone", None),
    ("Boss Arena", None),
    ("Base Defense", None),
    ("blood moon", "lua de sangue"),
    ("God tier", None),
    ("Ancient tier", None),
    ("Legendary tier", None),
    ("WTB", None),
    ("WTS", None),
    ("WTT", None),
)

def proteger_glossario(texto, origem, destino):
    """Troca termo do glossario por marcador XG<n>X.

    EN->PT: protege o termo do jogo. PT->EN: protege o termo
    do jogo digitado em ingles e tambem a forma em PT
    (ex.: "lua de sangue" volta como "blood moon").
    Devolve (texto_protegido, [termo_pra_restaurar, ...]).
    """
    pares = []
    for termo_jogo, termo_pt in GLOSSARIO:
        if destino == "en" and termo_pt:
            pares.append((termo_pt, termo_jogo))
        pares.append((termo_jogo, termo_jogo))
    pares.sort(key=lambda p: -len(p[0]))
    restaurar = []
    for procurar, volta in pares:
        padrao = re.compile(r"(?<![A-Za-z0-9])" + re.escape(procurar)
                            + r"(?![A-Za-z0-9])", re.IGNORECASE)
        def troca(m, volta=volta):
            # mantem a grafia que apareceu, exceto quando a
            # forma em PT vira o termo do jogo
            restaurar.append(volta if volta.lower() != m.group(0).lower()
                             else m.group(0))
            return f"XG{len(restaurar) - 1}X"
        texto = padrao.sub(troca, texto)
    return texto, restaurar

def restaurar_glossario(texto, restaurar):
    for i, termo in enumerate(restaurar):
        texto = re.sub(rf"XG\s*{i}\s*X", termo, texto,
                       flags=re.IGNORECASE)
    return texto

# --- reserva online sem instalar nada ---
# No Linux a reserva e o `trans`; no Windows ele nao existe,
# entao a reserva e a API gratuita do MyMemory (sem chave).
# So entra quando o modelo offline ainda nao esta pronto.
_CODIGO_ONLINE = {"zh": "zh-CN", "pt": "pt-BR"}


def _url_online(texto, origem, destino):
    par = (f"{_CODIGO_ONLINE.get(origem, origem)}|"
           f"{_CODIGO_ONLINE.get(destino, destino)}")
    return ("https://api.mymemory.translated.net/get?"
            + urllib.parse.urlencode({"q": texto, "langpair": par}))


def traduzir_online(texto, origem, destino):
    if not texto.strip():
        return ""
    try:
        req = urllib.request.Request(
            _url_online(texto[:480], origem, destino),
            headers={"User-Agent": "UniChat/1.0"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            dados = json.loads(resp.read().decode("utf-8", "replace"))
        trad = (dados.get("responseData") or {}).get("translatedText", "")
        # cota gratuita estourada volta como "traducao": nao e
        if "MYMEMORY WARNING" in trad.upper():
            return ""
        return trad.strip()
    except Exception:
        return ""


URL_MODELO = "https://argos-net.com/v1/translate-{par}-1_9.argosmodel"


def baixar_modelos_offline(avisar=None):
    """Baixa os modelos PT<->EN que faltarem (~80 MB cada).

    No Windows roda sozinho na primeira abertura. Devolve
    True se os dois modelos ficaram prontos."""
    global _OFFLINE_OK
    destino = os.path.join(pasta_dados(), "packages")
    os.makedirs(destino, exist_ok=True)
    for origem, alvo in (("en", "pt"), ("pt", "en")):
        if _achar_modelo(origem, alvo):
            continue
        par = f"{origem}_{alvo}"
        if avisar:
            avisar(f"Baixando modelo offline {par} (~80 MB)...\n")
        tmp = None
        try:
            fd, tmp = tempfile.mkstemp(suffix=".argosmodel")
            os.close(fd)
            _baixar_arquivo(URL_MODELO.format(par=par), tmp)
            with zipfile.ZipFile(tmp) as z:
                z.extractall(destino)
        except Exception:
            return False
        finally:
            if tmp and os.path.exists(tmp):
                os.remove(tmp)
    with _MODELOS_LOCK:
        _MODELOS.clear()  # reler do disco na proxima traducao
    _OFFLINE_OK = None
    return bool(_achar_modelo("en", "pt") and _achar_modelo("pt", "en"))


def traduzir(texto, origem, destino):
    if not texto.strip():
        return ""
    if origem == "auto":
        origem = detectar_idioma(texto)
    if origem == destino:
        return texto
    garantir_modelos(origem, destino)
    protegido, restaurar = proteger_glossario(texto, origem, destino)
    off = traduzir_offline([protegido], origem, destino)
    if off and off[0]:
        return restaurar_glossario(off[0], restaurar)
    trad = ""
    if not E_WINDOWS:
        trad = rodar(["trans", "-b", "-no-ansi",
                      f"{origem}:{destino}", "--", protegido])
    if not trad:
        trad = traduzir_online(protegido, origem, destino)
    return restaurar_glossario(trad, restaurar) if trad else trad

def traduzir_lote_com_idioma(linhas, origem, destino):
    """[(traducao, idioma_detectado)] linha a linha."""
    if origem != "auto":
        garantir_modelos(origem, destino)
        return [(t, origem)
                for t in traduzir_lote(linhas, origem, destino)]
    idiomas = [detectar_idioma(l) for l in linhas]
    saida = [""] * len(linhas)
    for idioma in sorted(set(idiomas)):
        idx = [i for i, x in enumerate(idiomas) if x == idioma]
        if idioma == destino:
            for i in idx:
                saida[i] = linhas[i]
            continue
        garantir_modelos(idioma, destino)
        trads = traduzir_lote([linhas[i] for i in idx],
                              idioma, destino)
        for i, t in zip(idx, trads):
            saida[i] = t
    return list(zip(saida, idiomas))

def traduzir_lote(linhas, origem, destino):
    """Lote do chat: offline primeiro, internet de reserva.
    Glossario Pobx protegido linha a linha (v22)."""
    protegidas, restaurares = [], []
    for linha in linhas:
        p, r = proteger_glossario(linha, origem, destino)
        protegidas.append(p)
        restaurares.append(r)
    off = traduzir_offline(protegidas, origem, destino)
    if off:
        return [restaurar_glossario(t, r)
                for t, r in zip(off, restaurares)]
    if not E_WINDOWS:
        bloco = "\n".join(protegidas)
        trad = rodar(["trans", "-b", "-no-ansi",
                      f"{origem}:{destino}", "--", bloco])
        if trad:
            return [restaurar_glossario(t, restaurares[i])
                    if i < len(restaurares) else t
                    for i, t in enumerate(trad.splitlines())]
    # reserva online linha a linha (limite de tamanho da API)
    saida = [restaurar_glossario(
        traduzir_online(p, origem, destino), r)
        for p, r in zip(protegidas, restaurares)]
    return saida if any(saida) else []

def _parse_geometria(geometria):
    """'680x470+10+5' -> (x, y, largura, altura) ou None."""
    m = re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)$", (geometria or "").strip())
    if not m:
        return None
    w, h, x, y = map(int, m.groups())
    return x, y, w, h


def _comando_tesseract():
    """Tesseract embutido no .exe, instalado, ou do PATH.

    Devolve (executavel, pasta_tessdata_ou_None)."""
    candidatos = [
        os.path.join(pasta_recursos(), "tesseract", "tesseract.exe"),
        os.path.join(pasta_programa(), "tesseract", "tesseract.exe"),
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    ]
    for exe in candidatos:
        if os.path.exists(exe):
            tessdata = os.path.join(os.path.dirname(exe), "tessdata")
            return exe, tessdata if os.path.isdir(tessdata) else None
    return "tesseract", None


def capturar_area(geometria):
    """Foto da area do chat como imagem Pillow, ou None.

    Windows: ImageGrab (sem programa externo). Linux: maim
    pra um arquivo temporario unico (antes era fixo em /tmp
    e dois UniChats brigavam pelo mesmo arquivo)."""
    geo = _parse_geometria(geometria)
    if not geo:
        return None
    x, y, w, h = geo
    try:
        from PIL import Image, ImageGrab
    except Exception:
        return None
    if E_WINDOWS:
        try:
            return ImageGrab.grab(bbox=(x, y, x + w, y + h),
                                  all_screens=True)
        except Exception:
            return None
    fd, tmp = tempfile.mkstemp(suffix=".png", prefix="unichat_cap_")
    os.close(fd)
    try:
        rodar(["maim", "-g", geometria, tmp])
        if os.path.getsize(tmp) == 0:
            return None
        with Image.open(tmp) as img:
            return img.copy()
    except Exception:
        return None
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


def preparar_ocr(imagem, alt=False):
    """Amplia 2x em tons de cinza: a fonte do jogo e pequena
    e o Tesseract erra muito no tamanho original.

    alt=True: limiar pra texto colorido (ciano do [MOD],
    nome em degrade) que some no cinza normalizado — texto
    claro vira preto no branco. Era o `convert` do
    ImageMagick; agora e Pillow nos dois sistemas."""
    from PIL import Image, ImageOps
    img = imagem.convert("L")
    img = img.resize((img.width * 2, img.height * 2),
                     Image.LANCZOS)
    if alt:
        limiar = int(255 * 0.55)
        img = img.point(lambda px: 0 if px > limiar else 255)
    else:
        img = ImageOps.autocontrast(img)
    return img



# OCR nas linguas do chat: so usa as que tiverem o arquivo
# .traineddata instalado (se faltar, o tesseract inteiro
# falha; por isso confere antes). Windows: embutidas no
# .exe. Linux: instalar-offline.sh baixa pra pasta abaixo.
IDIOMAS_OCR = ("eng", "spa", "fra", "deu", "ita", "rus",
               "chi_sim")

def _linguas_ocr(tessdata=None):
    pastas = [tessdata,
              os.path.join(pasta_dados(), "tessdata"),
              os.path.expanduser("~/.local/share/tessdata"),
              os.environ.get("TESSDATA_PREFIX")]
    pastas += sorted(glob.glob(
        "/usr/share/tesseract-ocr/*/tessdata"))
    for pasta in pastas:
        if pasta and os.path.isdir(pasta):
            tem = [l for l in IDIOMAS_OCR if os.path.exists(
                os.path.join(pasta, l + ".traineddata"))]
            if "eng" in tem:
                return "+".join(tem), pasta
    return "eng", tessdata

def ocr_area(geometria, alt=False):
    imagem = capturar_area(geometria)
    if imagem is None:
        return ""
    fd, tmp = tempfile.mkstemp(suffix=".png", prefix="unichat_ocr_")
    os.close(fd)
    try:
        preparar_ocr(imagem, alt=alt).save(tmp)
        exe, tessdata = _comando_tesseract()
        linguas, pasta_td = _linguas_ocr(tessdata)
        cmd = [exe, tmp, "stdout", "-l", linguas, "--psm", "6"]
        if pasta_td:
            cmd += ["--tessdata-dir", pasta_td]
        return rodar(cmd)
    except Exception:
        return ""
    finally:
        try:
            os.remove(tmp)
        except Exception:
            pass


def limpar_linha_chat(linha):
    """Tira o prefixo '[canal] Nome:' e deixa so a mensagem.

    Formato do Pobx: '[na-pve-hard:2] missbaker<3: sounds good'
    O OCR garbla o nome/canal diferente a cada captura, entao
    traduzir e comparar com o prefixo junto so gera lixo e
    repeticao. Sem prefixo, devolve a linha como esta.
    """
    l = re.sub(r"^\*\w+\*\s*", "", linha.strip())
    l = re.sub(r"^[^A-Za-z0-9\[]+", "", l)
    # O regex principal ja cobre cargo: "[canal] [Scavenger]
    # Memnoch: mensagem" — o nome (com cargo) vai ate o ":".
    l = _arrumar_colchetes(l) if "_arrumar_colchetes" in globals() else l
    m = re.match(r"^\[[^\]]*\]\s*(?:\[[^\]]*\]\s*)?([^:]{1,30}):\s*(.*)$", l)
    if m:
        return m.group(2).strip()
    m = re.match(r"^\s*(?:\*\w+\*\s*)?[\w .\-]{2,30}\s+:\s*(.*)$", l)
    if m:
        return m.group(1).strip()
    return l

def extrair_nome(linha):
    """Nome do jogador antes dos dois pontos, sem [canal]/[cargo]."""
    m = re.match(r"^\[[^\]]*\]\s*(?:\[[^\]]*\]\s*)?([^:]{1,30}):", linha.strip())
    if m:
        return m.group(1).strip()
    m = re.match(r"^\s*(?:\*\w+\*\s*)?([\w .\-]{2,30})\s+:", linha)
    return m.group(1).strip() if m else ""

def normalizar(linha):
    # mantem letras de qualquer alfabeto (russo/chines nao
    # podem virar vazio, senao a linha some como "ja vista")
    return re.sub(r"[^\w ]", "", linha.lower(),
                  flags=re.UNICODE).replace("_", " ").strip()

# v23: NAO filtrar pelo assunto da conversa. "blood moon",
# "pobx cash" e "nightmare cash" sairam da lista: jogador
# falando disso e justamente quem precisa de traducao.
# Linha de servidor sai pelo formato (sem [canal] nome:)
# ou pelo nome do remetente (IGNORAR_REMETENTE), nao pela
# palavra que aparece na mensagem.
IGNORAR_TEXTO = (
    "arraste o mouse", "area definida", "chat detectado",
    "bloco de construcao", "segure", "clique esquerd",
    "para: <<", "<< global", "voce (en)", "voce (pt)",
    "playtime", "spat out",
    "entrou no jogo", "de servidor", "nlavtime", "tempo nlav",
    "server restart", "--enable", "zombie kills",
)
IGNORAR_NOME = ("doug:", "[survivor] doug", "doug :")
# Remetente que nao e jogador (anuncio do servidor formatado
# como chat). Cargo [ADMIN] com nome de verdade continua.
IGNORAR_REMETENTE = {"server", "system", "sistema", "pobx",
                     "console", "announcement"}

def eh_lixo(linha):
    baixo = linha.lower().strip()
    # v23: mensagem de uma palavra so ("help", "gg", "yes",
    # "ok") e chat de verdade e traduz. Quem garante que e
    # chat e o formato [canal] nome: (extrair_linhas_chat),
    # nao a quantidade de palavras. Fragmento de textura
    # continua fora pela proporcao de letras abaixo.
    if len(baixo) < 2:
        return True
    if baixo.startswith(("|", "_", "@", "#", ":", ">")):
        return True
    letras = sum(c.isalpha() for c in linha)
    if letras < 2:
        return True
    # v10: alucinacao de textura do fundo do jogo — linha com
    # pouca letra de verdade (muitos simbolos/numeros/fragmentos)
    # nao vai para a traducao.
    if letras / max(1, len(linha.strip())) < 0.5:
        return True
    if any(t in baixo for t in IGNORAR_TEXTO):
        return True
    if any(n in baixo for n in IGNORAR_NOME):
        return True
    return False

MAX_VISTAS = 60  # so as ultimas 60 linhas (chat mostra ~15)

class VistasRecentes:
    """Linhas ja traduzidas, com teto: guarda so as ultimas
    MAX_VISTAS. Antes era um set que crescia a sessao inteira
    e cada captura comparava com tudo (v20 corrige)."""
    def __init__(self, teto=MAX_VISTAS):
        self.teto = teto
        self.fila = deque()
        self.conjunto = set()
    def add(self, n):
        if not n or n in self.conjunto:
            return
        while len(self.fila) >= self.teto:
            self.conjunto.discard(self.fila.popleft())
        self.fila.append(n)
        self.conjunto.add(n)
    def __contains__(self, n):
        return n in self.conjunto
    def __iter__(self):
        return iter(self.fila)
    def __len__(self):
        return len(self.fila)

def ja_vista(linha, vistas):
    n = normalizar(linha)
    if not n:
        return True
    if n in vistas:  # acerto exato, instantaneo
        return True
    ln = len(n)
    for v in vistas:
        lv = len(v)
        # pre-filtro: se os tamanhos sao muito diferentes, a
        # semelhanca nunca passa de 0.72; nem compara
        if 2 * min(ln, lv) <= 0.72 * (ln + lv):
            continue
        sm = difflib.SequenceMatcher(None, n, v)
        if sm.quick_ratio() > 0.72 and sm.ratio() > 0.72:
            return True
    return False

# v21: cargos que aparecem entre [canal] e o nome. O OCR garbla
# colchete de texto colorido ([MOD] vermelho, nome em degrade,
# mensagem ciano): "[MOD]" vira "(MOD)", "|MOD|", "MOD" etc.
CARGOS = ("MOD", "ADMIN", "ANCIENT", "SURVIVOR", "VIP", "OWNER",
          "HELPER", "STAFF", "GOD", "LEGEND", "ELITE", "PRO")

def _arrumar_colchetes(linha):
    """Normaliza colchete garblado pelo OCR no comeco da linha.
    v22: so mexe no prefixo (antes dos dois pontos) — antes
    trocava o primeiro "mod" da MENSAGEM por "[MOD]"
    ("selling High Voltage mod?" virava "...Voltage[MOD]?")."""
    l = linha.strip()
    if ":" in l:
        cabeca, _, resto = l.partition(":")
        return _arrumar_prefixo(cabeca) + ":" + resto
    return _arrumar_prefixo(l)

def _arrumar_prefixo(l):
    l = re.sub(r"^[|({\[Il1]+\s*", "[", l)
    l = re.sub(r"\s*[|})\]]\s*(?=\[|\w)", "] ", l, count=2)
    for cargo in CARGOS:
        # v23: cargo so casa como palavra separada ou entre
        # colchetes (mesmo garblados). Antes casava dentro do
        # nome: "proplayer" virava "[PRO]player" e o nome
        # saia "player"; "godlike" virava "like".
        # Aceita: [MOD] / (MOD) / |MOD| / (MOD / MOD] / MOD
        # sozinho. Recusa: proplayer, godlike, moderator.
        padrao = (
            rf"(?i)(?:[\[|({{]\s*{cargo}\s*[\]|)}}]"
            rf"|[\[|({{]\s*{cargo}(?=\s|$)"
            rf"|(?<![A-Za-z0-9]){cargo}\s*[\]|)}}]"
            rf"|(?<![A-Za-z0-9]){cargo}(?![A-Za-z0-9]))"
        )
        l = re.sub(padrao, f"[{cargo}]", l, count=1)
    return re.sub(r"\s+", " ", l).strip()

def extrair_linhas_chat(texto):
    """Texto do OCR -> [(nome, mensagem)] so de linha de chat.

    Aceita: [canal] Nome: msg | [canal] [CARGO] Nome: msg |
    [CARGO] Nome: msg | colchete garblado pelo OCR. Linha de
    continuacao (frase quebrada em dois, comeca minuscula)
    junta na anterior. O resto (placa, textura, HUD, servidor)
    continua fora: sem [canal]/[cargo] + nome + ':' nao entra.
    """
    brutas = []
    for linha in texto.splitlines():
        if not linha.strip():
            continue
        l = _arrumar_colchetes(linha)
        m = re.match(
            r"^\[[^\]]{2,25}\]\s*(?:\[[A-Z]{2,12}\]\s*)?"
            r"([^:]{2,30}):\s*\S", l)
        if not m:
            # so cargo, sem canal: "[MOD] eeasygoing: never had it"
            m = re.match(
                r"^\[(?:" + "|".join(CARGOS) + r")\]\s*"
                r"([^:]{2,30}):\s*\S", l)
        if m:
            nome = extrair_nome(l) or m.group(1).strip()
            # v23: anuncio de servidor formatado como chat sai
            # pelo remetente, nao pelo assunto da mensagem.
            if nome.strip().lower() in IGNORAR_REMETENTE:
                continue
            msg = limpar_linha_chat(l)
            if msg:
                brutas.append((nome, msg))
            continue
        # continuacao da frase anterior (quebra de linha do chat)
        if brutas and linha.strip()[:1].islower():
            cont = linha.strip()
            letras = sum(c.isalpha() for c in cont)
            if (len(cont.split()) >= 3
                    and letras / max(1, len(cont)) > 0.65
                    and not any(t in cont.lower()
                                for t in IGNORAR_TEXTO)):
                nome, msg = brutas[-1]
                if cont.lower() not in msg.lower():
                    brutas[-1] = (nome, msg + " " + cont)
    return brutas


def _parece_chat(linha):
    """Linha crua do OCR com cara de chat: comeca com
    colchete/canal/cargo (mesmo garblado) e tem 'nome:'.
    Linha de HUD/textura/servidor sem esse formato nao
    conta, pra nao disparar a segunda leitura a toa."""
    l = linha.strip()
    if sum(c.isalpha() for c in l) < 4:
        return False
    if ":" not in l:
        # OCR comeu os dois pontos do nome, mas canal/cargo
        # ainda aparecem: cara de chat que ficou de fora.
        return bool(re.match(r"^[|({\[Il1]", l)) and bool(
            re.search(r"(?i)\bpve[- ]|bossarena|na-pve|eu-pve", l)
            or any(re.search(
                rf"(?i)(?<![A-Za-z0-9]){c}(?![A-Za-z0-9])", l)
                for c in CARGOS))
    cabeca = l.split(":", 1)[0]
    if re.match(r"^[|({\[Il1]", l):
        return True
    if re.search(r"(?i)\bpve[- ]|bossarena|na-pve|eu-pve", cabeca):
        return True
    return any(re.search(rf"(?i)(?<![A-Za-z0-9]){c}(?![A-Za-z0-9])",
                         cabeca) for c in CARGOS)


def precisa_segunda_leitura(texto, brutas):
    """v23: segunda leitura OCR (limiar) quando alguma linha
    de chat ficou de fora — nao so quando nenhuma entrou.
    Era o caso do video: 3 linhas entraram, a do [MOD]
    (texto colorido) nao, e a leitura extra nunca rodava."""
    suspeitas = sum(1 for l in texto.splitlines()
                    if l.strip() and _parece_chat(l))
    return suspeitas > len(brutas)


def mesclar_linhas(principais, extras):
    """Junta a segunda leitura na primeira sem duplicar:
    linha extra so entra se a mensagem nao ja esta la
    (comparacao normalizada/semelhante, igual ao dedup)."""
    resultado = list(principais)
    chaves = [normalizar(m) for _, m in resultado]
    for nome, msg in extras:
        if ja_vista(msg, chaves):
            continue
        resultado.append((nome, msg))
        chaves.append(normalizar(msg))
    return resultado


def filtrar_novas(brutas, vistas, em_voo):
    """Linhas que vao pra fila de traducao.

    v23: NAO marca como vista aqui. Marca em `em_voo` (so
    pra captura seguinte nao enfileirar a mesma linha de
    novo enquanto traduz). Vista de verdade so depois da
    traducao dar certo (confirmar_traduzidas); se falhar,
    a linha e liberada e tenta de novo na proxima captura
    em vez de sumir pra sempre na sessao."""
    novas = []
    for nome, linha in brutas:
        if len(linha) > 200:
            continue
        # a propria fala do Doug nao traduz
        if nome.strip().lower() in ("doug", "cavalhero6"):
            continue
        if eh_lixo(linha):
            continue
        if ja_vista(linha, vistas) or ja_vista(linha, em_voo):
            continue
        em_voo.add(normalizar(linha))
        novas.append((nome, linha))
    return novas


def confirmar_traduzidas(linhas, traducoes, vistas, em_voo):
    """Fecha o ciclo: tira de `em_voo` e so marca `vistas`
    quem traduziu com sucesso. Devolve [(nome, linha,
    traducao)] dos sucessos, na ordem. Falha (traducao
    vazia/ausente) fica liberada pra tentar de novo."""
    sucessos = []
    for i, (nome, linha) in enumerate(linhas):
        em_voo.discard(normalizar(linha))
        t = traducoes[i] if i < len(traducoes) else ""
        if t:
            vistas.add(normalizar(linha))
            sucessos.append((nome, linha, t))
    return sucessos


# v24: limpeza automatica quando o chat do jogo fecha.
# Chat aberto = pelo menos uma linha de jogador na captura
# (extrair_linhas_chat). So lixo de textura/HUD/servidor na
# area conta como chat fechado: e esse lixo que sujava a
# tela de traducoes. Depois de LIMITE_SEM_CHAT capturas
# seguidas assim (~2s no intervalo de 0,4s), limpa UMA vez.
LIMITE_SEM_CHAT = 5


class DetectorChatFechado:
    """Decide quando o chat fechou e a tela deve limpar.

    atualizar(tem_chat) devolve True so na captura em que
    o fechamento e detectado (transicao aberto -> fechado),
    pra limpar uma unica vez e nao apagar a mensagem de
    "aguardando" nas capturas seguintes. Antes do primeiro
    chat da sessao nunca limpa: nao apaga as instrucoes
    iniciais so porque o jogo abriu com o chat vazio.
    Quando o chat volta, arma de novo pro proximo fechamento.
    """

    def __init__(self, limite=LIMITE_SEM_CHAT):
        self.limite = limite
        self.sem_chat = 0
        self.ja_teve_chat = False
        self.fechado = False

    @property
    def pausado(self):
        """Auto-pausa: sem chat tempo suficiente pra parar
        de enfileirar traducao (mesmo limite da limpeza)."""
        return self.sem_chat >= self.limite

    def atualizar(self, tem_chat):
        if tem_chat:
            self.sem_chat = 0
            self.ja_teve_chat = True
            self.fechado = False
            return False
        self.sem_chat += 1
        if (self.ja_teve_chat and not self.fechado
                and self.sem_chat >= self.limite):
            self.fechado = True
            return True
        return False


def liberar_linhas(linhas, em_voo):
    """Tira linhas de `em_voo` sem marcar como vistas:
    descartadas na limpeza, elas podem traduzir de novo
    quando o chat reabrir, em vez de sumirem pra sempre."""
    for _, linha in linhas:
        em_voo.discard(normalizar(linha))


def excluir_notas(notas, indice=None):
    """Notas depois da exclusao, sem mexer na lista original.
    indice=None exclui todas; indice valido exclui so aquela;
    indice fora da lista devolve as notas como estavam."""
    if indice is None:
        return []
    if 0 <= indice < len(notas):
        return notas[:indice] + notas[indice + 1:]
    return list(notas)


# Jogos conhecidos e a tecla de chat de cada um (v14).
JOGOS = (
    ("7 Days To Die", "t"),
    ("7 Days to Die", "t"),
    ("7 Days", "t"),
    ("Counter-Strike", "y"),
    ("Counter Strike", "y"),
    ("CS2", "y"),
    ("Minecraft", "t"),
    ("Rust", "Return"),
    ("VALORANT", "Return"),
    ("Valorant", "Return"),
)


def _janelas_windows():
    """[(hwnd, titulo, x, y, largura, altura)] das janelas
    visiveis com titulo, pelas APIs do Windows."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32
    achadas = []

    class RECT(ctypes.Structure):
        _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                    ("right", wintypes.LONG), ("bottom", wintypes.LONG)]

    def callback(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        tamanho = user32.GetWindowTextLengthW(hwnd)
        if tamanho <= 0:
            return True
        buf = ctypes.create_unicode_buffer(tamanho + 1)
        user32.GetWindowTextW(hwnd, buf, tamanho + 1)
        rect = RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        achadas.append((hwnd, buf.value, rect.left, rect.top,
                        rect.right - rect.left,
                        rect.bottom - rect.top))
        return True

    tipo = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND,
                              wintypes.LPARAM)
    user32.EnumWindows(tipo(callback), 0)
    return achadas


def _achar_jogo_windows():
    """(hwnd, tecla_chat, geometria_chat) do jogo aberto."""
    janelas = _janelas_windows()
    for padrao, tecla in JOGOS:
        for hwnd, titulo, x, y, w, h in janelas:
            if padrao.lower() in titulo.lower() and w > 200 and h > 200:
                cw, ch = int(w * 0.38), int(h * 0.46)
                geo = f"{cw}x{ch}+{max(0, x + 10)}+{max(0, y + 5)}"
                return hwnd, tecla, geo
    return None, "t", ""


# Tecla de chat -> codigo virtual do Windows.
_VK = {"t": 0x54, "y": 0x59, "u": 0x55, "Return": 0x0D}


def _pressionar_windows(vk):
    import ctypes
    user32 = ctypes.windll.user32
    user32.keybd_event(vk, 0, 0, 0)
    time.sleep(0.05)
    user32.keybd_event(vk, 0, 0x0002, 0)  # KEYEVENTF_KEYUP


def _digitar_windows(texto):
    """Digita texto (com acento) via SendInput unicode."""
    import ctypes
    from ctypes import wintypes
    user32 = ctypes.windll.user32

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD),
                    ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD),
                    ("dwExtraInfo", ctypes.POINTER(wintypes.ULONG))]

    class INPUT(ctypes.Structure):
        class _U(ctypes.Union):
            _fields_ = [("ki", KEYBDINPUT)]
        _anonymous_ = ("u",)
        _fields_ = [("type", wintypes.DWORD), ("u", _U)]

    entradas = []
    for ch in texto:
        for flags in (0x0004, 0x0004 | 0x0002):  # UNICODE, +KEYUP
            inp = INPUT()
            inp.type = 1  # INPUT_KEYBOARD
            inp.ki.wVk = 0
            inp.ki.wScan = ord(ch)
            inp.ki.dwFlags = flags
            entradas.append(inp)
    if entradas:
        arr = (INPUT * len(entradas))(*entradas)
        user32.SendInput(len(entradas), arr, ctypes.sizeof(INPUT))


def jogo_ativo():
    nome = rodar(["xdotool", "getactivewindow", "getwindowname"])
    return "7 Days" in nome

def detectar_chat_jogo():
    """Acha a janela do 7 Days e devolve a area do chat.

    Tenta varios nomes (o titulo muda conforme Proton/versao:
    "7 Days To Die", "7 Days to Die", so "7 Days"), depois a
    janela ativa se for o jogo, e por ultimo a tela inteira.
    O chat fica no canto superior esquerdo: 40% da largura
    e 22% da altura.
    """
    if E_WINDOWS:
        _, _, geo = _achar_jogo_windows()
        return geo
    wid = ""
    for padrao in ("7 Days To Die", "7 Days to Die", "7 Days"):
        achados = rodar(["xdotool", "search", "--name", padrao])
        if achados:
            wid = achados.splitlines()[0].strip()
            break
    if not wid:
        # Janela ativa, se for o jogo
        nome = rodar(["xdotool", "getactivewindow", "getwindowname"])
        if "7 Days" in nome:
            wid = rodar(["xdotool", "getactivewindow"])
    if wid:
        geo = rodar(["xdotool", "getwindowgeometry", "--shell", wid])
        vals = {}
        for linha in geo.splitlines():
            if "=" in linha:
                k, v = linha.split("=", 1)
                vals[k.strip()] = v.strip()
        try:
            x, y = int(vals["X"]), int(vals["Y"])
            w, h = int(vals["WIDTH"]), int(vals["HEIGHT"])
            cw, ch = int(w * 0.38), int(h * 0.46)  # v21: era 0.34, cortava as linhas de baixo
            return f"{cw}x{ch}+{x + 10}+{y + 5}"
        except (KeyError, ValueError):
            pass
    # v7: sem janela do jogo, nao inventa area. Antes caia aqui
    # para a tela inteira em silencio e o OCR lia o lugar errado.
    return ""

class TradutorApp:
    def __init__(self, root):
        self.root = root
        _cfg = uni.carregar_config()
        self.natural = _cfg.get("natural")
        self.destino = _cfg.get("destino")
        if not self.natural:
            # primeira abertura sem launcher: escolher a lingua
            self.natural = self._escolher_lingua_inicial(root)
            self.destino = uni.destino_padrao(self.natural)
            uni.salvar_config(self.natural, self.destino)
        root.title(f"UniChat {VERSAO} - "
                   f"{uni.texto(self.natural, 'subtitulo')}")
        # v25 visual forja noturna (ver COR no topo)
        root.configure(bg=COR["fundo"])
        root.resizable(True, True)
        root.minsize(380, 320)
        estilo = ttk.Style(root)
        try:
            estilo.theme_use("clam")
        except Exception:
            pass
        estilo.configure("TFrame", background=COR["fundo"])
        estilo.configure("Card.TFrame", background=COR["cartao"],
                         bordercolor=COR["borda"], relief="solid", borderwidth=1)
        estilo.configure("TLabel", background=COR["fundo"], foreground=COR["texto"],
                         font=(FONTE, 9))
        estilo.configure("Suave.TLabel", background=COR["fundo"], foreground=COR["suave"],
                         font=(FONTE, 8, "italic"))
        estilo.configure("TButton", background=COR["cartao2"], foreground=COR["texto"],
                         bordercolor=COR["borda"], lightcolor=COR["cartao2"],
                         darkcolor=COR["cartao2"], padding=(7, 4),
                         font=(FONTE, 9))
        estilo.map("TButton", background=[("active", "#322a5e"), ("pressed", COR["ouro"])],
                   foreground=[("pressed", "#1a1405")],
                   bordercolor=[("active", COR["ouro"])])
        estilo.configure("Accent.TButton", background=COR["ouro"], foreground="#1a1405",
                         bordercolor=COR["ouro_claro"], lightcolor=COR["ouro"],
                         darkcolor=COR["ouro"], padding=(10, 5),
                         font=(FONTE, 9, "bold"))
        estilo.map("Accent.TButton", background=[("active", COR["ouro_claro"])],
                   foreground=[("active", "#1a1405")])
        estilo.configure("TEntry", fieldbackground=COR["cartao"], foreground=COR["texto"],
                         insertcolor=COR["traducao"], bordercolor=COR["borda"], padding=4)
        estilo.configure("TMenubutton", background=COR["cartao2"], foreground=COR["texto"],
                         arrowcolor=COR["ouro"], bordercolor=COR["borda"], padding=(6, 4))
        self._estilo = estilo
        root.attributes("-topmost", True)
        # modo de janela salvo (Compacta/Normal/Tela cheia);
        # aplicado de verdade no fim do __init__, quando os
        # paineis que a Compacta esconde ja existem.
        self.modo_janela = carregar_modo_janela()
        try:
            geo = geometria_modo(self.modo_janela,
                                 root.winfo_screenwidth(),
                                 root.winfo_screenheight())
            root.geometry(geo or "560x540")
        except Exception:
            root.geometry("560x540")
        root.bind("<Escape>", lambda e: self._sair_tela_cheia())

        # PID file: o atalho Alt+Z usa esse arquivo para fechar
        # exatamente este processo, sem depender de pgrep -f.
        os.makedirs(os.path.dirname(PID_FILE), exist_ok=True)
        with open(PID_FILE, "w") as f:
            f.write(str(os.getpid()))
        root.protocol("WM_DELETE_WINDOW", self.fechar)
        signal.signal(signal.SIGTERM, lambda *a: self.fechar())
        signal.signal(signal.SIGINT, lambda *a: self.fechar())

        self.geometria = ""
        self.rodando = False
        self._status_chave = "parado"
        self._status_cor = None
        self.vistas = VistasRecentes()
        # v23: linhas enfileiradas/traduzindo (ainda nao vistas).
        # So viram vistas depois da traducao dar certo.
        self.em_voo = set()
        # v24: detector de chat fechado (limpeza automatica)
        # + geracao da tela: traducao enfileirada antes da
        # limpeza nao pode sujar a tela depois dela.
        self._detector_chat = DetectorChatFechado()
        self._pausado_auto = False
        self._geracao_limpeza = 0
        self._ultima_leitura_extra = 0.0
        # pendentes: normalizado -> faltas seguidas (descarta com 2)
        self.pendentes = {}
        self.fila_traducao = queue.Queue()
        self.ultimas = []  # (original, traducao) recentes
        # v22: historico (hora, nome, original, traducao),
        # ultimas 50, salvo em disco pra nao perder ao fechar
        self.historico = self._carregar_historico()
        self.ultimas = [(o, t) for _, _, o, t in self.historico][-30:]
        self.notas = self._carregar_notas()
        if os.path.exists(GEOMETRIA_FILE):
            self.geometria = open(GEOMETRIA_FILE).read().strip()
            # v21: area salva antiga (352px) cortava as ultimas
            # linhas do chat ([MOD] nao traduzia). Estica pra
            # baixo ate 470px; o filtro estrito segura o resto.
            m = re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)", self.geometria)
            if m:
                w, h, x, y = map(int, m.groups())
                if h < 470:
                    self.geometria = f"{w}x470+{x}+{y}"

        # --- cabecalho: escudo desenhado + nome + versao ---
        cab = tk.Frame(root, bg=COR["cartao"],
                       highlightbackground=COR["ouro"], highlightthickness=1)
        cab.pack(fill="x", padx=8, pady=(8, 4))
        escudo = tk.Canvas(cab, width=44, height=48, bg=COR["cartao"],
                           highlightthickness=0)
        escudo.pack(side="left", padx=(8, 2), pady=4)
        # escudo do Cavaleiro: contorno ouro, campo indigo,
        # faixa verde-agua e o U do UniChat no centro
        escudo.create_polygon(22, 3, 40, 9, 40, 24, 22, 45, 4, 24, 4, 9,
                              fill=COR["cartao2"], outline=COR["ouro"], width=2)
        escudo.create_polygon(22, 8, 35, 12, 35, 23, 22, 39, 9, 23, 9, 12,
                              fill="", outline=COR["borda"], width=1)
        escudo.create_line(9, 18, 35, 18, fill=COR["traducao"], width=2)
        escudo.create_text(22, 29, text="U", fill=COR["ouro_claro"],
                           font=(FONTE, 15, "bold"))
        for rx, ry in ((7, 7), (37, 7), (22, 43)):  # rebites
            escudo.create_oval(rx-2, ry-2, rx+2, ry+2,
                               fill=COR["ouro"], outline="")
        titulos = tk.Frame(cab, bg=COR["cartao"])
        titulos.pack(side="left", fill="x", expand=True, pady=4)
        tk.Label(titulos, text="UniChat", bg=COR["cartao"], fg=COR["texto"],
                 font=(FONTE, 17, "bold"), anchor="w").pack(fill="x")
        self._subtitulo = tk.Label(titulos,
                 text=f"{VERSAO} \u00b7 {uni.texto(self.natural, 'subtitulo')} \u00b7 \u00a9 cavalhero6(Doug)",
                 bg=COR["cartao"], fg=COR["suave"],
                 font=(FONTE, 8, "italic"), anchor="w")
        self._subtitulo.pack(fill="x")
        # pilula de status (Parado/Traduzindo/Aguardando)
        self.status = tk.Label(cab, text="\u25cf " + uni.texto(self.natural, "parado"), bg=COR["cartao2"],
                               fg=COR["suave"], font=(FONTE, 9, "bold"),
                               padx=10, pady=4,
                               highlightbackground=COR["borda"],
                               highlightthickness=1)
        self.status.pack(side="right", padx=10)
        # filete ouro sob o cabecalho
        tk.Frame(root, bg=COR["ouro"], height=2).pack(fill="x", padx=8)

        topo = ttk.Frame(root)
        topo.pack(fill="x", padx=8, pady=6)
        self._btn_detectar = ttk.Button(topo, text=uni.texto(self.natural, "detectar"), width=12,
                   command=self.detectar_area)
        self._btn_detectar.pack(side="left")
        self._topo_opcionais = []
        self._btn_area = ttk.Button(
            topo, text=uni.texto(self.natural, "area"), width=12,
            command=self.selecionar_area)
        self._btn_selecao = ttk.Button(
            topo, text=uni.texto(self.natural, "selecao"), width=12,
            command=self.traduzir_selecao)
        for botao in (self._btn_area, self._btn_selecao):
            botao.pack(side="left", padx=4)
            self._topo_opcionais.append(botao)
        self._btn_limpar = ttk.Button(topo, text=uni.texto(self.natural, "limpar"), width=10,
                   command=self.limpar)
        self._btn_limpar.pack(side="left", padx=4)
        self.btn_iniciar = ttk.Button(topo, text=uni.texto(self.natural, "iniciar"), width=12, style="Accent.TButton",
                                      command=self.alternar)
        self.btn_iniciar.pack(side="left", padx=6)
        self._btn_fechar = ttk.Button(topo, text=uni.texto(self.natural, "fechar"), width=10,
                   command=self.fechar)
        self._btn_fechar.pack(side="right")
        # escolha do conforto: tamanho da janela
        janela = ttk.Frame(root)
        janela.pack(fill="x", padx=8, pady=(0, 2))
        self._rotulo_janela = ttk.Label(janela, text=uni.texto(self.natural, "janela"))
        self._rotulo_janela.pack(side="left")
        self.modo_var = tk.StringVar(
            value=self._rotulo_modo(self.modo_janela))
        self._menu_modo = ttk.OptionMenu(
            janela, self.modo_var,
            self._rotulo_modo(self.modo_janela))
        self._menu_modo.pack(side="left", padx=4)
        self._montar_menu_modo()
        self._dica_janela = ttk.Label(
            janela,
            text=uni.texto(self.natural, "dica_tela_cheia"),
            style="Suave.TLabel")
        self._dica_janela.pack(side="left")
        self._linha_janela = janela

        cartao_log = tk.Frame(root, bg=COR["cartao"],
                              highlightbackground=COR["borda"],
                              highlightthickness=1)
        cartao_log.pack(fill="both", expand=True, padx=8, pady=4)
        self._rotulo_traducoes = tk.Label(cartao_log, text=uni.texto(self.natural, "traducoes"), bg=COR["cartao"],
                 fg=COR["ouro"], font=(FONTE, 8, "bold"),
                 anchor="w")
        self._rotulo_traducoes.pack(fill="x", padx=8, pady=(5, 0))
        self.log = scrolledtext.ScrolledText(cartao_log, wrap="word",
                                             state="disabled", height=10,
                                             bg=COR["cartao"], fg=COR["texto"],
                                             font=(FONTE, 10),
                                             insertbackground=COR["traducao"],
                                             selectbackground=COR["ouro"],
                                             selectforeground="#1a1405",
                                             borderwidth=0, highlightthickness=0,
                                             padx=8, pady=6)
        self.log.pack(fill="both", expand=True)
        # linha traduzida em verde-agua, resto em pergaminho
        self.log.tag_configure("traducao", foreground=COR["traducao"],
                               font=(FONTE, 10, "bold"))
        self.log.tag_configure("aviso", foreground=COR["suave"],
                               font=(FONTE, 9, "italic"))

        self._rotulo_responder = ttk.Label(
            root, text=uni.texto(self.natural, "responder"))
        self._rotulo_responder.pack(anchor="w", padx=8)
        linha = ttk.Frame(root)
        linha.pack(fill="x", padx=8, pady=4)
        self._rotulo_minha = ttk.Label(
            linha, text=uni.texto(self.natural, "minha_lingua"))
        self._rotulo_minha.pack(side="left", padx=(0, 2))
        self.natural_var = tk.StringVar(
            value=uni.nome_menu(self.natural))
        ttk.OptionMenu(
            linha, self.natural_var, uni.nome_menu(self.natural),
            *[uni.nome_menu(c) for c in uni.CODIGOS],
            command=self._trocar_natural).pack(side="left")
        self._rotulo_destino = ttk.Label(
            linha, text=uni.texto(self.natural, "enviar_para"))
        self._rotulo_destino.pack(side="left", padx=(6, 2))
        self.idioma_var = tk.StringVar(
            value=uni.nome_menu(self.destino))
        ttk.OptionMenu(
            linha, self.idioma_var, uni.nome_menu(self.destino),
            *[uni.nome_menu(c) for c in uni.CODIGOS],
            command=self._trocar_destino).pack(side="left")
        # v14: tecla do chat. Automatico = pela lista de jogos
        # conhecidos; ou o usuario escolhe a tecla na mao.
        self._rotulo_chat = ttk.Label(linha, text=uni.texto(self.natural, "chat"))
        self._rotulo_chat.pack(side="left", padx=(6, 2))
        self._tecla_escolha = "Automatico"
        self.tecla_var = tk.StringVar(
            value=uni.texto(self.natural, "automatico"))
        self._menu_tecla = ttk.OptionMenu(
            linha, self.tecla_var,
            uni.texto(self.natural, "automatico"))
        self._menu_tecla.pack(side="left")
        self._montar_menu_tecla()
        self.entrada = ttk.Entry(linha)
        self.entrada.pack(side="left", fill="x", expand=True, padx=6)
        self.entrada.bind("<Return>", lambda e: self.enviar())
        self._btn_enviar = ttk.Button(linha, text=uni.texto(self.natural, "enviar"), width=10, style="Accent.TButton", command=self.enviar)
        self._btn_enviar.pack(side="left")
        frases = ttk.Frame(root); frases.pack(fill="x", padx=8, pady=2)
        self._frases = frases
        _lista = uni.FRASES_RAPIDAS[self.natural]
        self._botoes_frases = []
        for _i in range(0, len(_lista), 4):  # 2 fileiras, nao corta
            _fileira = ttk.Frame(frases); _fileira.pack(fill="x", pady=1)
            for frase in _lista[_i:_i+4]:
                _b = ttk.Button(_fileira, text=frase, width=len(frase)+1,
                           command=lambda f=frase: self.enviar_frase(f))
                _b.pack(side="left", padx=1)
                self._botoes_frases.append(_b)
        extra = ttk.Frame(root); extra.pack(fill="x", padx=8, pady=(2, 8))
        self._extra = extra
        self.btn_voz = ttk.Button(extra, text=uni.texto(self.natural, "voz"), width=18, command=self.alternar_voz); self.btn_voz.pack(side="left")
        self._btn_overlay = ttk.Button(extra, text=uni.texto(self.natural, "overlay"), width=10, command=self.modo_overlay)
        self._btn_overlay.pack(side="left", padx=4)
        self._btn_salvar = ttk.Button(extra, text=uni.texto(self.natural, "salvar_frase"), width=16, command=self.salvar_frase)
        self._btn_salvar.pack(side="left", padx=4)
        self._btn_notas = ttk.Button(extra, text=uni.texto(self.natural, "notas"), width=10, command=self.alternar_notas)
        self._btn_notas.pack(side="left")
        self._btn_historico = ttk.Button(extra, text=uni.texto(self.natural, "historico"), width=12, command=self.modo_overlay)
        self._btn_historico.pack(side="left", padx=4)
        # v19: painel de notas (escondido ate clicar em Notas)
        self.painel_notas = ttk.Frame(root)
        self._rotulo_notas = ttk.Label(
            self.painel_notas,
            text=uni.texto(self.natural, "notas_titulo"))
        self._rotulo_notas.pack(anchor="w", padx=6)
        self.lista_notas = tk.Listbox(self.painel_notas, height=6,
                                      bg=COR["cartao"], fg=COR["texto"],
                                      selectbackground=COR["ouro"],
                                      selectforeground="#1a1405",
                                      borderwidth=0, highlightthickness=1,
                                      highlightbackground=COR["borda"])
        self.lista_notas.pack(fill="x", padx=6, pady=2)
        botoes_notas = ttk.Frame(self.painel_notas)
        botoes_notas.pack(fill="x", padx=6, pady=2)
        self._btn_copiar_nota = ttk.Button(
            botoes_notas,
            text=uni.texto(self.natural, "copiar_traducao"),
            width=20, command=self.copiar_nota)
        self._btn_copiar_nota.pack(side="left")
        self._btn_enviar_nota = ttk.Button(
            botoes_notas,
            text=uni.texto(self.natural, "enviar_jogo"),
            width=18, command=self.enviar_nota)
        self._btn_enviar_nota.pack(side="left", padx=4)
        self._btn_excluir_nota = ttk.Button(
            botoes_notas,
            text=uni.texto(self.natural, "excluir_nota"),
            width=18, command=self.apagar_nota)
        self._btn_excluir_nota.pack(side="left")
        self._btn_excluir_todas = ttk.Button(
            botoes_notas,
            text=uni.texto(self.natural, "excluir_todas"),
            width=16, command=self.excluir_todas_notas)
        self._btn_excluir_todas.pack(side="left", padx=4)
        self._notas_visivel = False
        self._atualizar_lista_notas()
        self._gravando_voz = None; self._overlay = None; self._overlay_txt = None

        # Thread da fila: traduz em lote, sem travar o OCR.
        threading.Thread(target=self.trabalhador_traducao,
                         daemon=True).start()

        if self.geometria:
            self.escrever(
                uni.texto(self.natural, "area_salva",
                          geometria=self.geometria) + "\n"
                + uni.texto(self.natural, "clique_iniciar")
                + "\n")
        self.aplicar_modo_janela(self.modo_janela, salvar=False)
        global _AVISAR_DOWNLOAD
        _AVISAR_DOWNLOAD = lambda m: self.root.after(
            0, self.escrever, m)
        threading.Thread(target=self._avisar_offline, daemon=True).start()
        threading.Thread(target=self._vigiar_tecla, daemon=True).start()


    # ---------- v1.2: lingua natural ----------
    def _escolher_lingua_inicial(self, root):
        """Primeira abertura: bandeira + nome na propria lingua.
        Quem abre pelo launcher ja escolheu la e nao ve isto."""
        escolha = {"codigo": "pt"}
        janela = tk.Toplevel(root)
        janela.title("UniChat")
        janela.configure(bg=COR["fundo"])
        janela.resizable(False, False)
        tk.Label(janela, text="UniChat", bg=COR["fundo"],
                 fg=COR["texto"],
                 font=("DejaVu Sans", 20, "bold")).pack(pady=(16, 2))
        tk.Label(janela, text="🌍 " + " / ".join(
            uni.texto(c, "escolha_lingua").split("?")[0]
            for c in ("pt", "en", "de")),
            bg=COR["fundo"], fg=COR["suave"],
            font=("DejaVu Sans", 10)).pack(padx=20)
        grade = tk.Frame(janela, bg=COR["fundo"])
        grade.pack(padx=20, pady=14)
        def escolher(codigo):
            escolha["codigo"] = codigo
            janela.destroy()
        for i, codigo in enumerate(uni.CODIGOS):
            bandeira, nome, pais = uni.IDIOMAS[codigo]
            ttk.Button(grade, text=f"{bandeira}  {nome}\n{pais}",
                       width=24,
                       command=lambda c=codigo: escolher(c)
                       ).grid(row=i // 2, column=i % 2, padx=5, pady=5)
        janela.protocol("WM_DELETE_WINDOW", janela.destroy)
        janela.grab_set()
        root.wait_window(janela)
        return escolha["codigo"]

    def _trocar_natural(self, nome_menu):
        self.natural = uni.codigo_do_menu(nome_menu)
        uni.salvar_config(self.natural, self.destino)
        self._aplicar_idioma_interface()

    def _trocar_destino(self, nome_menu):
        self.destino = uni.codigo_do_menu(nome_menu)
        uni.salvar_config(self.natural, self.destino)

    def _aplicar_idioma_interface(self):
        """Textos principais na lingua natural escolhida."""
        n = self.natural
        self.root.title(f"UniChat {VERSAO} - "
                        f"{uni.texto(n, 'subtitulo')}")
        pares = [
            (getattr(self, "_subtitulo", None),
             f"{VERSAO} \u00b7 {uni.texto(n, 'subtitulo')} "
             "\u00b7 \u00a9 cavalhero6(Doug)"),
            (getattr(self, "_btn_detectar", None),
             uni.texto(n, "detectar")),
            (getattr(self, "_btn_area", None),
             uni.texto(n, "area")),
            (getattr(self, "_btn_selecao", None),
             uni.texto(n, "selecao")),
            (getattr(self, "_dica_janela", None),
             uni.texto(n, "dica_tela_cheia")),
            (getattr(self, "_rotulo_notas", None),
             uni.texto(n, "notas_titulo")),
            (getattr(self, "_btn_copiar_nota", None),
             uni.texto(n, "copiar_traducao")),
            (getattr(self, "_btn_enviar_nota", None),
             uni.texto(n, "enviar_jogo")),
            (getattr(self, "_btn_excluir_nota", None),
             uni.texto(n, "excluir_nota")),
            (getattr(self, "_btn_excluir_todas", None),
             uni.texto(n, "excluir_todas")),
            (getattr(self, "_btn_limpar", None),
             uni.texto(n, "limpar")),
            (getattr(self, "_btn_fechar", None),
             uni.texto(n, "fechar")),
            (getattr(self, "_rotulo_janela", None),
             uni.texto(n, "janela")),
            (getattr(self, "_rotulo_traducoes", None),
             uni.texto(n, "traducoes")),
            (getattr(self, "_rotulo_responder", None),
             uni.texto(n, "responder")),
            (getattr(self, "_rotulo_minha", None),
             uni.texto(n, "minha_lingua")),
            (getattr(self, "_rotulo_destino", None),
             uni.texto(n, "enviar_para")),
            (getattr(self, "_rotulo_chat", None),
             uni.texto(n, "chat")),
            (getattr(self, "_btn_enviar", None),
             uni.texto(n, "enviar")),
            (getattr(self, "btn_voz", None),
             uni.texto(n, "parar_enviar"
                       if getattr(self, "_gravando_voz", None)
                       else "voz")),
            (getattr(self, "_btn_overlay", None),
             uni.texto(n, "overlay")),
            (getattr(self, "_btn_salvar", None),
             uni.texto(n, "salvar_frase")),
            (getattr(self, "_btn_notas", None),
             uni.texto(n, "notas")),
            (getattr(self, "_btn_historico", None),
             uni.texto(n, "historico")),
        ]
        for widget, texto in pares:
            if widget is not None:
                try:
                    widget.config(text=texto)
                except Exception:
                    pass
        if getattr(self, "btn_iniciar", None) is not None:
            self.btn_iniciar.config(text=uni.texto(
                n, "parar" if self.rodando else "iniciar"))
        # selo de estado: mesma chave, lingua nova (era o
        # "Gestoppt" que ficava depois de trocar p/ portugues)
        if getattr(self, "status", None) is not None:
            chave = getattr(self, "_status_chave", None) or (
                "traduzindo" if self.rodando else "parado")
            self._status(uni.texto(n, chave),
                         getattr(self, "_status_cor", None),
                         chave=chave)
        # caixinhas de lingua acompanham a escolha
        if getattr(self, "natural_var", None) is not None:
            self.natural_var.set(uni.nome_menu(n))
        # menus de modo/tecla e botoes do overlay aberto
        self._montar_menu_modo()
        self._montar_menu_tecla()
        for chave, botao in getattr(
                self, "_botoes_overlay", {}).items():
            try:
                botao.config(text=uni.texto(n, chave))
            except Exception:
                pass
        for botao, frase in zip(
                getattr(self, "_botoes_frases", []),
                uni.FRASES_RAPIDAS[n]):
            botao.config(text=frase, width=len(frase) + 2,
                         command=lambda f=frase: self.enviar_frase(f))

    # ---------- v25: visual / modos de janela ----------
    _CHAVES_MODO = {"Compacta": "modo_compacta",
                    "Normal": "modo_normal",
                    "Tela cheia": "modo_tela_cheia"}

    def _rotulo_modo(self, modo):
        return uni.texto(self.natural,
                         self._CHAVES_MODO[normalizar_modo(modo)])

    def _montar_menu_modo(self):
        """Menu do modo de janela na lingua atual; o valor
        guardado continua sendo o modo interno."""
        menu = getattr(self, "_menu_modo", None)
        if menu is None:
            return
        try:
            itens = menu["menu"]
            itens.delete(0, "end")
            for modo in MODOS_JANELA:
                itens.add_command(
                    label=self._rotulo_modo(modo),
                    command=lambda m=modo:
                        self.aplicar_modo_janela(m))
            self.modo_var.set(self._rotulo_modo(self.modo_janela))
        except Exception:
            pass

    def _montar_menu_tecla(self):
        """Menu da tecla do chat; so o Automatico traduz,
        T/Y/U/Enter sao teclas. Valor interno nao muda."""
        menu = getattr(self, "_menu_tecla", None)
        if menu is None:
            return
        def escolher(valor):
            self._tecla_escolha = valor
            self.tecla_var.set(
                uni.texto(self.natural, "automatico")
                if valor == "Automatico" else valor)
        try:
            itens = menu["menu"]
            itens.delete(0, "end")
            for valor in ("Automatico", "T", "Y", "U", "Enter"):
                itens.add_command(
                    label=(uni.texto(self.natural, "automatico")
                           if valor == "Automatico" else valor),
                    command=lambda v=valor: escolher(v))
            escolher(getattr(self, "_tecla_escolha",
                             "Automatico"))
        except Exception:
            pass

    def _status(self, texto, cor=None, chave=None):
        if chave:
            self._status_chave = chave
            self._status_cor = cor
        try:
            self.status.config(text=f"\u25cf {texto}",
                               fg=cor or COR["suave"])
        except Exception:
            pass

    def aplicar_modo_janela(self, modo, salvar=True):
        """Compacta / Normal / Tela cheia, do jeito do usuario.

        Compacta esconde frases rapidas e a fileira extra
        (voz/overlay/notas) pra caber menor; Normal mostra
        tudo e e arrastavel/redimensionavel; Tela cheia usa
        -fullscreen e Esc volta pra Normal. A escolha fica
        salva e vale na proxima abertura.
        """
        modo = normalizar_modo(modo)
        self.modo_janela = modo
        if getattr(self, "modo_var", None) is not None:
            self.modo_var.set(self._rotulo_modo(modo))
        if salvar:
            salvar_modo_janela(modo)
        compacta = modo == "Compacta"
        for botao in getattr(self, "_topo_opcionais", []):
            if compacta:
                botao.pack_forget()
            elif not botao.winfo_ismapped():
                botao.pack(side="left", padx=4)
        dica = getattr(self, "_dica_janela", None)
        if dica is not None:
            if compacta:
                dica.pack_forget()
            elif not dica.winfo_ismapped():
                dica.pack(side="left")
        for painel in (getattr(self, "_frases", None),
                       getattr(self, "_extra", None)):
            if painel is None:
                continue
            if compacta:
                painel.pack_forget()
            elif not painel.winfo_ismapped():
                antes = getattr(self, "painel_notas", None)
                if antes is not None and antes.winfo_ismapped():
                    painel.pack(fill="x", padx=8, pady=2, before=antes)
                else:
                    painel.pack(fill="x", padx=8, pady=2)
        try:
            self.root.attributes("-fullscreen", modo == "Tela cheia")
        except Exception:
            pass
        if modo == "Tela cheia":
            try:
                self.root.geometry(
                    f"{self.root.winfo_screenwidth()}x"
                    f"{self.root.winfo_screenheight()}+0+0")
            except Exception:
                pass
        else:
            try:
                geo = geometria_modo(
                    modo, self.root.winfo_screenwidth(),
                    self.root.winfo_screenheight())
                if geo:
                    self.root.geometry(geo)
            except Exception:
                pass
        self.root.resizable(True, True)
        self.root.lift()

    def _sair_tela_cheia(self):
        if getattr(self, "modo_janela", "") == "Tela cheia":
            self.aplicar_modo_janela("Normal")

    # ---------- v22: historico ----------
    HISTORICO_FILE = os.path.join(pasta_config(), "unichat_historico.json")

    def _carregar_historico(self):
        try:
            with open(self.HISTORICO_FILE) as f:
                dados = json.load(f)
            return [tuple(h) for h in dados if len(h) == 4][-50:]
        except Exception:
            return []

    def _gravar_historico(self):
        try:
            os.makedirs(os.path.dirname(self.HISTORICO_FILE), exist_ok=True)
            with open(self.HISTORICO_FILE, "w") as f:
                json.dump(self.historico[-50:], f, ensure_ascii=False)
        except Exception:
            pass

    def _registrar_historico(self, nome, original, traducao):
        hora = time.strftime("%H:%M")
        self.historico.append((hora, nome, original, traducao))
        self.historico = self.historico[-50:]
        self._gravar_historico()
        return hora

    def copiar_historico(self):
        if not self.historico:
            self.escrever("Historico vazio ainda.\n")
            return
        texto = "\n\n".join(
            f"[{hora}] {nome + ': ' if nome else ''}{original}\n-> {traducao}"
            for hora, nome, original, traducao in self.historico)
        self.root.clipboard_clear()
        self.root.clipboard_append(texto)
        self.escrever(f"Historico copiado ({len(self.historico)} traducoes).\n")

    # ---------- v19: notas ----------
    NOTAS_FILE = os.path.join(pasta_config(), "unichat_notas.json")

    def _carregar_notas(self):
        try:
            with open(self.NOTAS_FILE) as f:
                dados = json.load(f)
            return [tuple(n) for n in dados if len(n) == 2]
        except Exception:
            return []

    def _gravar_notas(self):
        try:
            os.makedirs(os.path.dirname(self.NOTAS_FILE), exist_ok=True)
            with open(self.NOTAS_FILE, "w") as f:
                json.dump(self.notas, f, ensure_ascii=False)
        except Exception:
            pass

    def _atualizar_lista_notas(self):
        self.lista_notas.delete(0, "end")
        for original, traducao in self.notas:
            self.lista_notas.insert("end", f"{original}  ->  {traducao}")

    def salvar_frase(self):
        if not self.ultimas:
            self.escrever("Nenhuma frase traduzida ainda pra salvar.\n")
            return
        frase = self.ultimas[-1]
        if frase in self.notas:
            self.escrever("Essa frase ja esta nas notas.\n")
            return
        self.notas.append(frase)
        self._gravar_notas()
        self._atualizar_lista_notas()
        self.escrever(f"Salva nas notas: {frase[0]} -> {frase[1]}\n")

    def alternar_notas(self):
        if self._notas_visivel:
            self.painel_notas.pack_forget()
        else:
            self.painel_notas.pack(fill="x", padx=6, pady=4)
            self._atualizar_lista_notas()
        self._notas_visivel = not self._notas_visivel

    def _nota_selecionada(self):
        sel = self.lista_notas.curselection()
        if not sel or sel[0] >= len(self.notas):
            self.escrever("Selecione uma frase nas notas primeiro.\n")
            return None
        return self.notas[sel[0]]

    def copiar_nota(self):
        nota = self._nota_selecionada()
        if not nota:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(nota[1])
        self.escrever(f"Copiado: {nota[1]}\n")

    def apagar_nota(self):
        sel = self.lista_notas.curselection()
        if not sel or sel[0] >= len(self.notas):
            self.escrever("Selecione uma frase nas notas primeiro.\n")
            return
        self.notas = excluir_notas(self.notas, sel[0])
        self._gravar_notas()
        self._atualizar_lista_notas()
        self.escrever("Nota excluida.\n")

    def excluir_todas_notas(self):
        if not self.notas:
            self.escrever("Nenhuma nota pra excluir.\n")
            return
        quantas = len(self.notas)
        self.notas = excluir_notas(self.notas)
        self._gravar_notas()
        self._atualizar_lista_notas()
        self.escrever(f"{quantas} nota(s) excluida(s).\n")

    def enviar_nota(self):
        """Manda o original (EN) da nota direto pro chat do jogo."""
        nota = self._nota_selecionada()
        if not nota:
            return
        self.escrever(f"Voce (en): {nota[0]}\n")
        threading.Thread(target=self._digitar_no_jogo,
                         args=(nota[0],), daemon=True).start()

    def _avisar_offline(self):
        ok = _carregar_modelo("en", "pt") and _carregar_modelo("pt", "en")
        if ok:
            self.root.after(0, self.escrever,
                            uni.texto(self.natural,
                                      "offline_pronta") + "\n")
            return
        if E_WINDOWS:
            # um clique e pronto: baixa os modelos sozinho,
            # traduzindo pela internet enquanto isso
            self.root.after(0, self.escrever,
                            uni.texto(self.natural,
                                      "offline_baixando") + "\n")
            baixou = baixar_modelos_offline(
                avisar=lambda m: self.root.after(0, self.escrever, m))
            ok = baixou and _carregar_modelo("en", "pt")
            self.root.after(0, self.escrever,
                            uni.texto(self.natural,
                                      "offline_pronta"
                                      if ok else
                                      "offline_falha") + "\n")
            return
        self.root.after(0, self.escrever,
                        uni.texto(self.natural,
                                  "offline_ausente") + "\n")

    def fechar(self):
        """Fecha o programa de verdade e apaga o PID file."""
        self.rodando = False
        try:
            if os.path.exists(PID_FILE):
                os.remove(PID_FILE)
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)

    def trabalhador_traducao(self):
        """Consome a fila: junta as linhas novas e traduz tudo
        numa so chamada ao `trans`, mostrando original + traducao
        na ordem. O loop de OCR nunca espera por isso."""
        while True:
            try:
                geracao, linhas = self.fila_traducao.get(timeout=0.5)
            except queue.Empty:
                continue
            # Junta mais linhas que chegaram no mesmo instante.
            # v24: item de geracao velha (enfileirado antes da
            # limpeza automatica) e descartado e liberado, pra
            # nao sujar a tela limpa nem sumir pra sempre.
            while True:
                try:
                    geracao_mais, mais = self.fila_traducao.get_nowait()
                except queue.Empty:
                    break
                if geracao_mais == geracao:
                    linhas.extend(mais)
                else:
                    liberar_linhas(mais, self.em_voo)
            if geracao != self._geracao_limpeza:
                liberar_linhas(linhas, self.em_voo)
                continue
            if not linhas:
                continue
            # v23: fila grande traduz em lotes de 15, sem
            # descartar o resto (antes passava de 15 e o
            # excedente sumia, ja marcado como visto).
            # Vista so depois do sucesso; falha libera a
            # linha pra proxima captura tentar de novo.
            algum_sucesso = False
            for ini in range(0, len(linhas), 15):
                lote = linhas[ini:ini + 15]
                com_idioma = traduzir_entrada(
                    [l[1] for l in lote], self.natural)
                trad_linhas = [t for t, _ in com_idioma]
                # v24: chat fechou e a tela limpou enquanto
                # traduzia: nao mostra, nao marca vista,
                # libera pra traduzir quando o chat voltar.
                if geracao != self._geracao_limpeza:
                    liberar_linhas(linhas[ini:], self.em_voo)
                    algum_sucesso = True  # nao e falha de traducao
                    break
                sucessos = confirmar_traduzidas(
                    lote, trad_linhas, self.vistas, self.em_voo)
                algum_sucesso = algum_sucesso or bool(sucessos)
                idiomas_lote = {l[1]: i for l, (_, i)
                                in zip(lote, com_idioma)}
                for nome, linha, t in sucessos:
                    idioma_linha = idiomas_lote.get(linha, "en")
                    if idioma_linha != self.natural:
                        linha = f"[{idioma_linha}] {linha}"
                    self.ultimas.append((linha, t))
                    self.ultimas = self.ultimas[-30:]
                    hora = self._registrar_historico(nome, linha, t)
                    quem = f"{nome}: " if nome else ""
                    self.root.after(0, self.escrever,
                                    f"[{hora}] {quem}{linha}\n-> {t}\n\n")
            if not algum_sucesso:
                # Traducao fora do ar: espera um pouco antes de
                # liberar pra nova tentativa, pra nao martelar
                # a cada captura de 0,4s.
                time.sleep(2)

    def _limpar_telas(self):
        """Apaga a tela de traducoes e o overlay (so o visual)."""
        self.log.config(state="normal")
        self.log.delete("1.0", "end")
        self.log.config(state="disabled")
        txt = getattr(self, "_overlay_txt", None)
        if txt:
            txt.config(state="normal")
            txt.delete("1.0", "end")
            txt.config(state="disabled")

    def limpar(self):
        self._limpar_telas()
        # v15: nao limpa self.vistas - limpar a tela nao pode
        # fazer ele retraduzir o chat inteiro de novo
        self.pendentes.clear()

    def limpar_automatico(self):
        """v24: chat do jogo fechou -> tela limpa, sem lixo.

        So o visual: historico (disco), notas e linhas ja
        vistas ficam, senao reabrir o chat retraduzia tudo
        e o historico do overlay sumia. A geracao ja foi
        avancada no loop ao detectar o fechamento, entao
        traducao ainda na fila e descartada pelo trabalhador.
        """
        self._limpar_telas()
        self.pendentes.clear()
        # sem "->" no texto, escrever() nao poe no overlay:
        # o overlay fica limpo de verdade, so a janela
        # principal mostra o aviso de aguardando.
        self.escrever("Chat fechado: traducoes limpas. "
                      "Aguardando chat...\n")

    def escrever(self, texto):
        try:
            self.log.config(state="normal")
            # v25: original em pergaminho, traducao ("-> ...")
            # em verde-agua negrito, aviso em cinza italico
            for linha in texto.splitlines(keepends=True):
                if linha.lstrip().startswith("->"):
                    self.log.insert("end", linha, "traducao")
                elif "->" in linha:
                    antes, depois = linha.split("->", 1)
                    self.log.insert("end", antes + "->")
                    self.log.insert("end", depois, "traducao")
                else:
                    self.log.insert("end", linha)
            self.log.see("end")
            self.log.config(state="disabled")
            if getattr(self,"_overlay_txt",None) and "->" in texto:
                t=self._overlay_txt; t.config(state="normal"); t.insert("end",texto); t.see("end"); t.config(state="disabled")
        except Exception:
            pass

    def detectar_area(self):
        self._status(uni.texto(self.natural, "detectando"),
                     COR["ouro_claro"], chave="detectando")
        threading.Thread(target=self._detectar_area_thread, daemon=True).start()

    def _amostrar(self):
        """Esconde a janelinha e le uma amostra da area atual."""
        try:
            sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
            geo = geometria_modo(self.modo_janela, sw, sh)
            if geo:
                self.root.geometry(geo)
        except Exception:
            pass
        self.root.withdraw()
        self.root.after(400, self._amostra_chat)

    def _detectar_area_thread(self):
        geo = detectar_chat_jogo()
        self.root.after(0, self._detectar_resultado, geo)

    def _detectar_resultado(self, geo):
        if not geo:
            self._status(uni.texto(self.natural,
                                   "nao_detectado"),
                         COR["perigo"], chave="nao_detectado")
            self.escrever("Nao achei a janela do 7 Days To Die aberta.\n"
                          "Abra o jogo primeiro, ou use Selecionar area.\n")
            return
        self.geometria = geo
        os.makedirs(os.path.dirname(GEOMETRIA_FILE), exist_ok=True)
        open(GEOMETRIA_FILE, "w").write(geo)
        self._status(uni.texto(self.natural, "area_ok"),
                     COR["traducao"], chave="area_ok")
        self.escrever(f"Chat detectado: {geo}\n"
                      "Escondendo a janelinha para ler uma amostra...\n")
        self._amostrar()

    def _amostra_chat(self):
        """Uma leitura de teste logo apos detectar, para o
        usuario ver na hora se a area esta certa. Roda na
        thread da interface, com a janela escondida, para o
        maim nao fotografar a propria janelinha."""
        texto = ocr_area(self.geometria)
        self.root.deiconify()
        linhas = [limpar_linha_chat(l)
                   for l in texto.splitlines() if l.strip()]
        linhas = [l for l in linhas if l and not eh_lixo(l)]
        if linhas:
            amostra = "\n".join("  | " + l for l in linhas[:4])
            self.escrever(f"Amostra do que li no chat:\n{amostra}\n"
                          "Se for lixo, use Selecionar area.\n"
                          "Se estiver certo, clique em Iniciar.\n")
        else:
            self.escrever("Amostra vazia: nao li nada nessa area.\n"
                          "O chat pode estar vazio agora, ou a area "
                          "esta errada — use Selecionar area.\n")

    def _selecionar_area_tk(self, ao_terminar):
        """Arrastar o mouse sobre o chat, desenhando na tela.

        E o substituto do `slop` no Windows: janela
        transparente por cima de tudo, retangulo vermelho
        acompanhando o mouse, Esc cancela."""
        self.root.withdraw()
        sel = tk.Toplevel(self.root)
        sel.overrideredirect(True)
        sel.attributes("-topmost", True)
        try:
            sel.attributes("-alpha", 0.35)
        except Exception:
            pass
        largura = sel.winfo_screenwidth()
        altura = sel.winfo_screenheight()
        sel.geometry(f"{largura}x{altura}+0+0")
        sel.configure(bg="black", cursor="crosshair")
        canvas = tk.Canvas(sel, bg="black", highlightthickness=0)
        canvas.pack(fill="both", expand=True)
        canvas.create_text(largura // 2, 40,
                           text=uni.texto(self.natural,
                                          "arraste_chat_esc"),
                           fill="white", font=(FONTE, 16, "bold"))
        inicio = [None]
        retangulo = [None]

        def apertou(e):
            inicio[0] = (e.x_root, e.y_root)
            retangulo[0] = canvas.create_rectangle(
                e.x, e.y, e.x, e.y, outline="red", width=3)

        def arrastou(e):
            if inicio[0] and retangulo[0]:
                canvas.coords(retangulo[0],
                              inicio[0][0] - sel.winfo_rootx(),
                              inicio[0][1] - sel.winfo_rooty(),
                              e.x, e.y)

        def soltou(e):
            geo = ""
            if inicio[0]:
                x0, y0 = inicio[0]
                x, y = min(x0, e.x_root), min(y0, e.y_root)
                w, h = abs(e.x_root - x0), abs(e.y_root - y0)
                if w > 20 and h > 20:
                    geo = f"{w}x{h}+{x}+{y}"
            sel.destroy()
            self.root.deiconify()
            ao_terminar(geo)

        def cancelou(e=None):
            sel.destroy()
            self.root.deiconify()
            ao_terminar("")

        canvas.bind("<ButtonPress-1>", apertou)
        canvas.bind("<B1-Motion>", arrastou)
        canvas.bind("<ButtonRelease-1>", soltou)
        sel.bind("<Escape>", cancelou)
        sel.focus_force()

    def traduzir_selecao(self):
        self.escrever("Arraste o mouse sobre o texto que quer traduzir...\n")
        if E_WINDOWS:
            self._selecionar_area_tk(self._traduzir_area_escolhida)
            return
        self.root.withdraw()
        time.sleep(0.3)
        geo = rodar(["slop", "-f", "%wx%h+%x+%y", "-b", "3",
                     "-c", "1,0,0,0.6"], timeout=60)
        self.root.deiconify()
        if not geo:
            return
        texto = ocr_area(geo)
        brutas = [(extrair_nome(linha), limpar_linha_chat(linha))
                  for linha in texto.splitlines() if linha.strip()]
        # v23: mesmo caminho do loop (em voo, vista so depois)
        novas = filtrar_novas(brutas, self.vistas, self.em_voo)
        if novas:
            self.fila_traducao.put((self._geracao_limpeza, novas))

    def _traduzir_area_escolhida(self, geo):
        if not geo:
            return
        texto = ocr_area(geo)
        brutas = [(extrair_nome(linha), limpar_linha_chat(linha))
                  for linha in texto.splitlines() if linha.strip()]
        novas = filtrar_novas(brutas, self.vistas, self.em_voo)
        if novas:
            self.fila_traducao.put((self._geracao_limpeza, novas))

    def _salvar_area(self, geo):
        if geo:
            self.geometria = geo
            os.makedirs(os.path.dirname(GEOMETRIA_FILE), exist_ok=True)
            open(GEOMETRIA_FILE, "w").write(geo)
            self.escrever(f"Area definida: {geo}\n")

    def selecionar_area(self):
        self.escrever("Arraste o mouse sobre o chat do jogo...\n")
        if E_WINDOWS:
            self._selecionar_area_tk(self._salvar_area)
            return
        self.root.withdraw()
        time.sleep(0.3)
        geo = rodar(["slop", "-f", "%wx%h+%x+%y", "-b", "3",
                     "-c", "1,0,0,0.6"], timeout=60)
        self.root.deiconify()
        if geo:
            self.geometria = geo
            os.makedirs(os.path.dirname(GEOMETRIA_FILE), exist_ok=True)
            open(GEOMETRIA_FILE, "w").write(geo)
            self.escrever(f"Area definida: {geo}\n")

    def alternar(self):
        if not self.geometria:
            # v7: a deteccao agora e assincrona (roda numa thread),
            # entao nao da para iniciar no mesmo clique. Avisa e
            # pede o segundo clique depois que detectar.
            self.detectar_area()
            self.escrever("Detectando o chat... quando aparecer "
                          "\"Chat detectado\" no log, clique em "
                          "Iniciar de novo.\n")
            return
        self.rodando = not self.rodando
        if self.rodando:
            self.btn_iniciar.config(text=uni.texto(self.natural, "parar"))
            self._status(uni.texto(self.natural, "traduzindo"),
                         COR["traducao"], chave="traduzindo")
            threading.Thread(target=self.loop, daemon=True).start()
        else:
            self.btn_iniciar.config(text=uni.texto(self.natural, "iniciar"))
            self._status(uni.texto(self.natural, "parado"),
                         COR["suave"], chave="parado")

    def loop(self):
        # v7: sem a trava de "jogo ativo". Antes o OCR so rodava
        # quando o jogo era a janela ativa, e a janelinha do
        # tradutor (sempre por cima) pausava tudo quando clicada.
        # Agora roda enquanto estiver em "Traduzindo...".
        # Linhas novas vao direto para a fila na primeira vez
        # que aparecem (sem esperar 2 capturas).
        while self.rodando:
            inicio = time.monotonic()
            texto = ocr_area(self.geometria)
            brutas = extrair_linhas_chat(texto)
            # v23: segunda leitura com limiar quando ALGUMA
            # linha de chat ficou de fora (antes so quando
            # nenhuma entrava). Mescla sem duplicar e espera
            # 2s entre leituras extras, pra linha ilegivel
            # parada na tela nao dobrar o OCR toda captura.
            agora = time.monotonic()
            if (precisa_segunda_leitura(texto, brutas)
                    and agora - self._ultima_leitura_extra >= 2):
                self._ultima_leitura_extra = agora
                brutas = mesclar_linhas(
                    brutas,
                    extrair_linhas_chat(
                        ocr_area(self.geometria, alt=True)))
            # v23: em voo agora, vista so depois de traduzir
            novas = filtrar_novas(brutas, self.vistas, self.em_voo)
            # v24: auto-pausa + limpeza automatica. Sem linha
            # de jogador por 5 capturas = chat fechado (so
            # lixo de textura na area): pausa, limpa a tela
            # de traducoes e o overlay uma unica vez e so
            # volta quando uma frase de jogador aparecer.
            limpar_agora = self._detector_chat.atualizar(bool(brutas))
            if brutas:
                if self._pausado_auto:
                    self._pausado_auto = False
                    self.root.after(0, self._status, "Traduzindo...", COR["traducao"])
            elif self._detector_chat.pausado and not self._pausado_auto:
                self._pausado_auto = True
                self.root.after(0, self._status, "Aguardando chat...", COR["ouro_claro"])
            if limpar_agora:
                # avanca a geracao JA, nesta thread: traducao
                # ainda na fila/traduzindo e descartada pelo
                # trabalhador em vez de sujar a tela limpa
                self._geracao_limpeza += 1
                self.root.after(0, self.limpar_automatico)
            if novas and not self._pausado_auto:
                self.fila_traducao.put((self._geracao_limpeza, novas))
            # Espera o resto do intervalo, sem acumular atraso
            decorrido = time.monotonic() - inicio
            time.sleep(max(0.05, INTERVALO - decorrido))


    def enviar_frase(self, frase):
        self.entrada.delete(0,"end"); self.entrada.insert(0,frase); self.enviar()
    def modo_overlay(self):
        if not self.geometria:
            self.escrever("Selecione a area do chat primeiro.\n"); return
        import re as _re
        m=_re.match(r"(\d+)x(\d+)\+(\d+)\+(\d+)",self.geometria)
        if not m: return
        w,h,x,y=map(int,m.groups())
        if self._overlay:
            self._overlay.destroy(); self._overlay=None; self._overlay_txt=None; return
        ov=tk.Toplevel(self.root); ov.overrideredirect(True)
        ov.attributes("-alpha",0.88); ov.attributes("-topmost",True)
        ov.geometry(f"{w}x170+{x}+{min(y+h+10, max(0, ov.winfo_screenheight()-190))}"); ov.configure(bg=COR["fundo"], highlightbackground=COR["ouro"], highlightthickness=1)
        txt=tk.Text(ov,bg=COR["fundo"],fg=COR["traducao"],wrap="word",font=(FONTE,11,"bold"),padx=10,pady=8,highlightthickness=0,borderwidth=0,selectbackground=COR["ouro"],selectforeground="#1a1405")
        barra=tk.Frame(ov,bg=COR["cartao"]); barra.pack(fill="x")
        tk.Label(barra,text="\u2694 UniChat",bg=COR["cartao"],fg=COR["ouro"],font=(FONTE,8,"bold")).pack(side="left",padx=6)
        self._ov_fonte=[11]; self._ov_alpha=[0.88]
        def fonte(d):
            self._ov_fonte[0]=max(8,min(20,self._ov_fonte[0]+d))
            txt.config(font=(FONTE,self._ov_fonte[0],"bold"))
        def alpha(d):
            self._ov_alpha[0]=max(0.3,min(1.0,self._ov_alpha[0]+d))
            ov.attributes("-alpha",self._ov_alpha[0])
        def limpar_ov():
            txt.config(state="normal"); txt.delete("1.0","end"); txt.config(state="disabled")
        self._botoes_overlay={}
        for chave,rot,fn in [(None,"A-",lambda:fonte(-1)),(None,"A+",lambda:fonte(1)),("transparencia",None,lambda:alpha(-0.1)),("solido",None,lambda:alpha(0.1)),("limpar",None,limpar_ov),("copiar_historico",None,self.copiar_historico)]:
            rot=rot or uni.texto(self.natural,chave)
            _b=tk.Button(barra,text=rot,command=fn,bg=COR["cartao2"],fg=COR["texto"],activebackground=COR["ouro"],activeforeground="#1a1405",font=(FONTE,8),borderwidth=0,padx=6,pady=2)
            _b.pack(side="left",padx=1,pady=2)
            if chave: self._botoes_overlay[chave]=_b
        txt.pack(fill="both",expand=True); txt.config(state="disabled")
        def ini(e): ov._dx,ov._dy=e.x_root-ov.winfo_x(),e.y_root-ov.winfo_y()
        def mov(e): ov.geometry(f"+{e.x_root-ov._dx}+{e.y_root-ov._dy}")
        txt.bind("<ButtonPress-1>",ini); txt.bind("<B1-Motion>",mov)
        grip=tk.Label(ov,text="◢",bg=COR["fundo"],fg=COR["ouro"],cursor="bottom_right_corner")
        grip.place(relx=1.0,rely=1.0,anchor="se")
        def rini(e): ov._rw,ov._rh,ov._rx,ov._ry=ov.winfo_width(),ov.winfo_height(),e.x_root,e.y_root
        def rmov(e): ov.geometry(f"{max(200,ov._rw+e.x_root-ov._rx)}x{max(60,ov._rh+e.y_root-ov._ry)}")
        grip.bind("<ButtonPress-1>",rini); grip.bind("<B1-Motion>",rmov)
        self._overlay,self._overlay_txt=ov,txt
        # v21: ja abre mostrando as ultimas traducoes (antes
        # abria vazio e so mostrava traducao feita depois)
        # v22: historico com hora, ultimas 20 (salvo em disco,
        # entao continua la mesmo fechando e abrindo o UniChat)
        txt.config(state="normal")
        txt.insert("end", f"UniChat {VERSAO} - historico\n\n")
        if self.historico:
            for hora, nome, original, traducao in self.historico[-20:]:
                quem = f"{nome}: " if nome else ""
                txt.insert("end", f"[{hora}] {quem}{original}\n-> {traducao}\n\n")
        else:
            txt.insert("end", uni.texto(self.natural,
                       "aguardando_traducoes") + "\n")
        txt.see("end"); txt.config(state="disabled")
        ov.lift()
        self.escrever("Overlay ligado: arrasta ele pra onde quiser.\n")
    def alternar_voz(self):
        if E_WINDOWS:
            self.escrever("Voz pra texto ainda e so no Linux. "
                          "No Windows, escreva na caixinha acima.\n")
            return
        if self._gravando_voz is None:
            self._gravando_voz=subprocess.Popen(["arecord","-f","cd","/tmp/tradutor_voz.wav"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            self.btn_voz.config(text=uni.texto(
                self.natural, "parar_enviar"))
            self.escrever(uni.texto(self.natural, "gravando")
                          + "\n")
        else:
            proc,self._gravando_voz=self._gravando_voz,None; proc.terminate()
            self.btn_voz.config(text=uni.texto(self.natural, "voz"))
            threading.Thread(target=self._processar_voz,daemon=True).start()
    def _processar_voz(self):
        modelo=os.path.expanduser("~/whisper/ggml-tiny.bin")
        saida=rodar(["whisper-cli","-m",modelo,"-l",self.natural,"-nt","-np","-f","/tmp/tradutor_voz.wav"],timeout=120)
        texto=" ".join(saida.split()).strip()
        if not texto or "background" in texto.lower():
            self.root.after(0,self.escrever,"Nao ouvi nada do microfone.\n"); return
        def preencher():
            self.entrada.delete(0,"end"); self.entrada.insert(0,texto); self.enviar()
        self.root.after(0,preencher)


    def _vigiar_tecla(self):
        if E_WINDOWS:
            self._vigiar_tecla_windows()
            return
        # Alt+T (xbindkeys) toca neste arquivo = liga/desliga traducao
        arq = os.path.join(pasta_config(), "unichat_toggle")
        ultimo = os.path.getmtime(arq) if os.path.exists(arq) else 0
        while True:
            time.sleep(0.3)
            try:
                m = os.path.getmtime(arq)
            except Exception:
                continue
            if m != ultimo:
                ultimo = m
                self.root.after(0, self.alternar)

    def _vigiar_tecla_windows(self):
        """Alt+T global = liga/desliga, igual ao Linux."""
        import ctypes
        from ctypes import wintypes
        user32 = ctypes.windll.user32
        MOD_ALT, WM_HOTKEY, VK_T = 0x0001, 0x0312, 0x54
        if not user32.RegisterHotKey(None, 1, MOD_ALT, VK_T):
            return  # outro programa ja usa o Alt+T; sem drama
        msg = wintypes.MSG()
        while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) > 0:
            if msg.message == WM_HOTKEY:
                self.root.after(0, self.alternar)

    def enviar(self):
        texto_natural = self.entrada.get().strip()
        if not texto_natural:
            return
        destino = uni.codigo_do_menu(self.idioma_var.get())
        trad = traduzir_saida(texto_natural, self.natural, destino)
        if not trad:
            self.escrever(uni.texto(self.natural, "falha_envio") + "\n")
            return
        self.escrever(f"{uni.texto(self.natural, 'voce')} "
                      f"({destino}): {trad}\n")
        self.entrada.delete(0, "end")
        self._digitar_no_jogo(trad)

    def _digitar_no_jogo(self, trad):
        # Cada jogo tem sua tecla de chat: 7 Days usa T,
        # Counter-Strike 2 usa Y (chat geral). Tecla escolhida
        # na mao vence o automatico.
        escolha = getattr(self, "_tecla_escolha",
                          "Automatico")
        if E_WINDOWS:
            self._digitar_no_jogo_windows(trad, escolha)
            return
        wid = ""
        tecla_chat = "t"
        for padrao, tecla in JOGOS:
            achados = rodar(["xdotool", "search", "--name", padrao])
            if achados:
                wid = achados.splitlines()[0].strip()
                tecla_chat = tecla
                break
        if not wid:
            nome = rodar(["xdotool", "getactivewindow", "getwindowname"])
            for padrao, tecla in JOGOS:
                if padrao in nome:
                    wid = rodar(["xdotool", "getactivewindow"])
                    tecla_chat = tecla
                    break
        if escolha != "Automatico":
            tecla_chat = "Return" if escolha == "Enter" else escolha.lower()
        if not wid:
            # Titulo nem sempre casa com a busca. Se ele escolheu
            # a tecla na mao, envia pra janela ativa mesmo sem
            # reconhecer o jogo.
            if escolha == "Automatico":
                self.escrever("Nenhum jogo conhecido aberto. "
                              "Escolha a tecla de chat na mao "
                              "(CS = Y) e envie de novo.\n")
                return
            wid = rodar(["xdotool", "getactivewindow"])
        subprocess.run(["xdotool", "windowactivate", "--sync", wid],
                       capture_output=True, timeout=10)
        subprocess.run(["xdotool", "key", tecla_chat],
                       capture_output=True, timeout=10)
        time.sleep(0.4)
        subprocess.run(["xdotool", "type", "--delay", "20", "--", trad],
                       capture_output=True, timeout=20)
        subprocess.run(["xdotool", "key", "Return"],
                       capture_output=True, timeout=10)

    def _digitar_no_jogo_windows(self, trad, escolha):
        import ctypes
        hwnd, tecla_chat, _ = _achar_jogo_windows()
        if escolha != "Automatico":
            tecla_chat = "Return" if escolha == "Enter" else escolha.lower()
        if not hwnd:
            if escolha == "Automatico":
                self.escrever("Nenhum jogo conhecido aberto. "
                              "Escolha a tecla de chat na mao "
                              "(CS = Y), clique no jogo e envie de novo.\n")
                return
            hwnd = ctypes.windll.user32.GetForegroundWindow()
        user32 = ctypes.windll.user32
        if user32.IsIconic(hwnd):
            user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        user32.SetForegroundWindow(hwnd)
        time.sleep(0.4)
        _pressionar_windows(_VK.get(tecla_chat, _VK["t"]))
        time.sleep(0.4)
        _digitar_windows(trad)
        time.sleep(0.1)
        _pressionar_windows(_VK["Return"])


if __name__ == "__main__":
    if E_WINDOWS:
        # Sem isso o Windows escala a janela e a area do chat
        # capturada sai do lugar em tela com zoom (125% etc.).
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    os.makedirs(pasta_config(), exist_ok=True)
    root = tk.Tk()
    TradutorApp(root)
    root.mainloop()
