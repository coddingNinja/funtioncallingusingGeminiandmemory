from google import genai
from dotenv import load_dotenv
from google.genai import types
import pymongo
import os

load_dotenv()
myclient = pymongo.MongoClient(os.getenv("mongodb://localhost:27017/"))
mydb = myclient["GcCollage"]
mycol = mydb["Students"]

def get_current_temperature(location) -> str:
    return f"It's 32°C in {location}."
def student_gpa(name, semester):
    record=mycol.find_one({"name":name,"semester":semester})
    return record
get_temperature={
    "name":"get_current_temperature",
    "description":"Give the temperature of the given location",
    "parameters":{
        "type":"object",
        "properties":{
                "location":{
                    "type":"string",
                    "description":"name of city or state eg San Francisco"
                }
        },
        "required":["location"]
    }
}
get_gpa={
    "name":"student_gpa",
    "description":"Give the gpa  of the given student in the following semester",
    "parameters":{
        "type":"object",
        "properties":{
            "name":{
                "type":"string",
                "description":"the student name like haseeb"
            },
            "semester":{
                "type":"number",
                "description":"the semester of a  student   like 3 or 4"
            }
        },
        "required":["name","semester"]
    }
}
model=genai.Client(api_key=os.getenv("api_key"))
tools = types.Tool(function_declarations=[get_temperature,get_gpa])
config = types.GenerateContentConfig(tools=[tools])
response=model.models.generate_content(
    config=config,
    model="gemini-1.5-flash",
    contents="What's the gpa of Ahmed  in sem 3"
)
if response.candidates[0].content.parts[0].function_call:
    functioncall=response.candidates[0].content.parts[0].function_call.name
    functioncall_arg=response.candidates[0].content.parts[0].function_call.args
    print(functioncall)
    print(functioncall_arg)
    match functioncall:
        case "student_gpa":
            result=student_gpa(**functioncall_arg)
            print(result)
            response=model.models.generate_content(
            model="gemini-1.5-flash",
            contents=f" name {result.get('name')} semester {result.get('semester')} gpa {result.get('gpa')} make it human readable "
        )
            print(response.text)
        case "get_current_temperature":
            print(functioncall_arg)
            result=get_current_temperature(**functioncall_arg)
            print(result)
else:
    print("No function call found in the response.")
    print(response.text)