import speech_recognition as sr
import pyttsx3
import os
import time
import pyautogui
import threading
import tkinter as tk

# ==================== CONFIGURAÇÃO ====================

SITES = {
    "youtube": "https://www.youtube.com",
    "tiktok": "https://www.tiktok.com",
    "facebook": "https://www.facebook.com",
    "instagram": "https://www.instagram.com",
    "whatsapp": "https://web.whatsapp.com",
    "gov": "https://www.gov.br",
    "carteira de trabalho": "https://www.gov.br/pt-br/servicos/obter-a-carteira-de-trabalho-digital",
    "receita federal": "https://www.gov.br/receitafederal",
    "g1": "https://www.g1.globo.com",
    "google": "https://www.google.com",
}

VELOCIDADES = {
    "velocidade lenta": 150,
    "velocidade média": 350,
    "velocidade normal": 350,
    "velocidade rápida": 750,
}

SUBSTITUICOES_CALCULO = {
    "multiplicado por": "*",
    "multiplica por": "*",
    "vezes": "*",
    "vez": "*",
    "x": "*",
    "dividido por": "/",
    "mais": "+",
    "menos": "-",
}

PALAVRAS_IGNORAR_CALCULO = ["quanto é", "calcule", "resultado de", "por favor"]
PALAVRAS_IGNORAR_PESQUISA = ["abrir", "acesse o", "entra no"]

# ==================== INICIALIZAÇÃO ====================

recognizer = sr.Recognizer()
microphone = sr.Microphone()
engine = pyttsx3.init()


def configurar_voz():
    voices = engine.getProperty('voices')
    for voice in voices:
        if "brazil" in voice.name.lower() or "portuguese" in voice.name.lower():
            engine.setProperty('voice', voice.id)
            break
    engine.setProperty('rate', 180)


def falar(texto):
    print(f"🤖 Assistente: {texto}")
    engine.say(texto)
    engine.runAndWait()


def ouvir():
    """Captura um único comando de voz e retorna o texto em minúsculas."""
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        print("👂 Ouvindo...")
        audio = recognizer.listen(source)
    return recognizer.recognize_google(audio, language="pt-BR").lower()


# Estado mutável do assistente (evita usar "global" espalhado pelo código)
estado = {
    "modo_calculadora": False,
    "velocidade_rolagem": 350,
    "assistente_ativo": True,
}

# ==================== MODO CALCULADORA ====================

def processar_calculo(comando):
    for chave, simbolo in SUBSTITUICOES_CALCULO.items():
        comando = comando.replace(chave, simbolo)
    for palavra in PALAVRAS_IGNORAR_CALCULO:
        comando = comando.replace(palavra, "")
    comando = comando.strip()

    try:
        resultado = eval(comando)
        falar(f"O resultado de {comando} é {resultado}")
    except Exception:
        falar("Não entendi a conta. Diga por exemplo: 10 mais 20.")


# ==================== AÇÕES DO MODO NORMAL ====================
# Cada ação é uma função pequena e independente. Isso facilita testar,
# reutilizar e adicionar novos comandos sem tocar no loop principal.

def acao_musica_encerramento(texto):
    falar("Abrindo a música de encerramento no YouTube.")
    os.system("start https://www.youtube.com/watch?v=Ge0ZZ8yomTY")


def acao_navegar_proximo(texto):
    pyautogui.press('tab')


def acao_navegar_anterior(texto):
    pyautogui.hotkey('shift', 'tab')


def acao_abrir_link(texto):
    pyautogui.press('enter')
    falar("Abrindo link.")


def acao_abrir_video(texto):
    pyautogui.press('enter')
    falar("Abrindo vídeo.")


def acao_clicar_centro(texto):
    largura, altura = pyautogui.size()
    pyautogui.click(int(largura / 2), int(altura / 2))
    falar("Clicando.")


def acao_abrir_apresentacao(texto):
    os.system(
        "start https://docs.google.com/presentation/d/"
        "18N9zG9IQ4-zWwc_U0Msh08VghfP-BhAKUTVa5I67e8w/edit?usp=sharing"
    )
    falar("Abrindo apresentação")


