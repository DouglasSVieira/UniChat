#!/usr/bin/env python3
"""Testes automaticos do UniChat (v1.0).

Rede de seguranca: rodar ANTES de entregar cada versao.
    python3 testes_unichat.py
Sem tela, sem jogo, sem internet: so filtro/parser/dedup.
Casos reais: video do Douglas ([MOD] eeasygoing, Flyboyz),
chat movimentado, lixo de textura/HUD/servidor e os P0
da v23 (blood moon, uma palavra, nome mutilado, vista
antes de traduzir, segunda leitura OCR), da v24
(limpeza automatica ao fechar o chat, excluir notas)
e da v25 (modos de janela Compacta/Normal/Tela cheia).
"""
import sys

import tradutor_chat as t

FALHAS = []


def confere(nome, obtido, esperado):
    if obtido != esperado:
        FALHAS.append(nome)
        print(f"FALHOU {nome}\n  obtido:   {obtido!r}\n"
              f"  esperado: {esperado!r}")
    else:
        print(f"ok     {nome}")


# --- P0: assunto da conversa nao e lixo ---
confere("blood moon traduz",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] proplayer: blood moon tonight"),
        [("proplayer", "blood moon tonight")])
confere("blood moon nao e lixo",
        t.eh_lixo("blood moon tonight"), False)
confere("pobx cash nao e lixo",
        t.eh_lixo("need pobx cash please"), False)
confere("nightmare cash nao e lixo",
        t.eh_lixo("selling nightmare cash cheap"), False)
confere("servidor sai pelo remetente",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] Server: blood moon starts now"),
        [])
confere("linha de servidor sem formato fora",
        t.extrair_linhas_chat("Zombie convoy is coming"),
        [])

# --- P0: uma palavra so ---
for palavra in ("help", "gg", "yes", "ok"):
    confere(f"uma palavra: {palavra}", t.eh_lixo(palavra), False)
confere("uma palavra no chat",
        t.extrair_linhas_chat("[na-pve-hard-1] missbaker: help"),
        [("missbaker", "help")])
confere("fragmento continua lixo", t.eh_lixo("x7"), True)
confere("simbolo continua lixo", t.eh_lixo("### ***"), True)

# --- P0: nome nao mutilado pelo cargo ---
confere("proplayer inteiro",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] proplayer: hello there friend"),
        [("proplayer", "hello there friend")])
confere("godlike inteiro",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] godlike: hello there friend"),
        [("godlike", "hello there friend")])
confere("moderator99 inteiro",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] moderator99: hello there friend"),
        [("moderator99", "hello there friend")])
confere("vip3r inteiro",
        t.extrair_linhas_chat("[na-pve-hard-1] vip3r: gg"),
        [("vip3r", "gg")])
confere("cargo com colchete",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] [MOD] eeasygoing: never had it"),
        [("eeasygoing", "never had it")])
confere("cargo garblado",
        t.extrair_linhas_chat(
            "|pve-hard-1| (MOD) eeasygoing: colored text here"),
        [("eeasygoing", "colored text here")])
confere("cargo sem colchete",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] MOD eeasygoing: bare cargo here"),
        [("eeasygoing", "bare cargo here")])
confere("so cargo, sem canal",
        t.extrair_linhas_chat("[MOD] eeasygoing: only cargo here"),
        [("eeasygoing", "only cargo here")])
confere("mod na mensagem nao vira cargo",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] Flyboyz: anyone selling "
            "High Voltage mod?"),
        [("Flyboyz", "anyone selling High Voltage mod?")])

# --- regressao v21: chat movimentado / continuacao / lixo ---
texto_video = "\n".join([
    "[na-pve-hard-1] ggkias2017: nice base man",
    "[na-pve-hard-1] Flyboyz: anyone selling",
    "high voltage mod for cheap today",
    "[na-pve-hard-1] [MOD] eeasygoing: never had it",
    "Zombie convoy is coming",
    "Health: 100",
    "x7# $% textura da parede",
])
linhas = t.extrair_linhas_chat(texto_video)
confere("video: nomes",
        [n for n, _ in linhas],
        ["ggkias2017", "Flyboyz", "eeasygoing"])
confere("video: continuacao junta",
        linhas[1][1],
        "anyone selling high voltage mod for cheap today")

# --- P0: vista so depois de traduzir ---
vistas = t.VistasRecentes()
em_voo = set()
brutas = [("missbaker", "help me please"),
          ("Flyboyz", "blood moon tonight"),
          ("Doug", "minha propria fala aqui")]
novas = t.filtrar_novas(brutas, vistas, em_voo)
confere("filtrar: Doug fora, resto entra", len(novas), 2)
confere("filtrar: nada visto ainda", len(vistas), 0)
confere("filtrar: em voo segura duplicada",
        t.filtrar_novas(brutas, vistas, em_voo), [])
