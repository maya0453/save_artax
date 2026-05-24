import requests
import re

def limpiar_texto_foro(texto):
    # 1. Convertir a minúsculas
    texto = texto.lower()

    # 2. Eliminar URLs que puedan venir en el texto
    texto = re.sub(r'https?://\S+|www\.\S+', '', texto)

    # 3. Eliminar caracteres especiales y números, pero mantener letras y espacios
    texto = re.sub(r'[^a-záéíóúüñ\s]', '', texto)

    # 4. Eliminar espacios en blanco extra
    texto = re.sub(r'\s+', ' ', texto).strip()

    return texto


def extraer_comentarios_lista_recursiva(objeto_comentarios, lista_resultado):
    """
    Recorre el JSON de Reddit y agrega cada comentario como un
    elemento individual a la lista_resultado.
    """
    if not objeto_comentarios or 'data' not in objeto_comentarios:
        return

    for hijo in objeto_comentarios['data'].get('children', []):
        if hijo.get('kind') == 't1':  # t1 = comentario
            data_comentario = hijo.get('data', {})
            cuerpo = data_comentario.get('body', '')

            # Filtramos comentarios eliminados por moderación o usuarios
            if cuerpo and cuerpo != '[deleted]' and cuerpo != '[removed]':
                lista_resultado.append(cuerpo)

            # Buscamos sub-comentarios (respuestas a este comentario)
            respuestas = data_comentario.get('replies')
            if respuestas and isinstance(respuestas, dict):
                extraer_comentarios_lista_recursiva(respuestas, lista_resultado)

def extraer_hilo_en_lista(url):
    # Asegurar formato JSON y el límite de 500 comentarios
    if url.endswith('/'):
        url = url[:-1]
    if '.json' not in url:
        url = url + '.json?limit=500'
    else:
        if '?limit=' not in url:
            url = url.replace('.json', '.json?limit=500')

    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AnalizadorEmocionalForos/2.0'}
        respuesta = requests.get(url, headers=headers, timeout=15)

        if respuesta.status_code == 200:
            datos = respuesta.json()

            # 1. Extraer el post principal del autor
            post_data = datos[0]['data']['children'][0]['data']
            titulo = post_data.get('title', '')
            cuerpo_post = post_data.get('selftext', '')
            post_completo = f"{titulo}. {cuerpo_post}"

            # 2. Extraer todos los comentarios en una lista por separado
            lista_comentarios = []
            extraer_comentarios_lista_recursiva(datos[1], lista_comentarios)

            # Colocamos el post principal al inicio de la lista
            todo_el_hilo_separado = [post_completo] + lista_comentarios

            print(f" Extracción exitosa.")
            print(
                f"Se generó una lista con {len(todo_el_hilo_separado)} elementos (1 Post principal + {len(lista_comentarios)} comentarios).")

            return todo_el_hilo_separado
        else:
            print(f"Error: Código {respuesta.status_code}")
            return []

    except Exception as e:
        print(f"Error al procesar: {str(e)}")
        return []