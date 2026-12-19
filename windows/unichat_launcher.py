#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Launcher unico do UniChat (Linux e Windows).

A pessoa baixa UM arquivo, abre, escolhe a lingua dela e
faz tudo por aqui: instalar, atualizar, voltar versao,
desinstalar e abrir o UniChat. Nada de extrair zip, copiar
por cima ou clicar em instalador separado.

Como funciona por dentro (pagina tecnica tem o detalhe):
- O launcher pergunta ao GitHub qual e a release mais nova
  de DouglasSVieira/UniChat e baixa o pacote do sistema
  (unichat-app-linux.zip / unichat-app-windows.zip).
- Cada versao fica na sua pasta; a anterior fica guardada
  para o botao "Voltar versao". Modelos, configuracao e
  historico ficam fora das pastas de versao, entao atualizar
  ou voltar nao apaga nada da pessoa.
- Os modelos offline da lingua escolhida baixam uma vez,
  com o tamanho avisado na tela. Outras linguas so baixam
  se a pessoa usar, dentro do proprio UniChat.

UniChat (c) cavalhero6(Doug) - Douglas S. Vieira
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

import unichat_universal as uni

REPO = "DouglasSVieira/UniChat"
URL_RELEASES = f"https://api.github.com/repos/{REPO}/releases"
# nome do pacote do app dentro da release, por sistema
ASSET_APP = {
    "linux": "unichat-app-linux.zip",
    "windows": "unichat-app-windows.zip",
}
# modelos Argos: par -> (versao, MB aprox.) - igual ao app
MODELOS_ARGOS = {
    "en_pt": ("1_9", 81), "pt_en": ("1_9", 80),
    "es_en": ("1_9", 285), "en_es": ("1_0", 88),
    "fr_en": ("1_9", 67), "en_fr": ("1_9", 65),
    "de_en": ("1_3", 151), "en_de": ("1_3", 151),
    "it_en": ("1_0", 87), "en_it": ("1_0", 88),
    "ru_en": ("1_9", 156), "en_ru": ("1_9", 196),
    "zh_en": ("1_9", 74), "en_zh": ("1_9", 71),
}


def sistema():
    return "windows" if sys.platform.startswith("win") else "linux"


def pasta_base():
    """Onde o launcher guarda versoes instaladas."""
    if sistema() == "windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "UniChat")
    return os.path.expanduser("~/.local/share/unichat")


def pasta_modelos():
    """Mesma pasta que o app usa para os modelos offline."""
    if sistema() == "windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "UniChat", "packages")
    return os.path.expanduser(
        "~/.local/share/argos-translate/packages")