# traducao falha: libera pra tentar de novo, nao some
sucessos = t.confirmar_traduzidas(novas, [], vistas, em_voo)
confere("falha: nenhum sucesso", sucessos, [])
confere("falha: nada visto", len(vistas), 0)
confere("falha: liberado pra retry",
        len(t.filtrar_novas(brutas, vistas, em_voo)), 2)
# traducao da certo: ai sim vira vista
sucessos = t.confirmar_traduzidas(
    novas, ["me ajuda por favor", "lua de sangue hoje"],
    vistas, em_voo)
confere("sucesso: dois traduzidos", len(sucessos), 2)
confere("sucesso: vistas marcadas", len(vistas), 2)
confere("sucesso: nao retraduz",
        t.filtrar_novas(brutas, vistas, em_voo), [])
# sucesso parcial: quem falhou volta, quem deu certo fica
vistas2, em_voo2 = t.VistasRecentes(), set()
novas2 = t.filtrar_novas(brutas[:2], vistas2, em_voo2)
t.confirmar_traduzidas(novas2, ["me ajuda", ""], vistas2, em_voo2)
confere("parcial: so a falha volta",
        t.filtrar_novas(brutas[:2], vistas2, em_voo2),
        [("Flyboyz", "blood moon tonight")])

# --- P0: segunda leitura OCR ---
# 3 entraram, a do [MOD] ficou garblada de fora: precisa
texto_faltando = "\n".join([
    "[na-pve-hard-1] missbaker: sounds good to me",
    "[na-pve-hard-1] Flyboyz: anyone selling ammo",
    "|pve-hard-1| (MOD) eeasygoing colored text no colon",
])
brutas_f = t.extrair_linhas_chat(texto_faltando)
confere("segunda leitura: falta uma",
        t.precisa_segunda_leitura(texto_faltando, brutas_f), True)
# tudo entrou: nao dobra o OCR
texto_ok = "\n".join([
    "[na-pve-hard-1] missbaker: sounds good to me",
    "[na-pve-hard-1] [MOD] eeasygoing: never had it",
])
confere("segunda leitura: tudo dentro, nao precisa",
        t.precisa_segunda_leitura(
            texto_ok, t.extrair_linhas_chat(texto_ok)), False)
# HUD/textura nao dispara leitura extra
texto_hud = "Health: 100\nStamina: 80\nx7# textura"
confere("segunda leitura: HUD nao dispara",
        t.precisa_segunda_leitura(texto_hud, []), False)
# mescla sem duplicar
mescladas = t.mesclar_linhas(
    brutas_f,
    [("missbaker", "sounds good to me"),
     ("eeasygoing", "colored text here now")])
confere("mescla: entra so a que faltava",
        [n for n, _ in mescladas],
        ["missbaker", "Flyboyz", "eeasygoing"])

confere("nome:mensagem sem espaco (OCR)",
        t.extrair_linhas_chat(
            "[na-pve-hard-1] missbaker:sounds good to me"),
        [("missbaker", "sounds good to me")])

# --- simulacao: chat movimentado, capturas repetidas ---
vistas3, em_voo3 = t.VistasRecentes(), set()
captura = "\n".join([
    "[na-pve-hard-1] missbaker: sounds good to me",
    "[na-pve-hard-1] proplayer: blood moon tonight, help",
    "[na-pve-hard-1] [MOD] eeasygoing: keep it friendly",
    "[na-pve-hard-1] Doug: ja vou ai pessoal",
    "Zombie convoy is coming",
])
total = 0
for _ in range(5):  # mesma tela 5 capturas seguidas
    novas3 = t.filtrar_novas(
        t.extrair_linhas_chat(captura), vistas3, em_voo3)
    total += len(novas3)
    t.confirmar_traduzidas(
        novas3, ["traduzido"] * len(novas3), vistas3, em_voo3)
confere("movimentado: traduz 3, uma vez cada", total, 3)

# --- v24: limpeza automatica quando o chat fecha ---
# antes do primeiro chat nunca limpa (nao apaga instrucoes)
det = t.DetectorChatFechado()
confere("limpeza: inicio sem chat nao limpa",
        [det.atualizar(False) for _ in range(10)], [False] * 10)
confere("limpeza: inicio sem chat pausa", det.pausado, True)
# chat abre: nao limpa, despausa
confere("limpeza: chat aberto nao limpa", det.atualizar(True), False)
confere("limpeza: chat aberto despausa", det.pausado, False)
# 4 capturas sem chat ainda nao e fechamento (chat quieto)
confere("limpeza: 4 sem chat nao limpa",
        [det.atualizar(False) for _ in range(4)], [False] * 4)
confere("limpeza: 4 sem chat nao pausa", det.pausado, False)
# linha de jogador no meio zera a contagem
det.atualizar(True)
confere("limpeza: contagem zerou",
        [det.atualizar(False) for _ in range(4)], [False] * 4)
