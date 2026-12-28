import io
import json
import uuid

import gspread
from PIL import Image, UnidentifiedImageError


def _colunas_e_linhas(aba, pedidos, obrigatorias):
    dados = aba.get_all_values()
    if not dados:
        raise ValueError(f"A aba {aba.title} não possui cabeçalho.")
    colunas = {str(nome).strip().upper(): indice for indice, nome in enumerate(dados[0])}
    faltantes = obrigatorias - colunas.keys()
    if faltantes:
        raise ValueError(f"A aba {aba.title} não possui as colunas: {', '.join(sorted(faltantes))}.")
    indice_pedido = colunas['PEDIDO']
    linhas = {}
    for numero, linha in enumerate(dados[1:], start=2):
        if indice_pedido < len(linha):
            pedido = str(linha[indice_pedido]).strip()
            if pedido in pedidos:
                linhas.setdefault(pedido, []).append(numero)
    return colunas, linhas, dados


def _atualizacoes(aba, colunas, linhas, valores):
    nome_aba = aba.title.replace("'", "''")
    return [
        {
            'range': f"'{nome_aba}'!{gspread.utils.rowcol_to_a1(numero, colunas[coluna] + 1)}",
            'values': [[valor]],
        }
        for numeros in linhas.values()
        for numero in numeros
        for coluna, valor in valores.items()
    ]


def _enviar_foto(planilha, conteudo, status):
    try:
        with Image.open(io.BytesIO(conteudo)) as imagem:
            formato = imagem.format
            imagem.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, ValueError) as erro:
        raise ValueError("A foto enviada não é uma imagem válida.") from erro
    extensoes = {'JPEG': ('jpg', 'image/jpeg'), 'PNG': ('png', 'image/png')}
    if formato not in extensoes:
        raise ValueError("Envie uma imagem JPEG ou PNG.")

    sessao = planilha.client.http_client.session
    drive = 'https://www.googleapis.com/drive/v3/files'
    resposta = sessao.get(
        f'{drive}/{planilha.id}', params={'fields': 'parents'}, timeout=30
    )
    resposta.raise_for_status()
    pais = resposta.json().get('parents', [])
    if len(pais) != 1:
        raise ValueError("Não foi possível identificar a pasta da planilha no Drive.")
    resposta = sessao.get(
        drive,
        params={
            'q': f"'{pais[0]}' in parents and name = 'App_Tarefas_Images' and "
                 "mimeType = 'application/vnd.google-apps.folder' and trashed = false",
            'fields': 'nextPageToken,files(id)',
            'pageSize': 100,
        },
        timeout=30,
    )
    resposta.raise_for_status()
    resultado = resposta.json()
    pastas = resultado.get('files', [])
    if len(pastas) != 1 or resultado.get('nextPageToken'):
        raise ValueError("A pasta App_Tarefas_Images não foi encontrada de forma única ao lado da planilha.")

    extensao, mime = extensoes[formato]
    prefixo = 'grid_frustrada' if status == 'FRUSTRADA' else 'grid'
    nome = f"{prefixo}_{uuid.uuid4().hex}.{extensao}"
    limite = uuid.uuid4().hex
    metadados = json.dumps({'name': nome, 'parents': [pastas[0]['id']], 'mimeType': mime}).encode('utf-8')
    corpo = (
        f'--{limite}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n'.encode()
        + metadados
        + f'\r\n--{limite}\r\nContent-Type: {mime}\r\n\r\n'.encode()
        + conteudo
        + f'\r\n--{limite}--\r\n'.encode()
    )
    resposta = sessao.post(
        'https://www.googleapis.com/upload/drive/v3/files',
        params={'uploadType': 'multipart', 'fields': 'id'},
        headers={'Content-Type': f'multipart/related; boundary={limite}'},
        data=corpo,
        timeout=120,
    )
    resposta.raise_for_status()
    if not resposta.json().get('id'):
        raise ValueError("O Drive não confirmou o envio da foto.")
    return f'App_Tarefas_Images/{nome}'