def acao_avancar_slide(texto):
    pyautogui.press('right')


def acao_slide_anterior(texto):
    pyautogui.press('left')


def acao_iniciar_apresentacao(texto):
    falar("Iniciando apresentação.")
    pyautogui.hotkey('ctrl', 'f5')


def acao_encerrar_apresentacao(texto):
    falar("Saindo da apresentação.")
    pyautogui.press('esc')


def acao_minimizar_tudo(texto):
    falar("Minimizando todas as janelas.")
    pyautogui.hotkey('win', 'd')


def acao_fechar_aba(texto):
    falar("Fechando a aba atual.")
    pyautogui.hotkey('ctrl', 'w')


def acao_maximizar(texto):
    falar("Maximizando a janela atual.")
    pyautogui.hotkey('win', 'up')


def acao_fechar_janela(texto):
    falar("Fechando aplicativo.")
    pyautogui.hotkey('alt', 'f4')


def acao_mudar_tela(texto):
    falar("Mudando tela")
    pyautogui.hotkey('alt', 'tab')


def acao_descer_pagina(texto):
    pyautogui.scroll(-estado["velocidade_rolagem"])


def acao_subir_pagina(texto):
    pyautogui.scroll(estado["velocidade_rolagem"])


def acao_definir_velocidade(texto):
    for chave, valor in VELOCIDADES.items():
        if chave in texto:
            estado["velocidade_rolagem"] = valor
            falar(f"Velocidade ajustada: {chave}.")
            return


def acao_dar_like(texto):
    falar("Curtindo publicação.")
    largura, altura = pyautogui.size()
    pyautogui.doubleClick(int(largura / 2), int(altura / 2))


def acao_comentar(texto):
    falar("O que você deseja comentar?")
    try:
        comentario = ouvir()
        falar(f"Digitando: {comentario}")
        pyautogui.write(comentario)
        pyautogui.press('enter')
    except Exception:
        falar("Não consegui ouvir o comentário.")


def acao_abrir_navegador(texto):
    falar("Abrindo o navegador.")
    os.system("start brave")


def acao_abrir_site_ou_pesquisar(texto):
    for nome_site, url in SITES.items():
        if nome_site in texto:
            falar(f"Acessando {nome_site}.")
            os.system(f"start {url}")
            return

    pesquisa = texto
    for palavra in PALAVRAS_IGNORAR_PESQUISA:
        pesquisa = pesquisa.replace(palavra, "")
    pesquisa = pesquisa.strip()

    falar("Pesquisando no Google.")
    os.system(f"start https://www.google.com/search?q={pesquisa}")


# ==================== TABELA DE COMANDOS ====================
# (gatilhos, ação) -- a ordem importa: comandos mais específicos
# devem vir antes de comandos mais genéricos que poderiam capturá-los.

COMANDOS_NORMAL = [
    (["música de encerramento", "musica de encerramento"], acao_musica_encerramento),

    (["próximo link", "mudar link", "descer link"], acao_navegar_proximo),
    (["link anterior", "subir link"], acao_navegar_anterior),
    (["entrar", "abrir link", "clicar no link"], acao_abrir_link),

    (["próximo vídeo", "mudar vídeo", "direita"], acao_navegar_proximo),
    (["vídeo anterior", "esquerda"], acao_navegar_anterior),
    (["assistir", "abrir vídeo", "selecionar"], acao_abrir_video),
    (["clicar no centro", "assistir primeiro"], acao_clicar_centro),

    (["abrir apresentação"], acao_abrir_apresentacao),
    (["avançar", "próximo slide", "passar slide"], acao_avancar_slide),
    (["slide anterior", "voltar slide"], acao_slide_anterior),
    (["apresentação", "apresentar slides"], acao_iniciar_apresentacao),
    (["encerrar apresentação"], acao_encerrar_apresentacao),

    (["minimizar tudo", "mostrar área de trabalho"], acao_minimizar_tudo),
    (["fechar aba"], acao_fechar_aba),
    (["maximizar"], acao_maximizar),
    (["fechar janela"], acao_fechar_janela),
    (["tela"], acao_mudar_tela),

    (["baixo", "descer página", "desce"], acao_descer_pagina),
    (["subir página", "sobe"], acao_subir_pagina),
    (list(VELOCIDADES.keys()), acao_definir_velocidade),

    (["dar like", "curtir"], acao_dar_like),
    (["comentar"], acao_comentar),

    (["abrir navegador"], acao_abrir_navegador),
    (["abrir", "acesse o", "entra no"], acao_abrir_site_ou_pesquisar),
]