# 5a captura sem chat: fechou, limpa uma unica vez
confere("limpeza: 5a sem chat limpa", det.atualizar(False), True)
confere("limpeza: fechado pausa", det.pausado, True)
confere("limpeza: continua fechado nao limpa de novo",
        [det.atualizar(False) for _ in range(5)], [False] * 5)
# chat volta e fecha de novo: limpa de novo
confere("limpeza: reabriu nao limpa", det.atualizar(True), False)
confere("limpeza: fechou de novo limpa",
        [det.atualizar(False) for _ in range(5)],
        [False, False, False, False, True])
# so lixo na area conta como chat fechado
det2 = t.DetectorChatFechado()
det2.atualizar(bool(t.extrair_linhas_chat(
    "[na-pve-hard-1] missbaker: sounds good to me")))
lixo = "Health: 100\nx7# textura da parede\nZombie convoy"
confere("limpeza: so lixo fecha e limpa",
        [det2.atualizar(bool(t.extrair_linhas_chat(lixo)))
         for _ in range(5)],
        [False, False, False, False, True])
# descartada na limpeza: liberada, nao vista, volta depois
vistas4, em_voo4 = t.VistasRecentes(), set()
novas4 = t.filtrar_novas(
    [("missbaker", "help me please")], vistas4, em_voo4)
t.liberar_linhas(novas4, em_voo4)
confere("limpeza: descartada nao vira vista", len(vistas4), 0)
confere("limpeza: descartada volta quando chat reabre",
        len(t.filtrar_novas(
            [("missbaker", "help me please")],
            vistas4, em_voo4)), 1)

# --- v24: excluir notas ---
notas = [("help", "ajuda"), ("thanks", "obrigado"),
         ("gg", "bom jogo")]
confere("notas: excluir uma",
        t.excluir_notas(notas, 1),
        [("help", "ajuda"), ("gg", "bom jogo")])
confere("notas: excluir todas", t.excluir_notas(notas), [])
confere("notas: indice invalido nao mexe",
        t.excluir_notas(notas, 9), notas)
confere("notas: original intacta", len(notas), 3)

# --- v25: modos de janela (conforto do usuario) ---
confere("janela: modos validos", t.MODOS_JANELA,
        ("Compacta", "Normal", "Tela cheia"))
confere("janela: modo invalido cai pra Normal",
        t.normalizar_modo("gigante"), "Normal")
confere("janela: modo vazio cai pra Normal",
        t.normalizar_modo(None), "Normal")
confere("janela: compacta e menor que normal",
        t.geometria_modo("Compacta", 1920, 1080),
        "420x360+1484+684")
confere("janela: normal arrastavel no canto",
        t.geometria_modo("Normal", 1920, 1080),
        "560x540+1344+504")
confere("janela: tela cheia sem geometria",
        t.geometria_modo("Tela cheia", 1920, 1080), None)
confere("janela: tela pequena nao estoura",
        t.geometria_modo("Normal", 800, 600),
        "560x540+224+24")
confere("janela: versao atual", t.VERSAO, "v1.2")
import tempfile, os
with tempfile.TemporaryDirectory() as _d:
    _arq = os.path.join(_d, "visual.json")
    confere("janela: sem arquivo salvo e Normal",
            t.carregar_modo_janela(_arq), "Normal")
    confere("janela: salvar compacta",
            t.salvar_modo_janela("Compacta", _arq), True)
    confere("janela: reler compacta salva",
            t.carregar_modo_janela(_arq), "Compacta")
    t.salvar_modo_janela("invalido", _arq)
    confere("janela: salvar invalido grava Normal",
            t.carregar_modo_janela(_arq), "Normal")

# --- Windows: camada de plataforma (simulada no Linux) ---
confere("windows: parse geometria",
        t._parse_geometria("680x470+10+5"), (10, 5, 680, 470))
confere("windows: geometria invalida",
        t._parse_geometria("lixo"), None)
confere("windows: tecla T", t._VK["t"], 0x54)
confere("windows: tecla Enter", t._VK["Return"], 0x0D)
confere("windows: 7 Days usa T",
        dict(t.JOGOS)["7 Days To Die"], "t")
confere("windows: url online en->pt",
        "langpair=en%7Cpt-BR" in t._url_online("hello", "en", "pt"),
        True)

# preparo de OCR com Pillow: amplia 2x, limiar e normaliza
from PIL import Image
_img = Image.new("RGB", (100, 40), (20, 20, 30))
for _x in range(10, 90):
    for _y in range(15, 25):
        _img.putpixel((_x, _y), (0, 255, 255))  # texto ciano
_prep = t.preparar_ocr(_img)
confere("windows: preparo amplia 2x", _prep.size, (200, 80))
_alt = t.preparar_ocr(_img, alt=True)
confere("windows: limiar texto claro vira preto",
        _alt.getpixel((100, 40)), 0)
confere("windows: limiar fundo escuro vira branco",
        _alt.getpixel((5, 5)), 255)