def _baixar(url, destino):
    req = urllib.request.Request(
        url, headers={"User-Agent": "UniChat-Launcher/1.2",
                      "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=300) as resp, \
            open(destino, "wb") as f:
        shutil.copyfileobj(resp, f)


def _ler_json_url(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "UniChat-Launcher/1.2",
                      "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


class Gerenciador:
    """Instalar / atualizar / voltar / desinstalar / abrir.

    baixar/ler_json sao injetaveis para teste sem internet:
    a simulacao do usuario leigo usa um zip local.
    """

    def __init__(self, base=None, modelos=None, config=None,
                 baixar=None, ler_json=None, plat=None):
        self.base = base or pasta_base()
        self.modelos = modelos or pasta_modelos()
        self.config = config  # caminho do unichat_config.json
        self.baixar = baixar or _baixar
        self.ler_json = ler_json or _ler_json_url
        self.plat = plat or sistema()

    # ---------- estado ----------
    def _estado_arquivo(self):
        return os.path.join(self.base, "estado.json")

    def estado(self):
        try:
            with open(self._estado_arquivo(), encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}

    def _salvar_estado(self, estado):
        os.makedirs(self.base, exist_ok=True)
        with open(self._estado_arquivo(), "w", encoding="utf-8") as f:
            json.dump(estado, f, ensure_ascii=False, indent=2)

    def versao_atual(self):
        return self.estado().get("atual")

    def versao_anterior(self):
        return self.estado().get("anterior")

    def pasta_versao(self, versao):
        return os.path.join(self.base, "versoes", versao)

    def executavel(self, versao=None):
        versao = versao or self.versao_atual()
        if not versao:
            return ""
        pasta = self.pasta_versao(versao)
        nomes = (["UniChat.exe"] if self.plat == "windows"
                 else ["UniChat", "unichat"])
        for nome in nomes:
            caminho = os.path.join(pasta, nome)
            if os.path.exists(caminho):
                return caminho
        # pacote de desenvolvimento: roda o script direto
        script = os.path.join(pasta, "tradutor_chat.py")
        return script if os.path.exists(script) else ""

    def instalado(self):
        return bool(self.executavel())

    # ---------- release mais nova ----------
    def release_mais_nova(self):
        """(versao, url, tamanho_bytes) da release mais nova
        que tenha o pacote deste sistema. Pre-release conta:
        o beta do Windows e assim que a comunidade testa."""
        releases = self.ler_json(URL_RELEASES + "?per_page=20")
        asset = ASSET_APP[self.plat]
        for release in releases or []:
            if release.get("draft"):
                continue
            for item in release.get("assets") or []:
                if item.get("name") == asset:
                    return (release.get("tag_name") or "nova",
                            item.get("browser_download_url") or "",
                            int(item.get("size") or 0))
        raise RuntimeError("nenhuma release com pacote "
                           f"{asset} encontrada")

    # ---------- instalar / atualizar ----------
    def instalar(self, versao=None, url=None, avisar=None):
        """Baixa e instala (ou atualiza). A versao que estava
        em uso vira a anterior, para poder voltar."""
        if not versao or not url:
            versao, url, _tam = self.release_mais_nova()
        destino = self.pasta_versao(versao)
        if avisar:
            avisar(versao)
        with tempfile.TemporaryDirectory() as tmp:
            zip_path = os.path.join(tmp, "app.zip")
            self.baixar(url, zip_path)
            extraido = os.path.join(tmp, "app")
            os.makedirs(extraido)
            with zipfile.ZipFile(zip_path) as z:
                self._extrair_seguro(z, extraido)
            # pacote pode vir com uma pasta raiz unica
            raiz = extraido
            itens = os.listdir(extraido)
            if len(itens) == 1 and os.path.isdir(
                    os.path.join(extraido, itens[0])):
                raiz = os.path.join(extraido, itens[0])
            if os.path.isdir(destino):
                shutil.rmtree(destino)
            os.makedirs(os.path.dirname(destino), exist_ok=True)
            shutil.copytree(raiz, destino)
        exe = self.executavel(versao)
        if exe and not exe.endswith(".py"):
            try:
                os.chmod(exe, 0o755)
            except Exception:
                pass
        estado = self.estado()
        anterior = estado.get("atual")
        if anterior == versao:
            anterior = estado.get("anterior")
        self._salvar_estado({"atual": versao,
                             "anterior": anterior})
        # limpa versoes velhas alem da atual + anterior
        manter = {versao, anterior}
        pasta_versoes = os.path.join(self.base, "versoes")
        if os.path.isdir(pasta_versoes):
            for nome in os.listdir(pasta_versoes):
                if nome not in manter:
                    shutil.rmtree(os.path.join(pasta_versoes, nome),
                                  ignore_errors=True)
        return versao

    @staticmethod
    def _extrair_seguro(z, destino):
        destino_abs = os.path.abspath(destino)
        for info in z.infolist():
            alvo = os.path.abspath(os.path.join(destino, info.filename))
            if not alvo.startswith(destino_abs + os.sep) \
                    and alvo != destino_abs:
                raise RuntimeError(f"arquivo fora do pacote: "
                                   f"{info.filename}")
        z.extractall(destino)

    def voltar_versao(self):
        """Troca atual <-> anterior. Devolve a versao nova
        em uso, ou None se nao houver anterior guardada."""
        estado = self.estado()
        anterior = estado.get("anterior")
        if not anterior or not os.path.isdir(
                self.pasta_versao(anterior)):
            return None
        self._salvar_estado({"atual": anterior,
                             "anterior": estado.get("atual")})
        return anterior

    def desinstalar(self, remover_dados=False):
        """Remove as versoes. Modelos/config/historico so
        saem se a pessoa confirmar (remover_dados=True)."""
        shutil.rmtree(os.path.join(self.base, "versoes"),
                      ignore_errors=True)
        try:
            os.remove(self._estado_arquivo())
        except Exception:
            pass
        if remover_dados:
            shutil.rmtree(self.modelos, ignore_errors=True)
            shutil.rmtree(self.base, ignore_errors=True)
            config = self.config or uni.arquivo_config()
            for caminho in (config,
                            os.path.join(os.path.dirname(config),
                                         "unichat_historico.json"),
                            os.path.join(os.path.dirname(config),
                                         "unichat_notas.json"),
                            os.path.join(os.path.dirname(config),
                                         "unichat_visual.json")):
                try:
                    os.remove(caminho)
                except Exception:
                    pass
        return True

    def abrir(self):
        exe = self.executavel()
        if not exe:
            raise RuntimeError("UniChat nao instalado")
        cmd = [sys.executable, exe] if exe.endswith(".py") else [exe]
        return subprocess.Popen(cmd, cwd=os.path.dirname(exe))

    # ---------- modelos da lingua da pessoa ----------
    def modelos_base(self, natural, destino=None):
        """[(par, mb)] que faltam para a lingua escolhida."""
        faltando = []
        for origem, alvo in uni.pares_modelo_base(natural, destino):
            par = f"{origem}_{alvo}"
            if par not in MODELOS_ARGOS:
                continue
            import glob
            achou = glob.glob(os.path.join(
                self.modelos, f"translate-{par}*", "model",
                "model.bin"))
            if not achou:
                faltando.append((par, MODELOS_ARGOS[par][1]))
        return faltando

    def tamanho_modelos_mb(self, natural, destino=None):
        return sum(mb for _par, mb in
                   self.modelos_base(natural, destino))

    def baixar_modelos(self, natural, destino=None, avisar=None):
        """Baixa so os modelos da lingua usada, uma vez."""
        os.makedirs(self.modelos, exist_ok=True)
        for par, mb in self.modelos_base(natural, destino):
            versao = MODELOS_ARGOS[par][0]
            if avisar:
                avisar(par, mb)
            with tempfile.TemporaryDirectory() as tmp:
                arq = os.path.join(tmp, "modelo.argosmodel")
                self.baixar(
                    f"https://argos-net.com/v1/translate-{par}"
                    f"-{versao}.argosmodel", arq)
                with zipfile.ZipFile(arq) as z:
                    self._extrair_seguro(z, self.modelos)
        return True

    # ---------- linguas instaladas: listar/remover ----------
    def linguas_instaladas(self):
        return uni.linguas_instaladas(self.modelos)

    def total_modelos_bytes(self):
        return uni.total_modelos_bytes(self.modelos)

    def remover_lingua(self, lingua):
        """Apaga os modelos da lingua; baixa de novo se usar."""
        return uni.remover_lingua(self.modelos, lingua)

    def remover_modelo(self, par):
        """Apaga um sentido (ex.: ru_en)."""
        return uni.remover_modelo(self.modelos, par)


def tamanho_legivel(nbytes):
    if not nbytes:
        return "?"
    if nbytes >= 1024 * 1024:
        return f"{nbytes / 1024 / 1024:.0f} MB"
    return f"{max(1, nbytes // 1024)} KB"


# ---------- interface simples ----------
def escolher_lingua(root, ao_escolher):
    """Primeira abertura: bandeira + nome na propria lingua."""
    import tkinter as tk
    from tkinter import ttk
    janela = tk.Toplevel(root)
    janela.title("UniChat")
    janela.configure(bg="#12101d")
    janela.resizable(False, False)
    tk.Label(janela, text="UniChat", bg="#12101d", fg="#f3ead8",
             font=("DejaVu Sans", 20, "bold")).pack(pady=(16, 2))
    tk.Label(janela,
             text="🌍  " + " / ".join(
                 uni.texto(c, "escolha_lingua").split("?")[0]
                 for c in ("pt", "en", "de")),
             bg="#12101d", fg="#a79fc4",
             font=("DejaVu Sans", 10)).pack(padx=20)
    grade = tk.Frame(janela, bg="#12101d")
    grade.pack(padx=20, pady=14)
    for i, codigo in enumerate(uni.CODIGOS):
        bandeira, nome, pais = uni.IDIOMAS[codigo]
        botao = ttk.Button(
            grade, text=f"{bandeira}  {nome}\n{pais}", width=24,
            command=lambda c=codigo: (janela.destroy(),
                                      ao_escolher(c)))
        botao.grid(row=i // 2, column=i % 2, padx=5, pady=5)
    tk.Label(janela, text=uni.texto("en", "creditos"),
             bg="#12101d", fg="#a79fc4",
             font=("DejaVu Sans", 8, "italic")).pack(pady=(0, 14))
    janela.grab_set()
    return janela



def janela_linguas(root, ger, natural, destino, t, ao_mudar=None):
    """Linguas baixadas, tamanho de cada uma e botao de
    remover por lingua e por sentido. Linguagem simples:
    quem baixou varias e so usa uma libera o espaco."""
    import tkinter as tk
    from tkinter import messagebox, ttk
    janela = tk.Toplevel(root)
    janela.title(t("linguas_instaladas"))
    janela.configure(bg="#12101d")
    janela.minsize(440, 300)
    corpo = tk.Frame(janela, bg="#12101d")
    corpo.pack(fill="both", expand=True, padx=16, pady=12)

    def confirmar(texto, em_uso):
        aviso = texto
        if em_uso == "natural":
            aviso += "\n\n" + t("em_uso_natural")
        elif em_uso == "destino":
            aviso += "\n\n" + t("em_uso_destino")
        aviso += "\n\n" + t("fechar_app_aviso")
        return messagebox.askyesno(t("linguas_instaladas"), aviso,
                                   parent=janela)

    def remover(lingua=None, modelo=None):
        try:
            if modelo:
                liberado = ger.remover_modelo(modelo["par"])
                nome = uni.nome_menu(modelo["lingua"])
            else:
                liberado = ger.remover_lingua(lingua)
                nome = uni.nome_menu(lingua)
        except Exception as e:
            messagebox.showerror("UniChat", t("erro", erro=e),
                                 parent=janela)
            return
        messagebox.showinfo(
            "UniChat",
            t("removido", lingua=nome,
              tamanho=uni.formatar_tamanho(liberado)),
            parent=janela)
        montar()
        if ao_mudar:
            ao_mudar()

    def montar():
        for filho in corpo.winfo_children():
            filho.destroy()
        grupos = ger.linguas_instaladas()
        tk.Label(corpo, text=t("linguas_instaladas"),
                 bg="#12101d", fg="#f3ead8",
                 font=("DejaVu Sans", 15, "bold")).pack(anchor="w")
        tk.Label(
            corpo,
            text=t("total_ocupado",
                   tamanho=uni.formatar_tamanho(
                       ger.total_modelos_bytes())),
            bg="#12101d", fg="#a79fc4",
            font=("DejaVu Sans", 11)).pack(anchor="w", pady=(2, 10))
        if not grupos:
            tk.Label(corpo, text=t("nenhuma_lingua"), bg="#12101d",
                     fg="#f3ead8",
                     font=("DejaVu Sans", 11)).pack(anchor="w")
            return
        for grupo in grupos:
            lingua = grupo["lingua"]
            em_uso = uni.lingua_em_uso(lingua, natural, destino)
            linha = tk.Frame(corpo, bg="#1b1830")
            linha.pack(fill="x", pady=4)
            tk.Label(
                linha,
                text=f"{uni.nome_menu(lingua)}  ·  "
                     f"{uni.formatar_tamanho(grupo['bytes'])}",
                bg="#1b1830", fg="#f3ead8",
                font=("DejaVu Sans", 12, "bold")).pack(
                    side="left", padx=10, pady=8)
            ttk.Button(
                linha, text=t("remover"), width=12,
                command=lambda g=grupo, u=em_uso: confirmar(
                    t("confirmar_remover_lingua",
                      lingua=uni.nome_menu(g["lingua"]),
                      tamanho=uni.formatar_tamanho(g["bytes"])),
                    u) and remover(lingua=g["lingua"])).pack(
                        side="right", padx=8, pady=6)
            for modelo in grupo["modelos"]:
                sub = tk.Frame(corpo, bg="#12101d")
                sub.pack(fill="x", padx=(18, 0))
                rotulo = (f"{uni.IDIOMAS[modelo['origem']][1]} → "
                          f"{uni.IDIOMAS[modelo['destino']][1]}  ·  "
                          f"{uni.formatar_tamanho(modelo['bytes'])}")
                tk.Label(sub, text=rotulo, bg="#12101d",
                         fg="#a79fc4",
                         font=("DejaVu Sans", 10)).pack(side="left")
                ttk.Button(
                    sub, text=t("remover"), width=12,
                    command=lambda m=modelo, u=em_uso: confirmar(
                        t("confirmar_remover_modelo",
                          modelo=(f"{uni.IDIOMAS[m['origem']][1]} → "
                                  f"{uni.IDIOMAS[m['destino']][1]}"),
                          tamanho=uni.formatar_tamanho(m["bytes"])),
                        u) and remover(modelo=m)).pack(
                            side="right", padx=8, pady=2)
    montar()
    return janela


def main():
    import threading
    import tkinter as tk
    from tkinter import messagebox, ttk

    ger = Gerenciador()
    config = uni.carregar_config()
    root = tk.Tk()
    root.title("UniChat")
    root.configure(bg="#12101d")
    root.minsize(420, 430)
    estilo = ttk.Style(root)
    try:
        estilo.theme_use("clam")
    except Exception:
        pass
    estilo.configure("TButton", padding=(10, 8),
                     font=("DejaVu Sans", 11))
    estilo.configure("Accent.TButton", padding=(10, 10),
                     font=("DejaVu Sans", 12, "bold"))

    estado = {"natural": config.get("natural"),
              "destino": config.get("destino")}

    titulo = tk.Label(root, text="⚔ UniChat", bg="#12101d",
                      fg="#f3ead8", font=("DejaVu Sans", 22, "bold"))
    titulo.pack(pady=(18, 2))
    subtitulo = tk.Label(root, text="", bg="#12101d", fg="#a79fc4",
                         font=("DejaVu Sans", 10, "italic"))
    subtitulo.pack()
    info = tk.Label(root, text="", bg="#12101d", fg="#f3ead8",
                    font=("DejaVu Sans", 11), wraplength=380,
                    justify="center")
    info.pack(padx=20, pady=12)
    botoes = {}

    def t(chave, **kw):
        return uni.texto(estado["natural"] or "en", chave, **kw)

    def atualizar_tela():
        natural = estado["natural"] or "en"
        subtitulo.config(text=t("subtitulo"))
        if ger.instalado():
            texto_info = t("instalado", versao=ger.versao_atual())
        else:
            texto_info = t("nao_instalado")
        mb = ger.tamanho_modelos_mb(natural, estado["destino"])
        if mb:
            texto_info += "\n" + t("modelos", mb=mb)
        total = ger.total_modelos_bytes()
        if total:
            texto_info += "\n" + t(
                "total_ocupado",
                tamanho=uni.formatar_tamanho(total))
        info.config(text=texto_info)
        botoes["instalar"].config(
            text=t("atualizar") if ger.instalado() else t("instalar"))
        botoes["abrir"].config(text=t("abrir"),
                               state="normal" if ger.instalado()
                               else "disabled")
        botoes["voltar"].config(
            text=t("voltar"),
            state="normal" if ger.versao_anterior() else "disabled")
        botoes["linguas"].config(text=t("linguas_instaladas"))
        botoes["desinstalar"].config(
            text=t("desinstalar"),
            state="normal" if ger.instalado() else "disabled")

    def em_thread(funcao):
        def rodar():
            try:
                funcao()
            except Exception as e:
                root.after(0, lambda e=e: messagebox.showerror(
                    "UniChat", t("erro", erro=e)))
            root.after(0, atualizar_tela)
        threading.Thread(target=rodar, daemon=True).start()

    def instalar():
        def trabalho():
            versao, url, tam = ger.release_mais_nova()
            root.after(0, lambda: info.config(
                text=t("baixando", nome=f"UniChat {versao}",
                       tamanho=tamanho_legivel(tam))))
            ger.instalar(versao, url)
            ger.baixar_modelos(
                estado["natural"], estado["destino"],
                avisar=lambda par, mb: root.after(
                    0, lambda: info.config(
                        text=t("baixando", nome=par,
                               tamanho=f"{mb} MB"))))
            root.after(0, lambda: messagebox.showinfo(
                "UniChat", t("pronto")))
        em_thread(trabalho)

    def voltar():
        versao = ger.voltar_versao()
        if versao:
            messagebox.showinfo("UniChat", t("voltou", versao=versao))
        else:
            messagebox.showinfo("UniChat", t("sem_versao_anterior"))
        atualizar_tela()

    def desinstalar():
        if not messagebox.askyesno(
                "UniChat", t("confirmar_desinstalar")):
            return
        remover = messagebox.askyesno(
            "UniChat", t("remover_dados"))
        ger.desinstalar(remover_dados=remover)
        messagebox.showinfo("UniChat", t("desinstalado"))
        atualizar_tela()

    def trocar_lingua(codigo):
        estado["natural"] = codigo
        if not estado["destino"]:
            estado["destino"] = uni.destino_padrao(codigo)
        uni.salvar_config(codigo, estado["destino"])
        atualizar_tela()

    # lingua da pessoa, trocavel a qualquer hora
    linha_lingua = tk.Frame(root, bg="#12101d")
    linha_lingua.pack(pady=6)
    rotulo_lingua = tk.Label(linha_lingua, text="", bg="#12101d",
                             fg="#f3ead8", font=("DejaVu Sans", 11))
    rotulo_lingua.pack(side="left", padx=6)
    var_lingua = tk.StringVar(
        value=uni.nome_menu(estado["natural"] or "en"))
    menu = ttk.OptionMenu(
        linha_lingua, var_lingua, var_lingua.get(),
        *[uni.nome_menu(c) for c in uni.CODIGOS],
        command=lambda nome: trocar_lingua(uni.codigo_do_menu(nome)))
    menu.pack(side="left")

    for chave, comando, destaque in (
            ("instalar", instalar, True),
            ("abrir", lambda: ger.abrir(), True),
            ("voltar", voltar, False),
            ("linguas", lambda: janela_linguas(
                root, ger, estado["natural"], estado["destino"],
                t, atualizar_tela), False),
            ("desinstalar", desinstalar, False)):
        botao = ttk.Button(
            root, text=chave, width=30, command=comando,
            style="Accent.TButton" if destaque else "TButton")
        botao.pack(pady=5)
        botoes[chave] = botao

    tk.Label(root, text=uni.texto("en", "creditos"), bg="#12101d",
             fg="#a79fc4", font=("DejaVu Sans", 8, "italic")
             ).pack(side="bottom", pady=12)

    def depois_da_escolha(codigo):
        var_lingua.set(uni.nome_menu(codigo))
        trocar_lingua(codigo)
        rotulo_lingua.config(text=t("minha_lingua"))

    if not estado["natural"]:
        root.after(100, lambda: escolher_lingua(
            root, depois_da_escolha))
    else:
        rotulo_lingua.config(text=t("minha_lingua"))
    atualizar_tela()
    root.mainloop()


if __name__ == "__main__":
    main()