def registrar_baixa(planilha, pedidos, status, data, motivo='', foto=None, descricao=''):
    pedidos = {str(pedido).strip() for pedido in pedidos}
    if not pedidos or '' in pedidos:
        raise ValueError("Selecione pedidos válidos.")
    motivo = motivo.strip()
    descricao = descricao.strip()
    if foto is not None and (status not in ('COLETADO', 'FRUSTRADA') or len(pedidos) != 1):
        raise ValueError("A foto só pode ser enviada para um pedido coletado ou frustrado por vez.")
    if (motivo or descricao) and status != 'FRUSTRADA':
        raise ValueError("O motivo e a descrição só podem ser informados para uma baixa frustrada.")

    aba_memoria = planilha.worksheet('Memoria_Sistema')
    aba_app = planilha.worksheet('App_Tarefas')
    obrigatorias_memoria = {'PEDIDO', 'STATUS'}
    if status in ('ENTREGUE', 'PENDENTE', 'COLETADO'):
        obrigatorias_memoria.add('DATA_ENTREGA')
    obrigatorias_app = {'PEDIDO', 'STATUS'}
    if foto is not None:
        obrigatorias_app.add('FOTO')
    if motivo:
        obrigatorias_app.add('MOTIVO_FRUSTRADA')
    if descricao:
        obrigatorias_app.add('OBSERVACOES')

    cols_memoria, linhas_memoria, _ = _colunas_e_linhas(aba_memoria, pedidos, obrigatorias_memoria)
    cols_app, linhas_app, dados_app = _colunas_e_linhas(aba_app, pedidos, obrigatorias_app)
    if pedidos - linhas_memoria.keys():
        raise ValueError("Um ou mais pedidos selecionados não foram encontrados em Memoria_Sistema.")
    if (foto is not None or motivo or descricao) and pedidos - linhas_app.keys():
        raise ValueError("Um ou mais pedidos não foram encontrados em App_Tarefas; não é possível salvar a foto, o motivo ou a descrição.")
    if foto is not None and status == 'FRUSTRADA':
        indice_foto = cols_app['FOTO']
        for numeros in linhas_app.values():
            for numero in numeros:
                linha = dados_app[numero - 1]
                if indice_foto < len(linha) and str(linha[indice_foto]).strip():
                    raise ValueError("Este pedido já possui uma foto em App_Tarefas. A foto anterior não foi substituída.")

    valores_memoria = {'STATUS': status}
    valores_app = {'STATUS': status}
    if status == 'ENTREGUE':
        valores_memoria['DATA_ENTREGA'] = data.strftime('%d/%m/%Y')
        if 'DATA_ENTREGA' in cols_app:
            valores_app['DATA_ENTREGA'] = data.strftime('%d/%m/%Y %H:%M:%S')
    elif status in ('PENDENTE', 'COLETADO'):
        valores_memoria['DATA_ENTREGA'] = ''
    if status == 'FRUSTRADA' and 'MOTIVO_FRUSTRADA' in cols_app:
        valores_app['MOTIVO_FRUSTRADA'] = motivo
    if foto is not None:
        valores_app['FOTO'] = _enviar_foto(planilha, foto, status)

    atualizacoes = _atualizacoes(aba_memoria, cols_memoria, linhas_memoria, valores_memoria)
    atualizacoes += _atualizacoes(aba_app, cols_app, linhas_app, valores_app)
    if descricao:
        indice_obs = cols_app['OBSERVACOES']
        for pedido, numeros in linhas_app.items():
            for numero in numeros:
                linha = dados_app[numero - 1]
                anterior = str(linha[indice_obs]).strip() if indice_obs < len(linha) else ''
                if anterior == descricao or anterior.endswith('\n' + descricao):
                    observacao = anterior
                else:
                    observacao = f"{anterior}\n{descricao}" if anterior else descricao
                atualizacoes += _atualizacoes(
                    aba_app, cols_app, {pedido: [numero]}, {'OBSERVACOES': observacao})
    try:
        planilha.values_batch_update({'valueInputOption': 'RAW', 'data': atualizacoes})
    except Exception as erro:
        raise RuntimeError(
            "Não foi possível confirmar a gravação da baixa. Confira os pedidos antes de tentar novamente"
            + ("; a foto pode ter sido enviada ao Drive." if foto is not None else ".")
        ) from erro
    return pedidos - linhas_app.keys()