# OCR chama o tesseract embutido com tessdata (rodar falso)
_chamadas = []
_rodar_orig = t.rodar
t.rodar = lambda cmd, **kw: _chamadas.append(cmd) or "texto lido"
_capturar_orig = t.capturar_area
t.capturar_area = lambda geo: _img
_cmd_orig = t._comando_tesseract
t._comando_tesseract = lambda: ("tesseract.exe", "tessdata")
confere("windows: ocr devolve texto",
        t.ocr_area("100x40+0+0"), "texto lido")
confere("windows: ocr usa tessdata embutido",
        _chamadas[0][-2:], ["--tessdata-dir", "tessdata"])
t.rodar, t.capturar_area, t._comando_tesseract = (
    _rodar_orig, _capturar_orig, _cmd_orig)

# reserva online: resposta da API vira traducao (sem internet)
import io, json as _json
class _Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): self.close()
_urlopen_orig = t.urllib.request.urlopen
t.urllib.request.urlopen = lambda req, timeout=0: _Resp(
    _json.dumps({"responseData": {"translatedText": "ola"}}
                ).encode())
confere("windows: reserva online traduz",
        t.traduzir_online("hello", "en", "pt"), "ola")
t.urllib.request.urlopen = _urlopen_orig

# download de modelo: zip baixado e extraido (sem internet)
import zipfile as _zip
with tempfile.TemporaryDirectory() as _d:
    _orig_dados = t.pasta_dados
    t.pasta_dados = lambda: _d
    def _urlretrieve_falso(url, destino):
        par = "en_pt" if "en_pt" in url else "pt_en"
        with _zip.ZipFile(destino, "w") as z:
            z.writestr(f"translate-{par}-1_9/model/model.bin", "x")
            z.writestr(f"translate-{par}-1_9/sentencepiece.model", "x")
    _urlretrieve_orig = t._baixar_arquivo
    t._baixar_arquivo = _urlretrieve_falso
    confere("windows: baixa e extrai modelos",
            t.baixar_modelos_offline(), True)
    confere("windows: modelo achado depois do download",
            bool(t._achar_modelo("en", "pt")), True)
    t._baixar_arquivo = _urlretrieve_orig
    t.pasta_dados = _orig_dados

# --- v1.1: linguas do servidor europeu ---
FRASES = {
    "en": "hello friend, i need help with the blood moon tonight",
    "es": "hola amigo, necesito ayuda con la luna de sangre",
    "fr": "bonjour ami, j'ai besoin d'aide pour la nuit",
    "de": "hallo freund, ich brauche hilfe in der nacht",
    "it": "ciao amico, ho bisogno di aiuto per la notte",
    "ru": "привет друг, мне нужна помощь сегодня ночью",
    "zh": "你好朋友，我今晚需要帮助",
    "pt": "ola amigo, preciso de ajuda hoje a noite",
}
for _idioma, _frase in FRASES.items():
    confere(f"lingua: detecta {_idioma}",
            t.detectar_idioma(_frase), _idioma)
confere("lingua: curta ambigua cai pra en",
        t.detectar_idioma("gg wp"), "en")
confere("lingua: rota es->pt pivo",
        t.rota_modelos("es", "pt"), [("es", "en"), ("en", "pt")])
confere("lingua: rota pt->de pivo",
        t.rota_modelos("pt", "de"), [("pt", "en"), ("en", "de")])
confere("lingua: rota en->pt direta",
        t.rota_modelos("en", "pt"), [("en", "pt")])
confere("lingua: mesma lingua sem modelo",
        t.rota_modelos("pt", "pt"), [])
confere("lingua: todas tem modelo nos dois sentidos",
        all(f"{i}_en" in t.MODELOS_ARGOS
            and f"en_{i}" in t.MODELOS_ARGOS
            for i in ("es", "fr", "de", "it", "ru", "zh")), True)
# normalizar nao apaga russo/chines (dedup)
confere("lingua: normalizar russo",
        bool(t.normalizar("привет друг")), True)
confere("lingua: normalizar chines",
        bool(t.normalizar("你好朋友")), True)
confere("lingua: russo nao e lixo",
        t.eh_lixo("привет друг нужна помощь"), False)
confere("lingua: chines nao e lixo",
        t.eh_lixo("你好朋友需要帮助"), False)
confere("lingua: linha russa extrai",
        t.extrair_linhas_chat("[eu-pve-1] ivan: привет друг"),
        [("ivan", "привет друг")])
# lote auto: portugues passa direto, resto traduz (online falso)
_online_orig = t.traduzir_online
t.traduzir_online = lambda texto, o, d: f"[{o}->{d}] {texto}"
_garantir_orig = t.garantir_modelos
t.garantir_modelos = lambda o, d: None
_off_orig = t.traduzir_offline
t.traduzir_offline = lambda linhas, o, d: None
_lote = t.traduzir_lote_com_idioma(
    [FRASES["es"], FRASES["pt"], FRASES["ru"]], "auto", "pt")