# Comandos que trocam o modo (calculadora <-> normal); verificados sempre,
# independentemente do modo atual.
COMANDOS_MODO = [
    (["sair da calculadora", "fechar calculadora", "voltar ao normal"], False),
    (["entrar na calculadora", "abrir calculadora"], True),
]


def executar_comando(texto, tabela):
    """Percorre a tabela e executa a primeira ação cujo gatilho apareça no texto."""
    for gatilhos, acao in tabela:
        if any(gatilho in texto for gatilho in gatilhos):
            acao(texto)
            return True
    return False


def checar_troca_de_modo(texto):
    """Verifica se o comando pede para entrar/sair do modo calculadora."""
    for gatilhos, novo_modo in COMANDOS_MODO:
        if any(gatilho in texto for gatilho in gatilhos):
            if estado["modo_calculadora"] != novo_modo:
                estado["modo_calculadora"] = novo_modo
                if novo_modo:
                    falar("Modo calculadora ativado.")
                else:
                    falar("Saindo do modo calculadora. Voltando ao modo normal.")
            return True
    return False


# ==================== LOOP DE ESCUTA (roda em thread separada) ====================

def escuta_voz():
    configurar_voz()
    print("🎙️ Assistente Avançado Iniciado!")
    falar("Sistema pronto. Controle o PC por voz.")

    while True:
        if not estado["assistente_ativo"]:
            time.sleep(0.5)
            continue

        try:
            texto = ouvir()
            print(f"Você disse: '{texto}'")

            if checar_troca_de_modo(texto):
                continue

            if estado["modo_calculadora"]:
                processar_calculo(texto)
            else:
                executar_comando(texto, COMANDOS_NORMAL)

        except sr.UnknownValueError:
            print("🤖 Assistente: Não entendi o que você disse.")
        except sr.RequestError:
            print("🤖 Assistente: Erro ao conectar ao serviço de reconhecimento de voz.")
        except Exception as e:
            print(f"Ocorreu um erro inesperado: {e}")


# ==================== BOTÃO FLUTUANTE (interface gráfica) ====================

def alternar_assistente():
    """Liga/desliga a escuta de voz e atualiza a cor/ícone do botão."""
    estado["assistente_ativo"] = not estado["assistente_ativo"]
    if estado["assistente_ativo"]:
        botao.config(bg="#A020F0", text="🎙️")
    else:
        botao.config(bg="#555555", text="❌")


def iniciar_arrasto(event):
    root.x, root.y = event.x, event.y


def arrastando(event):
    x = root.winfo_x() + (event.x - root.x)
    y = root.winfo_y() + (event.y - root.y)
    root.geometry(f"+{x}+{y}")


def criar_botao_flutuante():
    """Cria a janela sem bordas com o botão circular arrastável."""
    global root, botao

    root = tk.Tk()
    root.geometry("60x60+500+300")
    root.overrideredirect(True)
    root.wm_attributes("-topmost", True)

    botao = tk.Button(
        root,
        text="🎙️",
        font=("Arial", 20),
        bg="#A020F0",
        fg="white",
        bd=0,
        command=alternar_assistente,
        activebackground="#8A2BE2",
    )
    botao.pack(fill=tk.BOTH, expand=True)

    botao.bind("<Button-1>", iniciar_arrasto)
    botao.bind("<B1-Motion>", arrastando)

    return root


# ==================== PONTO DE ENTRADA ====================

def main():
    janela = criar_botao_flutuante()

    thread_voz = threading.Thread(target=escuta_voz, daemon=True)
    thread_voz.start()

    janela.mainloop()


if __name__ == "__main__":
    main()