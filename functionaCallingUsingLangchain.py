from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain.memory import ConversationBufferMemory
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from dotenv import load_dotenv
import pymongo
import os
import sys
load_dotenv()
api_key = os.getenv("api_key")
print(f"Using API key: {api_key}")
myclient = pymongo.MongoClient("mongodb://localhost:27017/")
mydb = myclient["GcCollage"]
mycol = mydb["Students"]
llm = ChatGoogleGenerativeAI(api_key=api_key, temperature=0.7, model="gemini-1.5-flash")
memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a helpful assistant."),
    MessagesPlaceholder(variable_name="chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder(variable_name="agent_scratchpad")
])
@tool
def get_weather(city: str) -> str:
    """Returns the current weather in the specified city."""
    return f"The weather in {city} is 36°C, sunny, with 42% humidity."
@tool
def get_owner_name_of_company(name: str) -> str:
    """Returns the owner name of a given company."""
    match name.lower():
        case "netsoul":
            return "Saleem Ghori"
        case "devsinc":
            return "Usman Asif"
        case _:
            return f"No data found for {name}."
@tool
def student_gpa(name: str, semester: int) -> str:
    """Returns the GPA of a student for a given semester."""
    record = mycol.find_one({"name": name, "semester": semester})
    return str(record) if record else f"No record found for {name} in semester {semester}."

tools = [get_weather, get_owner_name_of_company, student_gpa]

agent_with_tools = create_openai_functions_agent(
    llm=llm,
    tools=tools,
    prompt=prompt
)

agent = AgentExecutor.from_agent_and_tools(
    agent=agent_with_tools,
    tools=tools,
    memory=memory,
    verbose=True
)

while True:
    user_input = input("Ask Anything: ")
    if user_input.lower() in ("exit", "quit"):
        break
    response = agent.invoke({"input": user_input})
    print("\n🤖:", response["output"])