confere("lingua: lote detecta es", _lote[0][1], "es")
confere("lingua: lote pt passa direto", _lote[1][0], FRASES["pt"])
confere("lingua: lote detecta ru", _lote[2][1], "ru")
confere("lingua: envio pt->de",
        t.traduzir("preciso de ajuda", "pt", "de").startswith(
            "[pt->de]"), True)
t.traduzir_online, t.garantir_modelos = _online_orig, _garantir_orig
t.traduzir_offline = _off_orig
# pivo offline com modelos falsos em memoria
import types as _types
class _SP:
    def encode(self, texto, out_type=str):
        return texto.split()
    def decode(self, toks):
        return " ".join(toks)
class _TR:
    def __init__(self, marca):
        self.marca = marca
    def translate_batch(self, toks, beam_size=1):
        return [_types.SimpleNamespace(
            hypotheses=[[self.marca] + list(tk)]) for tk in toks]
_modelos_orig = dict(t._MODELOS)
t._MODELOS[("es", "en")] = (_SP(), _TR("EN"))
t._MODELOS[("en", "pt")] = (_SP(), _TR("PT"))
confere("lingua: pivo offline es->en->pt",
        t.traduzir_offline(["hola amigo"], "es", "pt"),
        ["PT EN hola amigo"])
t._MODELOS.clear(); t._MODELOS.update(_modelos_orig)
# download sob demanda: so o par pedido, versao certa
import tempfile as _tf2, zipfile as _zip2
with _tf2.TemporaryDirectory() as _d2:
    _dados_orig = t.pasta_dados
    t.pasta_dados = lambda: _d2
    _urls = []
    def _retrieve(url, destino):
        _urls.append(url)
        par = url.split("translate-")[1].rsplit("-", 1)[0]
        with _zip2.ZipFile(destino, "w") as z:
            z.writestr(f"translate-{par}-x/model/model.bin", "x")
            z.writestr(f"translate-{par}-x/sentencepiece.model", "x")
    _retrieve_orig = t._baixar_arquivo
    t._baixar_arquivo = _retrieve
    confere("lingua: baixa so es_en sob demanda",
            t.baixar_modelos_pares([("es", "en")]), True)
    confere("lingua: url es_en versao 1_9",
            _urls, ["https://argos-net.com/v1/"
                    "translate-es_en-1_9.argosmodel"])
    confere("lingua: faltando pt->it so en_it",
            t.modelos_faltando("pt", "it"),
            [("pt", "en"), ("en", "it")]
            if not t._achar_modelo("pt", "en")
            else [("en", "it")])
    t._baixar_arquivo = _retrieve_orig
    t.pasta_dados = _dados_orig
# OCR: so linguas com traineddata presente
with _tf2.TemporaryDirectory() as _d3:
    for _l in ("eng", "spa", "rus"):
        open(f"{_d3}/{_l}.traineddata", "w").close()
    confere("lingua: ocr usa as instaladas",
            t._linguas_ocr(_d3), ("eng+spa+rus", _d3))

# --- v1.2: tradutor universal + launcher unico ---
import unichat_universal as uni
confere("universal: versao v1.2", t.VERSAO, "v1.2")
confere("universal: 8 linguas", len(uni.CODIGOS), 8)
confere("universal: nome na propria lingua",
        uni.nome_menu("de"), "🇩🇪 Deutsch")
confere("universal: menu volta pro codigo",
        uni.codigo_do_menu("🇷🇺 Русский"), "ru")
confere("universal: destino padrao alemao",
        uni.destino_padrao("de"), "en")
confere("universal: destino padrao ingles",
        uni.destino_padrao("en"), "pt")
confere("universal: interface alema",
        uni.texto("de", "iniciar"), "▶ Start")
confere("universal: interface russa",
        uni.texto("ru", "enviar"), "Отправить")
confere("universal: todas tem textos principais",
        all(all(k in uni.TEXTOS[c] for k in
                ("escolha_lingua", "iniciar", "enviar", "instalar",
                 "atualizar", "voltar", "desinstalar", "abrir"))
            for c in uni.CODIGOS), True)
confere("universal: frases rapidas nas 8 linguas",
        all(len(uni.FRASES_RAPIDAS[c]) == 8 for c in uni.CODIGOS),
        True)
with _tf2.TemporaryDirectory() as _dcfg:
    _cfg = os.path.join(_dcfg, "unichat_config.json")
    confere("universal: primeira abertura sem config",
            uni.carregar_config(_cfg), {})
    uni.salvar_config("de", "pt", _cfg)
    confere("universal: escolha salva e relida",
            uni.carregar_config(_cfg),
            {"natural": "de", "destino": "pt"})
    uni.salvar_config("pt", "ru", _cfg)
    confere("universal: troca de lingua salva",
            uni.carregar_config(_cfg)["natural"], "pt")
confere("universal: modelos base alemao",
        uni.pares_modelo_base("de", "pt"),
        [("de", "en"), ("en", "de"), ("pt", "en"), ("en", "pt")])
