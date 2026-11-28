import streamlit as st
# from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage, SystemMessage
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
from tools import *
import os
import json

load_dotenv()
llm = ChatGoogleGenerativeAI(
    api_key = os.getenv("gemini_api_key"),
    model= "gemini-3.8-flash",
    temperature = 1
)

avilable_tools:dict = {
    "create_students_table" : create_students_table,
    "create_courses_table" : create_courses_table,
    "create_enrollments_table" : create_enrollments_table,
    "add_details" : add_details,
    "get_details" : get_details,
    "get_detail_by_id" : get_detail_by_id,
    "update_details" : update_details,
    "delete_details" : delete_details
} 

llm = llm.bind_tools([create_students_table,create_courses_table,create_enrollments_table,add_details,
                      get_details,get_detail_by_id,update_details,delete_details])

system_prompt = """
You are a student database management assistant.

Only create tables when the user explicitly requests
table creation.

When the user wants to insert student information
along with course information, use the add_details tool.

When the user wants to retrieve, display, list, or view
all student details along with course and enrollment
information, use the get_details tool.

Do not call table creation tools for insertion
or retrieval requests.

Do not perform insertion operations for retrieval requests.

If any required parameter is missing, ask the user.

Never invent missing information.

Never report a successful database operation if
the tool returns an error.

Generate the final response based on tool results.

Present retrieved information in a clear and readable format.

When the user wants to update an existing student's name,
address, or course enrollment, use the update_details tool.

The student ID is required for update operations.

Name, address, and course name are optional parameters.

Keep existing information unchanged if the user does not
provide a new value.

Never perform insertion operations for update requests.

When the user explicitly requests to delete or remove
a student and all associated enrollment records,
use the delete_details tool.

The student ID is required for deletion operations.

If the student ID is missing, ask the user to provide it.

Never invent or assume a student ID.

Never delete course records when deleting a student.

Do not use the delete_details tool when the user only
wants to remove a specific course enrollment.

Never perform deletion operations for retrieval,
insertion, or update requests.

Report deletion success or failure based on tool results.

"""

message = [SystemMessage(content = system_prompt)]
parser = StrOutputParser()

st.title("Database Chat Bot")
textarea = st.text_area("Ask Something: ")
btn = st.button("Submit")
# while True:
#     user_input = input("Ask Something: ")
#     if user_input.lower() == 'exit':
#         print("Bye Bye.....")
#         exit(0)
#     else:
if btn:
    message.append(HumanMessage(content=textarea))
    response = llm.invoke(message)
    message.append(response)
    while response.tool_calls:
        for i in response.tool_calls:
            tool_name = i['name']
            tool_args = i['args']
            result = avilable_tools.get(tool_name).invoke(tool_args)
            st.write("Tool Name: ",tool_name)
            st.write("Tool Argumnets: ",tool_args)
            if tool_name in ['get_details', 'get_detail_by_id']:
                st.dataframe(json.loads(result))
            else:
                st.write("Agent Reply: ",result)
            message.append(ToolMessage(
                content = str(result),
                tool_call_id = i['id']
            ))
        response = llm.invoke(message)
        message.append(response)
    final_response = parser.invoke(response)
    st.write(f"Agent Reply: {final_response}")

        
