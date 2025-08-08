### Guia del Projecte: Agent de LLM amb eines matemàtiques

Aquest projecte demostra com pots crear un **agent de LLM** que raona i utilitza eines externes per resoldre problemes complexos. L'agent està configurat amb **LangGraph** i **LangChain** per a utilitzar un model de Gemini, el que li permet realitzar operacions matemàtiques de diversos passos.

-----

### Requisits

Per executar aquest projecte, necessites tenir `Poetry` instal·lat per gestionar les dependències i una clau de l'API de Google Gemini.

1.  **Clau de l'API**: Aconsegueix la teva clau de l'API de Gemini i desa-la en un fitxer `.env` a l'arrel del teu projecte.

    ```
    GOOGLE_API_KEY="LA_TEVA_CLAU_AQUI"
    ```

2.  **Poetry**: Assegura't de tenir Poetry instal·lat al teu sistema.

    ```bash
    pip install poetry
    ```

3.  **Instal·lar dependències**: Des de la terminal, navega a la carpeta del projecte i executa:

    ```bash
    poetry install
    ```

    Això instal·larà totes les biblioteques necessàries, incloent LangChain i LangGraph.

-----

### Què fa el codi?

El script principal (`main.py`) construeix un **agent conversacional** capaç de seguir una sèrie d'instruccions lògiques. El seu funcionament es basa en un bucle de raonament impulsat per un **graf**:

1.  **Definició d'Eines (`@tool`)**: Es creen tres funcions simples (`multiplicar`, `restar`, `sumar`) que actuen com a **eines**. El decorador `@tool` de LangChain les fa accessibles al model de llenguatge, juntament amb la seva descripció.

2.  **Configuració del Model**: S'inicialitza el model **Gemini 2.0 Flash** i se li vinculen les eines amb el mètode `llm.bind_tools()`. Això és crucial, ja que ensenya al LLM que, en lloc de respondre només amb text, pot "decidir" que necessita fer servir una eina.

3.  **Construcció del Graf (`StateGraph`)**: Aquí es defineix la lògica de l'agent. El graf té dos nodes principals:

      * **`llm`**: El "cervell" de l'agent, on es prenen les decisions.
      * **`tools`**: El "braç executor", que llança les eines quan el LLM ho demana.

    El flux és circular: el procés comença amb el LLM, que decideix si cal fer servir una eina. Si és així, el control passa al node de les eines, que l'executa i torna el resultat al LLM per tal que pugui decidir el següent pas. Aquest bucle es repeteix fins que la tasca estigui resolta.

4.  **Execució**: El mètode `app.invoke()` inicia el procés amb una cadena d'instruccions. L'agent passa pel bucle del graf tantes vegades com sigui necessari per executar totes les operacions en l'ordre correcte. Un cop fet, el LLM emet una resposta final.

-----

### Exemple d'ús

Quan executis el script, l'agent processarà la següent petició:

```
"Multiplica 8 per 3, després resta 5 i després suma 10"
```

La sortida a la consola mostrarà el resultat final de l'operació, que és el resultat de seguir aquests passos de manera lògica.

-----

### Com executar el projecte

1.  Obre una terminal al directori del projecte.

2.  Assegura't que les teves dependències estan instal·lades amb `poetry install`.

3.  Executa l'script de Python:

    ```bash
    poetry run python main.py
    ```

El script s'executarà i et mostrarà el resultat final de l'operació a la consola.