confere("universal: modelos base brasileiro",
        uni.pares_modelo_base("pt", "en"),
        [("pt", "en"), ("en", "pt")])
# entrada/saida em pares cruzados (online falso)
_online_orig2 = t.traduzir_online
t.traduzir_online = lambda texto, o, d: f"[{o}->{d}] {texto}"
_garantir_orig2 = t.garantir_modelos
t.garantir_modelos = lambda o, d: None
_off_orig2 = t.traduzir_offline
t.traduzir_offline = lambda linhas, o, d: None
# usuario alemao lendo portugues
_entrada_de = t.traduzir_entrada([FRASES["pt"], FRASES["de"]], "de")
confere("universal: alemao le pt traduzido",
        _entrada_de[0][0].startswith("[pt->de]"), True)
confere("universal: alemao le alemao direto",
        _entrada_de[1][0], FRASES["de"])
# usuario brasileiro respondendo em russo
confere("universal: brasileiro responde em russo",
        t.traduzir_saida("preciso de ajuda", "pt", "ru"),
        "[pt->ru] preciso de ajuda")
# usuario espanhol respondendo em chines; mesma lingua passa
confere("universal: espanhol responde em chines",
        t.traduzir_saida("necesito ayuda", "es", "zh"),
        "[es->zh] necesito ayuda")
confere("universal: mesma lingua passa direto",
        t.traduzir_saida("hola amigo", "es", "es"), "hola amigo")
t.traduzir_online, t.garantir_modelos = _online_orig2, _garantir_orig2
t.traduzir_offline = _off_orig2

# launcher: ciclo completo do usuario leigo, sem internet
import unichat_launcher as launcher
import zipfile as _zip3
def _pacote_app(caminho, marca):
    with _zip3.ZipFile(caminho, "w") as z:
        z.writestr("UniChat", f"#!/bin/sh\necho {marca}\n")
        z.writestr("tradutor_chat.py", f"# {marca}\n")
        z.writestr("unichat_universal.py", "# universal\n")
with _tf2.TemporaryDirectory() as _dl:
    _base = os.path.join(_dl, "base")
    _modelos = os.path.join(_dl, "modelos")
    _cfg = os.path.join(_dl, "config", "unichat_config.json")
    uni.salvar_config("de", "pt", _cfg)
    _zips = {}
    for _v in ("v1.2", "v1.3"):
        _zips[_v] = os.path.join(_dl, f"app-{_v}.zip")
        _pacote_app(_zips[_v], _v)
    def _baixar_falso(url, destino):
        if "argos-net" in url:
            par = url.split("translate-")[1].rsplit("-", 1)[0]
            with _zip3.ZipFile(destino, "w") as z:
                z.writestr(f"translate-{par}-x/model/model.bin", "x")
        else:
            import shutil as _sh
            _sh.copy(_zips[url.rsplit("/", 1)[-1]], destino)
    def _release_falsa(url):
        return [{"tag_name": "v1.3", "draft": False, "assets": [
            {"name": "unichat-app-linux.zip",
             "browser_download_url": "local/v1.3", "size": 1234},
            {"name": "unichat-app-windows.zip",
             "browser_download_url": "local/v1.3", "size": 5678}]}]
    _ger = launcher.Gerenciador(
        base=_base, modelos=_modelos, config=_cfg,
        baixar=_baixar_falso, ler_json=_release_falsa,
        plat="linux")
    confere("launcher: comeca sem instalar", _ger.instalado(), False)
    confere("launcher: acha release do sistema",
            _ger.release_mais_nova(), ("v1.3", "local/v1.3", 1234))
    _ger.instalar("v1.2", "local/v1.2")
    confere("launcher: instalou v1.2", _ger.versao_atual(), "v1.2")
    confere("launcher: executavel existe", _ger.instalado(), True)
    # modelos so da lingua usada (alemao + destino pt)
    _faltam = _ger.modelos_base("de", "pt")
    confere("launcher: modelos alemao faltando",
            sorted(p for p, _mb in _faltam),
            ["de_en", "en_de", "en_pt", "pt_en"])
    confere("launcher: tamanho modelos avisado",
            _ger.tamanho_modelos_mb("de", "pt"), 151 + 151 + 81 + 80)
    _ger.baixar_modelos("de", "pt")
    confere("launcher: modelos baixados uma vez",
            _ger.modelos_base("de", "pt"), [])
    # atualizar guarda a anterior; voltar troca
    _ger.instalar("v1.3", "local/v1.3")
    confere("launcher: atualizou v1.3", _ger.versao_atual(), "v1.3")
    confere("launcher: anterior guardada",
            _ger.versao_anterior(), "v1.2")
    confere("launcher: voltar versao", _ger.voltar_versao(), "v1.2")
    confere("launcher: voltar de novo", _ger.voltar_versao(), "v1.3")
    # desinstalar sem dados: modelos e config ficam
    _ger.desinstalar(remover_dados=False)
    confere("launcher: desinstalou", _ger.instalado(), False)
    confere("launcher: modelos ficaram",
            os.path.isdir(_modelos), True)
    confere("launcher: config ficou", os.path.exists(_cfg), True)
    # reinstalar e desinstalar com dados: tudo sai
    _ger.instalar("v1.3", "local/v1.3")
    _ger.desinstalar(remover_dados=True)
    confere("launcher: desinstalar com dados apaga modelos",
            os.path.isdir(_modelos), False)
    confere("launcher: desinstalar com dados apaga config",
            os.path.exists(_cfg), False)
    # zip malicioso nao escapa da pasta
    _mau = os.path.join(_dl, "mau.zip")
    with _zip3.ZipFile(_mau, "w") as z:
        z.writestr("../fora.txt", "x")
    try:
        with _zip3.ZipFile(_mau) as z:
            launcher.Gerenciador._extrair_seguro(
                z, os.path.join(_dl, "extraido"))
        _escapou = True
    except RuntimeError:
        _escapou = False
    confere("launcher: zip nao escapa da pasta", _escapou, False)


