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
confere("janela: versao v1.0", t.VERSAO, "v1.0")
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

print()
if FALHAS:
    print(f"{len(FALHAS)} teste(s) FALHARAM: {', '.join(FALHAS)}")
    sys.exit(1)
print("Todos os testes passaram.")
