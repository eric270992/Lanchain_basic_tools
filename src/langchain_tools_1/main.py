import os
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, AIMessage, FunctionMessage # Encara útils per entendre els missatges
# Importacions actualitzades segons la imatge i les bones pràctiques de LangGraph
from langgraph.graph import StateGraph, START, END
from langgraph.graph import MessagesState # Això ja incorpora la lògica de l'estat per a missatges
from langgraph.prebuilt import ToolNode, tools_condition # Importa ToolNode i tools_condition

# Definició de les eines (mateixes que abans)
@tool
def multiplicar(numero: float, quantitat: float) -> float:
    """Multiplica un número per una quantitat donada. Utilitza-ho per operacions de multiplicació."""
    return numero * quantitat

@tool
def restar(numero: float, quantitat: float) -> float:
    """Resta una quantitat al número. Utilitza-ho per operacions de resta."""
    return numero - quantitat

@tool
def sumar(numero: float, quantitat: float) -> float:
    """Suma una quantitat al número. Utilitza-ho per operacions de suma."""
    return numero + quantitat

# Node per a la crida del LLM
# Aquesta funció serà un 'node' en el nostre StateGraph
# Rep l'estat actual (que conté els missatges) i retorna un diccionari per actualitzar l'estat
def call_llm(state: MessagesState):
    """Crida el LLM amb els missatges actuals de l'estat i retorna la seva resposta."""
    # `state["messages"]` ja és una llista de `BaseMessage`
    response = llm_with_tools.invoke(state["messages"])
    # Retornem la resposta del LLM com un missatge per actualitzar l'estat
    return {"messages": [response]}

# Declarar llm_with_tools com a global (o passar-lo com a argument a `main` i `call_llm`)
# per fer-lo accessible dins de la funció `call_llm` si està fora del `main`
llm_with_tools = None

def main():

    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")

    llm = ChatGoogleGenerativeAI(
        temperature=0,
        model="gemini-2.0-flash"
    )
    tools = [
        multiplicar,
        restar,
        sumar
    ]

    # Vincula les eines al LLM. Això és crucial perquè el LLM sàpiga que pot utilitzar aquestes funcions.
    global llm_with_tools # Assegura que la variable global s'actualitza
    llm_with_tools = llm.bind_tools(tools)

    # 1. Construeix el StateGraph
    # El StateGraph pren el tipus d'estat que utilitzarà. MessagesState és ideal per a converses.
    builder = StateGraph(MessagesState)

    # 2. Afegeix els nodes al graf
    # El node 'llm' utilitzarà la nostra funció `call_llm`
    builder.add_node("llm", call_llm)
    # El node 'tools' utilitzarà el ToolNode pre-construït, que sap com executar les eines
    builder.add_node("tools", ToolNode(tools)) # Li passem la llista de totes les eines

    # 3. Defineix el punt d'entrada del graf
    builder.add_edge(START, "llm") # El graf sempre comença cridant al LLM

    # 4. Defineix les arestes condicionals (lògica de ramificació)
    # Després que el LLM ha generat una resposta, hem de decidir què fer:
    # - Si el LLM ha generat una 'tool call', anar al node 'tools'.
    # - Si el LLM ha generat una resposta final (no tool call), finalitzar el graf (END).
    builder.add_conditional_edges(
        "llm", # El node des del qual partim (la sortida del LLM)
        tools_condition, # La funció de condició pre-construïda. Retorna "tools" o None.
        {
            "tools": "tools", # Si tools_condition retorna "tools", anem al node anomenat "tools"
            END: END          # Si tools_condition retorna None, significa que és una resposta final, així que acabem.
        }
    )

    # 5. Després de cridar les eines, sempre tornem al LLM
    # Això permet que el LLM processi el resultat de l'eina i decideixi si necessita fer més coses
    # o si ja pot donar una resposta final.
    builder.add_edge("tools", "llm")

    # 6. Compila el graf
    app = builder.compile()

    # 7. Invoca el graf amb una consulta
    # L'input ha de ser un diccionari amb la clau "messages" que conté una llista de BaseMessage
    print("Iniciant la invocació del graf...")
    final_state = app.invoke(
        {"messages": [HumanMessage(content="Multiplica 8 per 3, després resta 5 i després suma 10")]}
    )

    # La resposta final serà l'últim missatge en l'estat final
    print("\nResposta final:")
    print(final_state["messages"][-1].content)

if(__name__ == "__main__"):
    main()