# --- remover linguas/modelos que nao usa (pedido 19/12) ---
with _tf2.TemporaryDirectory() as _dl2:
    _modelos2 = os.path.join(_dl2, "packages")
    def _modelo_falso(par, kb):
        pasta = os.path.join(_modelos2, f"translate-{par}-1_9",
                             "model")
        os.makedirs(pasta)
        with open(os.path.join(pasta, "model.bin"), "wb") as f:
            f.write(b"x" * kb * 1024)
    # brasileiro baixou en, ru e es, mas so usa ingles
    for _par, _kb in (("en_pt", 80), ("pt_en", 79),
                      ("ru_en", 150), ("en_ru", 190),
                      ("es_en", 280)):
        _modelo_falso(_par, _kb)
    _grupos = uni.linguas_instaladas(_modelos2)
    confere("remover: linguas listadas",
            [g["lingua"] for g in _grupos], ["pt", "es", "ru"])
    confere("remover: tamanho por lingua",
            {g["lingua"]: g["bytes"] // 1024 for g in _grupos},
            {"pt": 159, "es": 280, "ru": 340})
    confere("remover: total ocupado",
            uni.total_modelos_bytes(_modelos2) // 1024, 779)
    confere("remover: sentidos da lingua",
            [m["par"] for g in _grupos if g["lingua"] == "ru"
             for m in g["modelos"]], ["en_ru", "ru_en"])
    # protecao da lingua em uso
    confere("remover: natural protegida",
            uni.lingua_em_uso("pt", "pt", "en"), "natural")
    confere("remover: destino protegido",
            uni.lingua_em_uso("ru", "pt", "ru"), "destino")
    confere("remover: lingua livre sem aviso",
            uni.lingua_em_uso("es", "pt", "en"), None)
    confere("remover: textos nas 8 linguas",
            all(uni.texto(c, "linguas_instaladas")
                and uni.texto(c, "confirmar_remover_lingua",
                              lingua="X", tamanho="1 MB")
                and uni.texto(c, "em_uso_natural")
                for c in uni.CODIGOS), True)
    # remover um sentido so: o outro fica
    _ger2 = launcher.Gerenciador(base=os.path.join(_dl2, "b"),
                                 modelos=_modelos2, plat="linux")
    confere("remover: um sentido libera o tamanho dele",
            _ger2.remover_modelo("en_ru") // 1024, 190)
    confere("remover: outro sentido ficou",
            [m["par"] for m in uni.modelos_instalados(_modelos2)
             if m["lingua"] == "ru"], ["ru_en"])
    # remover a lingua inteira: some do disco e da lista
    confere("remover: lingua inteira libera o resto",
            _ger2.remover_lingua("ru") // 1024, 150)
    confere("remover: lingua saiu da lista",
            [g["lingua"] for g in _ger2.linguas_instaladas()],
            ["pt", "es"])
    confere("remover: total caiu na hora",
            _ger2.total_modelos_bytes() // 1024, 439)
    confere("remover: pasta apagada de verdade",
            os.path.exists(os.path.join(
                _modelos2, "translate-ru_en-1_9")), False)
    confere("remover: quem usa ficou intacto",
            sorted(m["par"]
                   for m in uni.modelos_instalados(_modelos2)),
            ["en_pt", "es_en", "pt_en"])
    # reuso depois de remover: volta a faltar, entao o
    # download sob demanda baixa de novo
    confere("remover: reusar pede download de novo",
            ("ru_en", 156) in _ger2.modelos_base("pt", "ru"),
            True)
    confere("remover: remover de novo nao quebra",
            _ger2.remover_lingua("ru"), 0)
    confere("remover: tamanho legivel",
            uni.formatar_tamanho(340 * 1024 * 1024), "340 MB")



# --- troca de lingua sem resto da anterior (teste real
# do Douglas 19/12: Bereich/Auswahl/Gestoppt ficavam) ---
class _WidgetFalso:
    def __init__(self, texto=""):
        self.texto = texto
    def config(self, text=None, **kw):
        if text is not None:
            self.texto = text
class _VarFalsa:
    def __init__(self, valor=""):
        self.valor = valor
    def set(self, valor):
        self.valor = valor
    def get(self):
        return self.valor
class _MenuFalso:
    def __init__(self):
        self.itens = []
    def delete(self, *a):
        self.itens = []
    def add_command(self, label=None, command=None):
        self.itens.append(label)
class _BotaoMenuFalso:
    def __init__(self):
        self.menu = _MenuFalso()
    def __getitem__(self, chave):
        return self.menu
class _RootFalso:
    def __init__(self):
        self.titulo = ""
    def title(self, texto):
        self.titulo = texto

_app = t.TradutorApp.__new__(t.TradutorApp)
_app.root = _RootFalso()
_app.natural = "de"          # abre em alemao, como no print
_app.destino = "en"
_app.rodando = False
_app._status_chave = "parado"
_app._status_cor = None
_app._gravando_voz = None
_app.modo_janela = "Tela cheia"
_app.modo_var = _VarFalsa("Vollbild")
_app._menu_modo = _BotaoMenuFalso()
_app.natural_var = _VarFalsa("🇩🇪 Deutsch")
_app._tecla_escolha = "Automatico"
_app.tecla_var = _VarFalsa("Automatisch")
_app._menu_tecla = _BotaoMenuFalso()
_nomes_widgets = (
    "_subtitulo", "_btn_detectar", "_btn_area", "_btn_selecao",
    "_btn_limpar", "_btn_fechar", "_rotulo_janela",
    "_dica_janela", "_rotulo_traducoes", "_rotulo_responder",
    "_rotulo_minha", "_rotulo_destino", "_rotulo_chat",
    "_btn_enviar", "btn_voz", "_btn_overlay", "_btn_salvar",
    "_btn_notas", "_btn_historico", "_rotulo_notas",
    "_btn_copiar_nota", "_btn_enviar_nota",
    "_btn_excluir_nota", "_btn_excluir_todas",
    "btn_iniciar", "status")
for _nome in _nomes_widgets:
    setattr(_app, _nome, _WidgetFalso("Bereich"))
_app.status.texto = "\u25cf Gestoppt"
_app._botoes_frases = [_WidgetFalso() for _ in range(8)]
_app._botoes_overlay = {
    "transparencia": _WidgetFalso("Transparenz"),
    "solido": _WidgetFalso("Deckend"),
    "limpar": _WidgetFalso("Leeren"),
    "copiar_historico": _WidgetFalso("Verlauf kopieren")}
# troca para portugues, como ele fez na caixa Minha lingua
_app.natural = "pt"
_app._aplicar_idioma_interface()
_textos_tela = [_app.root.titulo, _app.modo_var.get(),
                _app.tecla_var.get()] + [
    getattr(_app, _n).texto for _n in _nomes_widgets] + [
    _b.texto for _b in _app._botoes_frases] + [
    _b.texto for _b in _app._botoes_overlay.values()] + \
    _app._menu_modo.menu.itens + _app._menu_tecla.menu.itens
confere("troca lingua: Area e Selecao em portugues",
        (_app._btn_area.texto, _app._btn_selecao.texto),
        ("Área", "Seleção"))
confere("troca lingua: selo Parado em portugues",
        _app.status.texto, "\u25cf Parado")
confere("troca lingua: nenhum resto do alemao",
        [x for x in _textos_tela
         if x in ("Bereich", "Auswahl", "Gestoppt", "Vollbild",
                  "Automatisch", "Transparenz", "Deckend",
                  "Leeren", "Verlauf kopieren")], [])
confere("troca lingua: caixinha Minha lingua acompanha",
        _app.natural_var.get(), "🇧🇷 Português")
confere("troca lingua: modo e tecla traduzidos",
        (_app.modo_var.get(), _app.tecla_var.get()),
        ("Tela cheia", "Automático"))
confere("troca lingua: chaves novas nas 8 linguas",
        all(all(k in uni.TEXTOS[c] for k in
                ("dica_tela_cheia", "modo_tela_cheia",
                 "automatico", "notas_titulo", "area_salva",
                 "offline_pronta", "parar_enviar"))
            for c in uni.CODIGOS), True)
confere("troca lingua: log inicial com acentos",
        uni.texto("pt", "area_salva", geometria="1x2+3+4")
        + " " + uni.texto("pt", "offline_pronta"),
        "Área salva: 1x2+3+4 Tradução OFFLINE pronta. "
        "Outras línguas baixam na primeira vez que "
        "aparecerem.")


print()
if FALHAS:
    print(f"{len(FALHAS)} teste(s) FALHARAM: {', '.join(FALHAS)}")
    sys.exit(1)
print("Todos os testes passaram.")
