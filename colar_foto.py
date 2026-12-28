import base64
import binascii

import streamlit as st


MAX_FOTO_COLADA = 20 * 1024 * 1024

_campo_foto = st.components.v2.component(
    "colar_foto_coleta",
    html="""
        <div class="campo" tabindex="0" role="textbox" contenteditable="true" spellcheck="false"
             aria-label="Colar foto da baixa">
            Clique aqui e pressione Ctrl+V para colar uma foto.
        </div>
        <button type="button" class="remover">Remover imagem colada</button>
    """,
    css="""
        .campo {
            padding: 14px;
            border: 1px dashed #93c5fd;
            border-radius: 8px;
            background: #f8fafc;
            color: #0f172a;
            cursor: text;
            font-size: 14px;
        }
        .campo:focus { outline: 2px solid #2563eb; }
        .remover {
            margin-top: 6px;
            border: 0;
            background: transparent;
            color: #2563eb;
            cursor: pointer;
            font-size: 13px;
        }
    """,
    js="""
        export default function({ parentElement, setStateValue, data }) {
            const campo = parentElement.querySelector(".campo");
            const remover = parentElement.querySelector(".remover");
            let sequencia = 0;
            campo.onbeforeinput = (event) => event.preventDefault();
            campo.onpaste = (event) => {
                event.preventDefault();
                const leitura = ++sequencia;
                const imagens = Array.from(event.clipboardData.items)
                    .filter(item => item.kind === "file" && item.type.startsWith("image/"));
                if (imagens.length !== 1) {
                    setStateValue("imagem", {erro: "Copie e cole uma única imagem."});
                    return;
                }
                const arquivo = imagens[0].getAsFile();
                if (!arquivo || !["image/png", "image/jpeg"].includes(arquivo.type)) {
                    setStateValue("imagem", {erro: "Cole uma imagem PNG ou JPEG."});
                    return;
                }
                if (arquivo.size > data.max_bytes) {
                    setStateValue("imagem", {erro: "A imagem colada deve ter até 20 MB."});
                    return;
                }
                const leitor = new FileReader();
                leitor.onload = () => {
                    if (leitura === sequencia) setStateValue("imagem", {dados: leitor.result.split(",")[1]});
                };
                leitor.onerror = () => {
                    if (leitura === sequencia) setStateValue("imagem", {erro: "Não foi possível ler a imagem copiada."});
                };
                leitor.readAsDataURL(arquivo);
            };
            remover.onclick = () => {
                sequencia++;
                setStateValue("imagem", null);
            };
            return () => {
                sequencia++;
                campo.onpaste = null;
                campo.onbeforeinput = null;
                remover.onclick = null;
            };
        }
    """,
)


def campo_foto_colada(key):
    resultado = _campo_foto(
        key=key,
        data={"max_bytes": MAX_FOTO_COLADA},
        default={"imagem": None},
        on_imagem_change=lambda: None,
    )
    return resultado.imagem


def selecionar_foto_baixa(arquivo, colada):
    if colada is not None:
        if not isinstance(colada, dict):
            raise ValueError("Não foi possível ler a imagem colada.")
        if colada.get("erro"):
            raise ValueError(colada["erro"])
        if arquivo is not None:
            raise ValueError("Escolha apenas uma foto: remova a imagem colada ou o arquivo anexado.")
        dados = colada.get("dados")
        if not isinstance(dados, str) or not dados or len(dados) > 4 * ((MAX_FOTO_COLADA + 2) // 3):
            raise ValueError("A imagem colada é inválida ou ultrapassa 20 MB.")
        try:
            imagem = base64.b64decode(dados, validate=True)
        except (binascii.Error, ValueError) as erro:
            raise ValueError("Não foi possível ler a imagem colada.") from erro
        if not imagem or len(imagem) > MAX_FOTO_COLADA:
            raise ValueError("A imagem colada é inválida ou ultrapassa 20 MB.")
        return imagem
    return arquivo.getvalue() if arquivo is not None else None
