#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""UniChat universal: lingua natural, textos da interface e
configuracao compartilhada entre app e launcher.

O UniChat nao e so para brasileiros falarem com estrangeiros:
quem joga escolhe a sua lingua natural uma vez e, a partir
dai, le o chat traduzido para ela e responde nela, com o
programa traduzindo para a lingua de destino escolhida.

UniChat (c) cavalhero6(Doug) - Douglas S. Vieira
"""
import json
import os
import sys

# codigo -> (bandeira, nome na propria lingua, pais/exemplo)
IDIOMAS = {
    "pt": ("🇧🇷", "Português", "Brasil"),
    "en": ("🇬🇧", "English", "United Kingdom / USA"),
    "es": ("🇪🇸", "Español", "España"),
    "fr": ("🇫🇷", "Français", "France"),
    "de": ("🇩🇪", "Deutsch", "Deutschland"),
    "it": ("🇮🇹", "Italiano", "Italia"),
    "ru": ("🇷🇺", "Русский", "Россия"),
    "zh": ("🇨🇳", "中文", "中国"),
}
CODIGOS = tuple(IDIOMAS)
# nome exibido nos menus -> codigo (nome sempre na lingua dele)
NOMES_MENU = {f"{b} {n}": c for c, (b, n, _p) in IDIOMAS.items()}


def nome_menu(codigo):
    bandeira, nome, _pais = IDIOMAS.get(codigo, IDIOMAS["en"])
    return f"{bandeira} {nome}"


def codigo_do_menu(nome):
    return NOMES_MENU.get(nome, "en")


def destino_padrao(natural):
    """Quem fala ingles costuma responder em portugues no
    servidor do Douglas; os demais respondem em ingles."""
    return "pt" if natural == "en" else "en"


# Textos principais da interface nas 8 linguas. Textos
# secundarios antigos (avisos longos do log, notas) podem
# continuar em portugues nesta versao; o caminho principal
# do usuario leigo esta traduzido.
TEXTOS = {
    "pt": {
        "subtitulo": "tradutor de chat de jogos",
        "escolha_lingua": "De onde você é? Escolha a sua língua",
        "escolha_ajuda": "O chat será traduzido para a sua língua. Você pode trocar depois.",
        "continuar": "Continuar", "detectar": "Detectar",
        "area": "Área", "selecao": "Seleção", "limpar": "Limpar",
        "iniciar": "▶ Iniciar", "parar": "■ Parar",
        "fechar": "Fechar", "janela": "Janela:",
        "traducoes": "⚔  TRADUÇÕES",
        "responder": "Responder na sua língua (traduz para a língua abaixo):",
        "minha_lingua": "Minha língua:", "enviar_para": "Enviar para:",
        "chat": "Chat:", "enviar": "Enviar",
        "voz": "Falar (gravar)", "overlay": "Overlay",
        "salvar_frase": "Salvar frase", "notas": "Notas",
        "historico": "Histórico", "parado": "Parado",
        "traduzindo": "Traduzindo...", "aguardando": "Aguardando chat...",
        "voce": "Você", "falha_envio": "Falha ao traduzir sua mensagem.",
        "launcher_titulo": "UniChat — baixar, instalar e usar",
        "instalar": "Instalar", "atualizar": "Atualizar",
        "abrir": "Abrir o UniChat", "voltar": "Voltar versão",
        "desinstalar": "Desinstalar",
        "nao_instalado": "UniChat ainda não está instalado.",
        "instalado": "UniChat instalado: {versao}",
        "pronto": "Pronto!", "erro": "Algo deu errado: {erro}",
        "confirmar_desinstalar": "Remover o UniChat deste computador?",
        "remover_dados": "Remover também modelos, configurações e histórico?",
        "sim": "Sim", "nao": "Não",
        "baixando": "Baixando {nome} ({tamanho})...",
        "modelos": "Modelos da sua língua: cerca de {mb} MB, uma vez só. Outras línguas só baixam se você usar.",
        "sem_versao_anterior": "Não há versão anterior guardada.",
        "voltou": "Voltou para a versão {versao}.",
        "desinstalado": "UniChat removido.",
        "linguas_instaladas": "Línguas instaladas",
        "remover": "Remover",
        "total_ocupado": "Total ocupado pelas línguas: {tamanho}",
        "nenhuma_lingua": "Nenhuma língua baixada ainda.",
        "confirmar_remover_lingua": "Remover {lingua} e liberar {tamanho}? Se você usar essa língua de novo, ela baixa outra vez.",
        "confirmar_remover_modelo": "Remover {modelo} e liberar {tamanho}? Se você usar de novo, baixa outra vez.",
        "em_uso_natural": "Essa é a sua língua atual. Se remover, ela será baixada de novo quando você usar o UniChat.",
        "em_uso_destino": "Essa é a língua para a qual você está enviando. Se remover, ela será baixada de novo quando você usar.",
        "fechar_app_aviso": "Se o UniChat estiver aberto, feche ele antes de remover.",
        "removido": "{lingua} removido. Liberou {tamanho}.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "en": {
        "subtitulo": "game chat translator",
        "escolha_lingua": "Where are you from? Choose your language",
        "escolha_ajuda": "Chat will be translated into your language. You can change it later.",
        "continuar": "Continue", "detectar": "Detect",
        "area": "Area", "selecao": "Selection", "limpar": "Clear",
        "iniciar": "▶ Start", "parar": "■ Stop",
        "fechar": "Close", "janela": "Window:",
        "traducoes": "⚔  TRANSLATIONS",
        "responder": "Reply in your language (translated into the language below):",
        "minha_lingua": "My language:", "enviar_para": "Send to:",
        "chat": "Chat:", "enviar": "Send",
        "voz": "Speak (record)", "overlay": "Overlay",
        "salvar_frase": "Save phrase", "notas": "Notes",
        "historico": "History", "parado": "Stopped",
        "traduzindo": "Translating...", "aguardando": "Waiting for chat...",
        "voce": "You", "falha_envio": "Could not translate your message.",
        "launcher_titulo": "UniChat — download, install and play",
        "instalar": "Install", "atualizar": "Update",
        "abrir": "Open UniChat", "voltar": "Go back a version",
        "desinstalar": "Uninstall",
        "nao_instalado": "UniChat is not installed yet.",
        "instalado": "UniChat installed: {versao}",
        "pronto": "Done!", "erro": "Something went wrong: {erro}",
        "confirmar_desinstalar": "Remove UniChat from this computer?",
        "remover_dados": "Also remove models, settings and history?",
        "sim": "Yes", "nao": "No",
        "baixando": "Downloading {nome} ({tamanho})...",
        "modelos": "Models for your language: about {mb} MB, once only. Other languages download only if you use them.",
        "sem_versao_anterior": "There is no previous version saved.",
        "voltou": "Went back to version {versao}.",
        "desinstalado": "UniChat removed.",
        "linguas_instaladas": "Installed languages",
        "remover": "Remove",
        "total_ocupado": "Total used by languages: {tamanho}",
        "nenhuma_lingua": "No language downloaded yet.",
        "confirmar_remover_lingua": "Remove {lingua} and free {tamanho}? If you use this language again, it will download again.",
        "confirmar_remover_modelo": "Remove {modelo} and free {tamanho}? If you use it again, it will download again.",
        "em_uso_natural": "This is your current language. If you remove it, it will download again when you use UniChat.",
        "em_uso_destino": "This is the language you are sending to. If you remove it, it will download again when you use it.",
        "fechar_app_aviso": "If UniChat is open, close it before removing.",
        "removido": "{lingua} removed. Freed {tamanho}.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "es": {
        "subtitulo": "traductor de chat de juegos",
        "escolha_lingua": "¿De dónde eres? Elige tu idioma",
        "escolha_ajuda": "El chat se traducirá a tu idioma. Puedes cambiarlo después.",
        "continuar": "Continuar", "detectar": "Detectar",
        "area": "Área", "selecao": "Selección", "limpar": "Limpiar",
        "iniciar": "▶ Iniciar", "parar": "■ Detener",
        "fechar": "Cerrar", "janela": "Ventana:",
        "traducoes": "⚔  TRADUCCIONES",
        "responder": "Responde en tu idioma (se traduce al idioma de abajo):",
        "minha_lingua": "Mi idioma:", "enviar_para": "Enviar a:",
        "chat": "Chat:", "enviar": "Enviar",
        "voz": "Hablar (grabar)", "overlay": "Overlay",
        "salvar_frase": "Guardar frase", "notas": "Notas",
        "historico": "Historial", "parado": "Detenido",
        "traduzindo": "Traduciendo...", "aguardando": "Esperando el chat...",
        "voce": "Tú", "falha_envio": "No se pudo traducir tu mensaje.",
        "launcher_titulo": "UniChat — descargar, instalar y usar",
        "instalar": "Instalar", "atualizar": "Actualizar",
        "abrir": "Abrir UniChat", "voltar": "Volver de versión",
        "desinstalar": "Desinstalar",
        "nao_instalado": "UniChat aún no está instalado.",
        "instalado": "UniChat instalado: {versao}",
        "pronto": "¡Listo!", "erro": "Algo salió mal: {erro}",
        "confirmar_desinstalar": "¿Quitar UniChat de esta computadora?",
        "remover_dados": "¿Quitar también modelos, ajustes e historial?",
        "sim": "Sí", "nao": "No",
        "baixando": "Descargando {nome} ({tamanho})...",
        "modelos": "Modelos de tu idioma: unos {mb} MB, una sola vez. Otros idiomas solo se descargan si los usas.",
        "sem_versao_anterior": "No hay una versión anterior guardada.",
        "voltou": "Volviste a la versión {versao}.",
        "desinstalado": "UniChat eliminado.",
        "linguas_instaladas": "Idiomas instalados",
        "remover": "Quitar",
        "total_ocupado": "Total usado por los idiomas: {tamanho}",
        "nenhuma_lingua": "Ningún idioma descargado todavía.",
        "confirmar_remover_lingua": "¿Quitar {lingua} y liberar {tamanho}? Si usas este idioma otra vez, se descargará de nuevo.",
        "confirmar_remover_modelo": "¿Quitar {modelo} y liberar {tamanho}? Si lo usas otra vez, se descargará de nuevo.",
        "em_uso_natural": "Este es tu idioma actual. Si lo quitas, se descargará de nuevo cuando uses UniChat.",
        "em_uso_destino": "Este es el idioma al que estás enviando. Si lo quitas, se descargará de nuevo cuando lo uses.",
        "fechar_app_aviso": "Si UniChat está abierto, ciérralo antes de quitar.",
        "removido": "{lingua} eliminado. Liberó {tamanho}.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "fr": {
        "subtitulo": "traducteur de chat de jeux",
        "escolha_lingua": "D'où viens-tu ? Choisis ta langue",
        "escolha_ajuda": "Le chat sera traduit dans ta langue. Tu pourras changer plus tard.",
        "continuar": "Continuer", "detectar": "Détecter",
        "area": "Zone", "selecao": "Sélection", "limpar": "Effacer",
        "iniciar": "▶ Démarrer", "parar": "■ Arrêter",
        "fechar": "Fermer", "janela": "Fenêtre :",
        "traducoes": "⚔  TRADUCTIONS",
        "responder": "Réponds dans ta langue (traduit dans la langue ci-dessous) :",
        "minha_lingua": "Ma langue :", "enviar_para": "Envoyer en :",
        "chat": "Chat :", "enviar": "Envoyer",
        "voz": "Parler (enregistrer)", "overlay": "Overlay",
        "salvar_frase": "Garder la phrase", "notas": "Notes",
        "historico": "Historique", "parado": "Arrêté",
        "traduzindo": "Traduction...", "aguardando": "En attente du chat...",
        "voce": "Toi", "falha_envio": "Impossible de traduire ton message.",
        "launcher_titulo": "UniChat — télécharger, installer et utiliser",
        "instalar": "Installer", "atualizar": "Mettre à jour",
        "abrir": "Ouvrir UniChat", "voltar": "Version précédente",
        "desinstalar": "Désinstaller",
        "nao_instalado": "UniChat n'est pas encore installé.",
        "instalado": "UniChat installé : {versao}",
        "pronto": "Prêt !", "erro": "Quelque chose a échoué : {erro}",
        "confirmar_desinstalar": "Retirer UniChat de cet ordinateur ?",
        "remover_dados": "Retirer aussi les modèles, réglages et historique ?",
        "sim": "Oui", "nao": "Non",
        "baixando": "Téléchargement de {nome} ({tamanho})...",
        "modelos": "Modèles de ta langue : environ {mb} Mo, une seule fois. Les autres langues ne se téléchargent que si tu les utilises.",
        "sem_versao_anterior": "Aucune version précédente gardée.",
        "voltou": "Retour à la version {versao}.",
        "desinstalado": "UniChat supprimé.",
        "linguas_instaladas": "Langues installées",
        "remover": "Retirer",
        "total_ocupado": "Total utilisé par les langues : {tamanho}",
        "nenhuma_lingua": "Aucune langue téléchargée pour le moment.",
        "confirmar_remover_lingua": "Retirer {lingua} et libérer {tamanho} ? Si tu utilises cette langue à nouveau, elle se retéléchargera.",
        "confirmar_remover_modelo": "Retirer {modelo} et libérer {tamanho} ? Si tu l'utilises à nouveau, il se retéléchargera.",
        "em_uso_natural": "C'est ta langue actuelle. Si tu la retires, elle se retéléchargera quand tu utiliseras UniChat.",
        "em_uso_destino": "C'est la langue vers laquelle tu envoies. Si tu la retires, elle se retéléchargera quand tu l'utiliseras.",
        "fechar_app_aviso": "Si UniChat est ouvert, ferme-le avant de retirer.",
        "removido": "{lingua} retiré. {tamanho} libérés.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "de": {
        "subtitulo": "Spiel-Chat-Übersetzer",
        "escolha_lingua": "Woher kommst du? Wähle deine Sprache",
        "escolha_ajuda": "Der Chat wird in deine Sprache übersetzt. Du kannst sie später ändern.",
        "continuar": "Weiter", "detectar": "Erkennen",
        "area": "Bereich", "selecao": "Auswahl", "limpar": "Leeren",
        "iniciar": "▶ Start", "parar": "■ Stopp",
        "fechar": "Schließen", "janela": "Fenster:",
        "traducoes": "⚔  ÜBERSETZUNGEN",
        "responder": "Antworte in deiner Sprache (wird in die Sprache unten übersetzt):",
        "minha_lingua": "Meine Sprache:", "enviar_para": "Senden auf:",
        "chat": "Chat:", "enviar": "Senden",
        "voz": "Sprechen (aufnehmen)", "overlay": "Overlay",
        "salvar_frase": "Satz speichern", "notas": "Notizen",
        "historico": "Verlauf", "parado": "Gestoppt",
        "traduzindo": "Übersetze...", "aguardando": "Warte auf Chat...",
        "voce": "Du", "falha_envio": "Deine Nachricht konnte nicht übersetzt werden.",
        "launcher_titulo": "UniChat — herunterladen, installieren, spielen",
        "instalar": "Installieren", "atualizar": "Aktualisieren",
        "abrir": "UniChat öffnen", "voltar": "Version zurück",
        "desinstalar": "Deinstallieren",
        "nao_instalado": "UniChat ist noch nicht installiert.",
        "instalado": "UniChat installiert: {versao}",
        "pronto": "Fertig!", "erro": "Etwas ist schiefgelaufen: {erro}",
        "confirmar_desinstalar": "UniChat von diesem Computer entfernen?",
        "remover_dados": "Auch Modelle, Einstellungen und Verlauf entfernen?",
        "sim": "Ja", "nao": "Nein",
        "baixando": "Lade {nome} herunter ({tamanho})...",
        "modelos": "Modelle für deine Sprache: ca. {mb} MB, nur einmal. Andere Sprachen laden nur, wenn du sie nutzt.",
        "sem_versao_anterior": "Keine frühere Version gespeichert.",
        "voltou": "Zurück zur Version {versao}.",
        "desinstalado": "UniChat entfernt.",
        "linguas_instaladas": "Installierte Sprachen",
        "remover": "Entfernen",
        "total_ocupado": "Von Sprachen belegt: {tamanho}",
        "nenhuma_lingua": "Noch keine Sprache heruntergeladen.",
        "confirmar_remover_lingua": "{lingua} entfernen und {tamanho} freigeben? Wenn du diese Sprache wieder nutzt, wird sie erneut heruntergeladen.",
        "confirmar_remover_modelo": "{modelo} entfernen und {tamanho} freigeben? Wenn du es wieder nutzt, wird es erneut heruntergeladen.",
        "em_uso_natural": "Das ist deine aktuelle Sprache. Wenn du sie entfernst, wird sie bei der nächsten Nutzung erneut heruntergeladen.",
        "em_uso_destino": "Das ist die Sprache, in die du sendest. Wenn du sie entfernst, wird sie bei der nächsten Nutzung erneut heruntergeladen.",
        "fechar_app_aviso": "Wenn UniChat offen ist, schließe es vor dem Entfernen.",
        "removido": "{lingua} entfernt. {tamanho} freigegeben.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "it": {
        "subtitulo": "traduttore di chat di gioco",
        "escolha_lingua": "Di dove sei? Scegli la tua lingua",
        "escolha_ajuda": "La chat sarà tradotta nella tua lingua. Potrai cambiarla dopo.",
        "continuar": "Continua", "detectar": "Rileva",
        "area": "Area", "selecao": "Selezione", "limpar": "Pulisci",
        "iniciar": "▶ Avvia", "parar": "■ Ferma",
        "fechar": "Chiudi", "janela": "Finestra:",
        "traducoes": "⚔  TRADUZIONI",
        "responder": "Rispondi nella tua lingua (tradotto nella lingua sotto):",
        "minha_lingua": "La mia lingua:", "enviar_para": "Invia in:",
        "chat": "Chat:", "enviar": "Invia",
        "voz": "Parla (registra)", "overlay": "Overlay",
        "salvar_frase": "Salva frase", "notas": "Note",
        "historico": "Cronologia", "parado": "Fermo",
        "traduzindo": "Traduzione...", "aguardando": "In attesa della chat...",
        "voce": "Tu", "falha_envio": "Impossibile tradurre il tuo messaggio.",
        "launcher_titulo": "UniChat — scarica, installa e usa",
        "instalar": "Installa", "atualizar": "Aggiorna",
        "abrir": "Apri UniChat", "voltar": "Versione precedente",
        "desinstalar": "Disinstalla",
        "nao_instalado": "UniChat non è ancora installato.",
        "instalado": "UniChat installato: {versao}",
        "pronto": "Pronto!", "erro": "Qualcosa è andato storto: {erro}",
        "confirmar_desinstalar": "Rimuovere UniChat da questo computer?",
        "remover_dados": "Rimuovere anche modelli, impostazioni e cronologia?",
        "sim": "Sì", "nao": "No",
        "baixando": "Scarico {nome} ({tamanho})...",
        "modelos": "Modelli della tua lingua: circa {mb} MB, una sola volta. Le altre lingue si scaricano solo se le usi.",
        "sem_versao_anterior": "Nessuna versione precedente salvata.",
        "voltou": "Tornato alla versione {versao}.",
        "desinstalado": "UniChat rimosso.",
        "linguas_instaladas": "Lingue installate",
        "remover": "Rimuovi",
        "total_ocupado": "Totale usato dalle lingue: {tamanho}",
        "nenhuma_lingua": "Nessuna lingua scaricata ancora.",
        "confirmar_remover_lingua": "Rimuovere {lingua} e liberare {tamanho}? Se usi questa lingua di nuovo, verrà scaricata ancora.",
        "confirmar_remover_modelo": "Rimuovere {modelo} e liberare {tamanho}? Se lo usi di nuovo, verrà scaricato ancora.",
        "em_uso_natural": "Questa è la tua lingua attuale. Se la rimuovi, verrà scaricata di nuovo quando userai UniChat.",
        "em_uso_destino": "Questa è la lingua in cui stai inviando. Se la rimuovi, verrà scaricata di nuovo quando la userai.",
        "fechar_app_aviso": "Se UniChat è aperto, chiudilo prima di rimuovere.",
        "removido": "{lingua} rimosso. Liberati {tamanho}.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "ru": {
        "subtitulo": "переводчик игрового чата",
        "escolha_lingua": "Откуда ты? Выбери свой язык",
        "escolha_ajuda": "Чат будет переводиться на твой язык. Позже можно изменить.",
        "continuar": "Продолжить", "detectar": "Найти",
        "area": "Область", "selecao": "Выделение", "limpar": "Очистить",
        "iniciar": "▶ Старт", "parar": "■ Стоп",
        "fechar": "Закрыть", "janela": "Окно:",
        "traducoes": "⚔  ПЕРЕВОДЫ",
        "responder": "Отвечай на своём языке (переведётся на язык ниже):",
        "minha_lingua": "Мой язык:", "enviar_para": "Отправить на:",
        "chat": "Чат:", "enviar": "Отправить",
        "voz": "Говорить (запись)", "overlay": "Оверлей",
        "salvar_frase": "Сохранить фразу", "notas": "Заметки",
        "historico": "История", "parado": "Остановлено",
        "traduzindo": "Перевожу...", "aguardando": "Жду чат...",
        "voce": "Ты", "falha_envio": "Не удалось перевести сообщение.",
        "launcher_titulo": "UniChat — скачать, установить и играть",
        "instalar": "Установить", "atualizar": "Обновить",
        "abrir": "Открыть UniChat", "voltar": "Предыдущая версия",
        "desinstalar": "Удалить",
        "nao_instalado": "UniChat ещё не установлен.",
        "instalado": "UniChat установлен: {versao}",
        "pronto": "Готово!", "erro": "Что-то пошло не так: {erro}",
        "confirmar_desinstalar": "Удалить UniChat с этого компьютера?",
        "remover_dados": "Удалить также модели, настройки и историю?",
        "sim": "Да", "nao": "Нет",
        "baixando": "Скачиваю {nome} ({tamanho})...",
        "modelos": "Модели твоего языка: около {mb} МБ, один раз. Другие языки скачиваются только при использовании.",
        "sem_versao_anterior": "Предыдущей версии нет.",
        "voltou": "Вернулся к версии {versao}.",
        "desinstalado": "UniChat удалён.",
        "linguas_instaladas": "Установленные языки",
        "remover": "Удалить",
        "total_ocupado": "Всего занято языками: {tamanho}",
        "nenhuma_lingua": "Языки ещё не скачаны.",
        "confirmar_remover_lingua": "Удалить {lingua} и освободить {tamanho}? Если снова используешь этот язык, он скачается ещё раз.",
        "confirmar_remover_modelo": "Удалить {modelo} и освободить {tamanho}? Если снова используешь, скачается ещё раз.",
        "em_uso_natural": "Это твой текущий язык. Если удалишь, он скачается снова при использовании UniChat.",
        "em_uso_destino": "Это язык, на который ты отправляешь. Если удалишь, он скачается снова при использовании.",
        "fechar_app_aviso": "Если UniChat открыт, закрой его перед удалением.",
        "removido": "{lingua} удалён. Освобождено {tamanho}.",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
    "zh": {
        "subtitulo": "游戏聊天翻译器",
        "escolha_lingua": "你来自哪里？选择你的语言",
        "escolha_ajuda": "聊天会翻译成你的语言。之后可以更改。",
        "continuar": "继续", "detectar": "检测",
        "area": "区域", "selecao": "选择", "limpar": "清除",
        "iniciar": "▶ 开始", "parar": "■ 停止",
        "fechar": "关闭", "janela": "窗口：",
        "traducoes": "⚔  翻译",
        "responder": "用你的语言回复（会翻译成下面的语言）：",
        "minha_lingua": "我的语言：", "enviar_para": "发送语言：",
        "chat": "聊天：", "enviar": "发送",
        "voz": "说话（录音）", "overlay": "悬浮窗",
        "salvar_frase": "保存短语", "notas": "笔记",
        "historico": "历史", "parado": "已停止",
        "traduzindo": "翻译中...", "aguardando": "等待聊天...",
        "voce": "你", "falha_envio": "无法翻译你的消息。",
        "launcher_titulo": "UniChat — 下载、安装、使用",
        "instalar": "安装", "atualizar": "更新",
        "abrir": "打开 UniChat", "voltar": "回到上一版本",
        "desinstalar": "卸载",
        "nao_instalado": "UniChat 还没有安装。",
        "instalado": "UniChat 已安装：{versao}",
        "pronto": "完成！", "erro": "出错了：{erro}",
        "confirmar_desinstalar": "从这台电脑删除 UniChat？",
        "remover_dados": "同时删除模型、设置和历史？",
        "sim": "是", "nao": "否",
        "baixando": "正在下载 {nome}（{tamanho}）...",
        "modelos": "你的语言模型：约 {mb} MB，只下载一次。其他语言只在你使用时下载。",
        "sem_versao_anterior": "没有保存的上一版本。",
        "voltou": "已回到版本 {versao}。",
        "desinstalado": "UniChat 已删除。",
        "linguas_instaladas": "已安装的语言",
        "remover": "删除",
        "total_ocupado": "语言总共占用：{tamanho}",
        "nenhuma_lingua": "还没有下载任何语言。",
        "confirmar_remover_lingua": "删除 {lingua} 并释放 {tamanho}？如果你再次使用这种语言，它会重新下载。",
        "confirmar_remover_modelo": "删除 {modelo} 并释放 {tamanho}？如果你再次使用，它会重新下载。",
        "em_uso_natural": "这是你当前的语言。如果你删除它，使用 UniChat 时会重新下载。",
        "em_uso_destino": "这是你正在发送的语言。如果你删除它，使用时会重新下载。",
        "fechar_app_aviso": "如果 UniChat 开着，删除前请先关闭它。",
        "removido": "{lingua} 已删除。释放了 {tamanho}。",
        "creditos": "UniChat © cavalhero6(Doug) — Douglas S. Vieira",
    },
}


# Textos que faltavam na troca de lingua (teste real do
# Douglas, 19/12): botoes Area/Selecao, selo de estado,
# dica/modos de janela, painel de notas, overlay, voz e
# log inicial ficavam na lingua anterior ou em portugues.
# Ficam num bloco so e sao fundidos em TEXTOS abaixo, para
# nenhuma lingua ficar sem alguma chave.
_TEXTOS_EXTRA = {
    "pt": {
        "dica_tela_cheia": "Esc sai da tela cheia",
        "modo_compacta": "Compacta", "modo_normal": "Normal",
        "modo_tela_cheia": "Tela cheia",
        "automatico": "Automático",
        "notas_titulo": "Frases salvas (original → tradução):",
        "copiar_traducao": "Copiar tradução",
        "enviar_jogo": "Enviar pro jogo",
        "excluir_nota": "Excluir nota",
        "excluir_todas": "Excluir todas",
        "parar_enviar": "Parar e enviar", "gravando": "Gravando...",
        "area_salva": "Área salva: {geometria}",
        "clique_iniciar": "Clique em Iniciar ou aperte Alt+T.",
        "offline_pronta": "Tradução OFFLINE pronta. Outras línguas baixam na primeira vez que aparecerem.",
        "offline_ausente": "Modelo offline não encontrado: usando internet. Rode o instalar-offline.sh para baixar os modelos.",
        "offline_baixando": "Primeira abertura: baixando a tradução offline (~161 MB, uma vez só). Enquanto baixa, traduzo pela internet.",
        "offline_falha": "Não consegui baixar os modelos offline. Continuo traduzindo pela internet; feche e abra de novo para tentar outra vez.",
        "detectando": "Detectando...",
        "nao_detectado": "Não detectado", "area_ok": "Área OK",
        "arraste_chat_esc": "Arraste sobre o chat do jogo  (Esc cancela)",
        "aguardando_traducoes": "aguardando traduções...",
        "transparencia": "Transparência", "solido": "Sólido",
        "copiar_historico": "Copiar histórico",
    },
    "en": {
        "dica_tela_cheia": "Esc exits full screen",
        "modo_compacta": "Compact", "modo_normal": "Normal",
        "modo_tela_cheia": "Full screen",
        "automatico": "Automatic",
        "notas_titulo": "Saved phrases (original → translation):",
        "copiar_traducao": "Copy translation",
        "enviar_jogo": "Send to game",
        "excluir_nota": "Delete note",
        "excluir_todas": "Delete all",
        "parar_enviar": "Stop and send", "gravando": "Recording...",
        "area_salva": "Saved area: {geometria}",
        "clique_iniciar": "Click Start or press Alt+T.",
        "offline_pronta": "OFFLINE translation ready. Other languages download the first time they appear.",
        "offline_ausente": "Offline model not found: using the internet. Run instalar-offline.sh to download the models.",
        "offline_baixando": "First launch: downloading offline translation (~161 MB, once only). While it downloads, I translate online.",
        "offline_falha": "I could not download the offline models. I will keep translating online; close and reopen to try again.",
        "detectando": "Detecting...",
        "nao_detectado": "Not detected", "area_ok": "Area OK",
        "arraste_chat_esc": "Drag over the game chat  (Esc cancels)",
        "aguardando_traducoes": "waiting for translations...",
        "transparencia": "Transparency", "solido": "Solid",
        "copiar_historico": "Copy history",
    },
    "es": {
        "dica_tela_cheia": "Esc sale de pantalla completa",
        "modo_compacta": "Compacta", "modo_normal": "Normal",
        "modo_tela_cheia": "Pantalla completa",
        "automatico": "Automático",
        "notas_titulo": "Frases guardadas (original → traducción):",
        "copiar_traducao": "Copiar traducción",
        "enviar_jogo": "Enviar al juego",
        "excluir_nota": "Eliminar nota",
        "excluir_todas": "Eliminar todas",
        "parar_enviar": "Detener y enviar", "gravando": "Grabando...",
        "area_salva": "Área guardada: {geometria}",
        "clique_iniciar": "Haz clic en Iniciar o pulsa Alt+T.",
        "offline_pronta": "Traducción OFFLINE lista. Otros idiomas se descargan la primera vez que aparecen.",
        "offline_ausente": "Modelo offline no encontrado: usando internet. Ejecuta instalar-offline.sh para descargar los modelos.",
        "offline_baixando": "Primera apertura: descargando la traducción offline (~161 MB, una sola vez). Mientras descarga, traduzco por internet.",
        "offline_falha": "No pude descargar los modelos offline. Sigo traduciendo por internet; cierra y abre de nuevo para intentarlo otra vez.",
        "detectando": "Detectando...",
        "nao_detectado": "No detectado", "area_ok": "Área OK",
        "arraste_chat_esc": "Arrastra sobre el chat del juego  (Esc cancela)",
        "aguardando_traducoes": "esperando traducciones...",
        "transparencia": "Transparencia", "solido": "Sólido",
        "copiar_historico": "Copiar historial",
    },
    "fr": {
        "dica_tela_cheia": "Échap quitte le plein écran",
        "modo_compacta": "Compacte", "modo_normal": "Normale",
        "modo_tela_cheia": "Plein écran",
        "automatico": "Automatique",
        "notas_titulo": "Phrases gardées (original → traduction) :",
        "copiar_traducao": "Copier la traduction",
        "enviar_jogo": "Envoyer au jeu",
        "excluir_nota": "Supprimer la note",
        "excluir_todas": "Tout supprimer",
        "parar_enviar": "Arrêter et envoyer",
        "gravando": "Enregistrement...",
        "area_salva": "Zone enregistrée : {geometria}",
        "clique_iniciar": "Clique sur Démarrer ou appuie sur Alt+T.",
        "offline_pronta": "Traduction HORS LIGNE prête. Les autres langues se téléchargent la première fois qu'elles apparaissent.",
        "offline_ausente": "Modèle hors ligne introuvable : utilisation d'internet. Lance instalar-offline.sh pour télécharger les modèles.",
        "offline_baixando": "Premier lancement : téléchargement de la traduction hors ligne (~161 Mo, une seule fois). Pendant le téléchargement, je traduis en ligne.",
        "offline_falha": "Je n'ai pas pu télécharger les modèles hors ligne. Je continue en ligne ; ferme et rouvre pour réessayer.",
        "detectando": "Détection...",
        "nao_detectado": "Non détecté", "area_ok": "Zone OK",
        "arraste_chat_esc": "Glisse sur le chat du jeu  (Échap annule)",
        "aguardando_traducoes": "en attente de traductions...",
        "transparencia": "Transparence", "solido": "Solide",
        "copiar_historico": "Copier l'historique",
    },
    "de": {
        "dica_tela_cheia": "Esc beendet Vollbild",
        "modo_compacta": "Kompakt", "modo_normal": "Normal",
        "modo_tela_cheia": "Vollbild",
        "automatico": "Automatisch",
        "notas_titulo": "Gespeicherte Sätze (Original → Übersetzung):",
        "copiar_traducao": "Übersetzung kopieren",
        "enviar_jogo": "Ans Spiel senden",
        "excluir_nota": "Notiz löschen",
        "excluir_todas": "Alle löschen",
        "parar_enviar": "Stopp und senden",
        "gravando": "Aufnahme läuft...",
        "area_salva": "Gespeicherter Bereich: {geometria}",
        "clique_iniciar": "Klicke auf Start oder drücke Alt+T.",
        "offline_pronta": "OFFLINE-Übersetzung bereit. Andere Sprachen laden beim ersten Auftreten herunter.",
        "offline_ausente": "Offline-Modell nicht gefunden: Internet wird genutzt. Führe instalar-offline.sh aus, um die Modelle herunterzuladen.",
        "offline_baixando": "Erster Start: Offline-Übersetzung wird heruntergeladen (~161 MB, nur einmal). Währenddessen übersetze ich online.",
        "offline_falha": "Offline-Modelle konnten nicht heruntergeladen werden. Ich übersetze weiter online; schließe und öffne erneut für einen neuen Versuch.",
        "detectando": "Erkenne...",
        "nao_detectado": "Nicht erkannt", "area_ok": "Bereich OK",
        "arraste_chat_esc": "Ziehe über den Spiel-Chat  (Esc bricht ab)",
        "aguardando_traducoes": "warte auf Übersetzungen...",
        "transparencia": "Transparenz", "solido": "Deckend",
        "copiar_historico": "Verlauf kopieren",
    },
    "it": {
        "dica_tela_cheia": "Esc esce dallo schermo intero",
        "modo_compacta": "Compatta", "modo_normal": "Normale",
        "modo_tela_cheia": "Schermo intero",
        "automatico": "Automatico",
        "notas_titulo": "Frasi salvate (originale → traduzione):",
        "copiar_traducao": "Copia traduzione",
        "enviar_jogo": "Invia al gioco",
        "excluir_nota": "Elimina nota",
        "excluir_todas": "Elimina tutte",
        "parar_enviar": "Ferma e invia",
        "gravando": "Registrazione...",
        "area_salva": "Area salvata: {geometria}",
        "clique_iniciar": "Clicca Avvia o premi Alt+T.",
        "offline_pronta": "Traduzione OFFLINE pronta. Le altre lingue si scaricano la prima volta che compaiono.",
        "offline_ausente": "Modello offline non trovato: uso internet. Esegui instalar-offline.sh per scaricare i modelli.",
        "offline_baixando": "Prima apertura: scarico la traduzione offline (~161 MB, una sola volta). Mentre scarica, traduco online.",
        "offline_falha": "Non sono riuscito a scaricare i modelli offline. Continuo online; chiudi e riapri per riprovare.",
        "detectando": "Rilevamento...",
        "nao_detectado": "Non rilevato", "area_ok": "Area OK",
        "arraste_chat_esc": "Trascina sulla chat del gioco  (Esc annulla)",
        "aguardando_traducoes": "in attesa di traduzioni...",
        "transparencia": "Trasparenza", "solido": "Solido",
        "copiar_historico": "Copia cronologia",
    },
    "ru": {
        "dica_tela_cheia": "Esc выходит из полного экрана",
        "modo_compacta": "Компактное", "modo_normal": "Обычное",
        "modo_tela_cheia": "Полный экран",
        "automatico": "Автоматически",
        "notas_titulo": "Сохранённые фразы (оригинал → перевод):",
        "copiar_traducao": "Копировать перевод",
        "enviar_jogo": "Отправить в игру",
        "excluir_nota": "Удалить заметку",
        "excluir_todas": "Удалить все",
        "parar_enviar": "Стоп и отправить",
        "gravando": "Запись...",
        "area_salva": "Сохранённая область: {geometria}",
        "clique_iniciar": "Нажми Старт или Alt+T.",
        "offline_pronta": "ОФФЛАЙН-перевод готов. Другие языки скачаются при первом появлении.",
        "offline_ausente": "Оффлайн-модель не найдена: использую интернет. Запусти instalar-offline.sh, чтобы скачать модели.",
        "offline_baixando": "Первый запуск: скачиваю оффлайн-перевод (~161 МБ, один раз). Пока скачивается, перевожу онлайн.",
        "offline_falha": "Не удалось скачать оффлайн-модели. Продолжаю онлайн; закрой и открой снова, чтобы попробовать ещё раз.",
        "detectando": "Определяю...",
        "nao_detectado": "Не найдено", "area_ok": "Область OK",
        "arraste_chat_esc": "Проведи по чату игры  (Esc — отмена)",
        "aguardando_traducoes": "жду переводы...",
        "transparencia": "Прозрачность", "solido": "Непрозрачно",
        "copiar_historico": "Копировать историю",
    },
    "zh": {
        "dica_tela_cheia": "Esc 退出全屏",
        "modo_compacta": "紧凑", "modo_normal": "正常",
        "modo_tela_cheia": "全屏",
        "automatico": "自动",
        "notas_titulo": "保存的短语（原文 → 译文）：",
        "copiar_traducao": "复制译文",
        "enviar_jogo": "发送到游戏",
        "excluir_nota": "删除笔记",
        "excluir_todas": "全部删除",
        "parar_enviar": "停止并发送", "gravando": "录音中...",
        "area_salva": "已保存区域：{geometria}",
        "clique_iniciar": "点击开始或按 Alt+T。",
        "offline_pronta": "离线翻译已就绪。其他语言会在第一次出现时下载。",
        "offline_ausente": "未找到离线模型：正在使用网络。运行 instalar-offline.sh 下载模型。",
        "offline_baixando": "首次打开：正在下载离线翻译（约 161 MB，只一次）。下载期间我用网络翻译。",
        "offline_falha": "无法下载离线模型。我会继续用网络翻译；关闭后重新打开再试。",
        "detectando": "检测中...",
        "nao_detectado": "未检测到", "area_ok": "区域 OK",
        "arraste_chat_esc": "在游戏聊天上拖动  (Esc 取消)",
        "aguardando_traducoes": "等待翻译...",
        "transparencia": "透明度", "solido": "不透明",
        "copiar_historico": "复制历史",
    },
}
for _codigo, _extras in _TEXTOS_EXTRA.items():
    TEXTOS[_codigo].update(_extras)

# frases rapidas na lingua natural de quem usa
FRASES_RAPIDAS = {
    "pt": ["Cuidado!", "Me cura, por favor", "Bom jogo!", "Onde você está?",
           "Preciso de ajuda", "Obrigado!", "Vamos lá", "Espera um pouco"],
    "en": ["Watch out!", "Heal me, please", "Good game!", "Where are you?",
           "I need help", "Thank you!", "Let's go", "Wait a moment"],
    "es": ["¡Cuidado!", "Cúrame, por favor", "¡Buen juego!", "¿Dónde estás?",
           "Necesito ayuda", "¡Gracias!", "Vamos", "Espera un momento"],
    "fr": ["Attention !", "Soigne-moi, s'il te plaît", "Bon jeu !", "Où es-tu ?",
           "J'ai besoin d'aide", "Merci !", "Allons-y", "Attends un moment"],
    "de": ["Vorsicht!", "Heile mich, bitte", "Gutes Spiel!", "Wo bist du?",
           "Ich brauche Hilfe", "Danke!", "Los geht's", "Warte kurz"],
    "it": ["Attento!", "Curami, per favore", "Buona partita!", "Dove sei?",
           "Ho bisogno di aiuto", "Grazie!", "Andiamo", "Aspetta un momento"],
    "ru": ["Осторожно!", "Вылечи меня, пожалуйста", "Хорошей игры!", "Где ты?",
           "Мне нужна помощь", "Спасибо!", "Пойдём", "Подожди немного"],
    "zh": ["小心！", "请治疗我", "打得好！", "你在哪里？",
           "我需要帮助", "谢谢！", "走吧", "等一下"],
}


def texto(codigo, chave, **kw):
    """Texto da interface; falta cai para ingles, nunca quebra."""
    bruto = TEXTOS.get(codigo, {}).get(chave) \
        or TEXTOS["en"].get(chave) or chave
    try:
        return bruto.format(**kw) if kw else bruto
    except Exception:
        return bruto


def pasta_config():
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
        return os.path.join(base, "UniChat")
    return os.path.expanduser("~/.config")


def arquivo_config():
    return os.path.join(pasta_config(), "unichat_config.json")


def carregar_config(caminho=None):
    """{'natural': 'de', 'destino': 'pt'} ou {} na 1a abertura."""
    try:
        with open(caminho or arquivo_config(), encoding="utf-8") as f:
            dados = json.load(f)
    except Exception:
        return {}
    natural = dados.get("natural")
    if natural not in IDIOMAS:
        return {}
    destino = dados.get("destino")
    if destino not in IDIOMAS:
        destino = destino_padrao(natural)
    return {"natural": natural, "destino": destino}


def salvar_config(natural, destino=None, caminho=None):
    if natural not in IDIOMAS:
        raise ValueError(f"lingua desconhecida: {natural}")
    if destino not in IDIOMAS:
        destino = destino_padrao(natural)
    caminho = caminho or arquivo_config()
    os.makedirs(os.path.dirname(caminho) or ".", exist_ok=True)
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump({"natural": natural, "destino": destino}, f,
                  ensure_ascii=False, indent=2)
    return {"natural": natural, "destino": destino}


def pares_modelo_base(natural, destino=None):
    """Modelos offline da lingua da pessoa (ida e volta pelo
    ingles). So a lingua usada; o resto baixa sob demanda."""
    destino = destino or destino_padrao(natural)
    pares = []
    for origem, alvo in ((natural, "en"), ("en", natural),
                         (destino, "en"), ("en", destino)):
        if origem != alvo and (origem, alvo) not in pares:
            pares.append((origem, alvo))
    return pares


# --- linguas/modelos instalados: listar e remover ---
# Pedido do Douglas (19/12): quem baixou varias linguas e
# so usa uma nao precisa ficar com as outras pesando.
# Cada modelo Argos e um par com o ingles (ex.: ru_en,
# en_ru); os dois sentidos pertencem a mesma lingua
# (russo). Remover apaga as pastas de verdade; se a lingua
# for usada de novo, o download sob demanda baixa outra vez.
import glob as _glob
import re as _re
import shutil as _shutil

PARES_MODELO = tuple(
    f"{c}_en" for c in CODIGOS if c != "en") + tuple(
    f"en_{c}" for c in CODIGOS if c != "en")


def lingua_do_par(par):
    """Lingua (nao-ingles) a que um modelo pertence."""
    origem, _sep, destino = (par or "").partition("_")
    return destino if origem == "en" else origem


def tamanho_pasta(caminho):
    total = 0
    for raiz, _pastas, arquivos in os.walk(caminho):
        for nome in arquivos:
            try:
                total += os.path.getsize(os.path.join(raiz, nome))
            except OSError:
                pass
    return total


def formatar_tamanho(nbytes):
    if not nbytes:
        return "0 MB"
    if nbytes >= 1024 * 1024:
        return f"{nbytes / 1024 / 1024:.0f} MB"
    return f"{max(1, nbytes // 1024)} KB"


def modelos_instalados(pasta):
    """[{par, origem, destino, lingua, pastas, bytes}] dos
    modelos offline que estao no disco, ordenados."""
    achados = {}
    for caminho in sorted(_glob.glob(
            os.path.join(pasta or "", "translate-*"))):
        if not os.path.isdir(caminho):
            continue
        m = _re.match(r"translate-([a-z]{2})_([a-z]{2})",
                      os.path.basename(caminho))
        if not m:
            continue
        par = f"{m.group(1)}_{m.group(2)}"
        if par not in PARES_MODELO:
            continue
        item = achados.setdefault(par, {
            "par": par, "origem": m.group(1),
            "destino": m.group(2),
            "lingua": lingua_do_par(par),
            "pastas": [], "bytes": 0})
        item["pastas"].append(caminho)
        item["bytes"] += tamanho_pasta(caminho)
    return [achados[p] for p in sorted(achados)]


def linguas_instaladas(pasta):
    """[{lingua, bytes, modelos:[...]}] agrupado por lingua,
    na ordem das linguas do UniChat."""
    grupos = {}
    for modelo in modelos_instalados(pasta):
        grupo = grupos.setdefault(modelo["lingua"], {
            "lingua": modelo["lingua"], "bytes": 0,
            "modelos": []})
        grupo["bytes"] += modelo["bytes"]
        grupo["modelos"].append(modelo)
    return [grupos[c] for c in CODIGOS if c in grupos]


def total_modelos_bytes(pasta):
    return sum(m["bytes"] for m in modelos_instalados(pasta))


def _remover_pastas_modelo(pasta, pastas):
    """Apaga so pastas translate-* dentro da pasta de
    modelos. Devolve bytes liberados."""
    base = os.path.abspath(pasta or "")
    liberado = 0
    for caminho in pastas:
        alvo = os.path.abspath(caminho)
        if os.path.dirname(alvo) != base or not os.path.basename(
                alvo).startswith("translate-"):
            continue
        liberado += tamanho_pasta(alvo)
        _shutil.rmtree(alvo)
    return liberado


def remover_modelo(pasta, par):
    """Remove um sentido (ex.: ru_en). Bytes liberados."""
    for modelo in modelos_instalados(pasta):
        if modelo["par"] == par:
            return _remover_pastas_modelo(pasta, modelo["pastas"])
    return 0


def remover_lingua(pasta, lingua):
    """Remove os dois sentidos da lingua. Bytes liberados."""
    liberado = 0
    for modelo in modelos_instalados(pasta):
        if modelo["lingua"] == lingua:
            liberado += _remover_pastas_modelo(
                pasta, modelo["pastas"])
    return liberado


def lingua_em_uso(lingua, natural, destino):
    """'natural', 'destino' ou None: protecao antes de
    remover a lingua que a pessoa esta usando agora."""
    if lingua and lingua == natural:
        return "natural"
    if lingua and lingua == destino:
        return "destino"
    return None
