import extract_text as ext
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix


#riesgo
rurl="https://www.reddit.com/r/RedditPregunta/comments/1d594eb/el_suicidio_es_para_personas_valientes_o_para/"
rurl2="https://www.reddit.com/r/NecesitoDesahogarme/comments/1km94op/cu%C3%A1les_son_las_formas_m%C3%A1s_f%C3%A1ciles_y_no_dolorosas/"
risk=ext.extraer_hilo_en_lista(rurl2)+ext.extraer_hilo_en_lista(rurl)
pertenece_al_conjunto=[1]*len(risk)

#noriesgo
nurl="https://www.reddit.com/r/AskArgentina/comments/17bl0lh/como_encuentran_la_motivacion_para_hacer_ejercicio/"
nurl2="https://www.reddit.com/r/Gimnasio/comments/1gum1vb/c%C3%B3mo_no_perder_la_motivaci%C3%B3n_en_el_gym/"
norisk=ext.extraer_hilo_en_lista(nurl2)+ext.extraer_hilo_en_lista(nurl)
pertenece_al_conjunto=pertenece_al_conjunto+[0]*len(norisk)

data={"texto":risk+norisk,
      "pertenece_al_conjunto":pertenece_al_conjunto}

df=pd.DataFrame(data)
df['texto_limpio'] = df['texto'].apply(ext.limpiar_texto_foro)

X_train, X_test, y_train, y_test = train_test_split(
    df['texto_limpio'],
    df['pertenece_al_conjunto'],
    test_size=0.3,
    random_state=42
)

vectorizador = TfidfVectorizer(ngram_range=(1, 2))
X_train_tfidf = vectorizador.fit_transform(X_train)
X_test_tfidf = vectorizador.transform(X_test)
modelo_logit = LogisticRegression(penalty='l1', solver='liblinear', random_state=42)
modelo_logit.fit(X_train_tfidf, y_train)

# --- 5. Evaluación del Modelo ---
predicciones = modelo_logit.predict(X_test_tfidf)

print("--- Reporte de Clasificación ---")
print(classification_report(y_test, predicciones))

df.to_csv('data.csv', index=False)





