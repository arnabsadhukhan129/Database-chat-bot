from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.messages import AIMessage, ToolMessage, HumanMessage, SystemMessage
from tools import *
from dotenv import load_dotenv
import os

load_dotenv()
llm = ChatOpenAI(
    api_key = os.getenv("OPENAI_API_KEY"),
    model = "gpt-4.1-mini",
    temperature = 1
)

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

messages = [SystemMessage(content = system_prompt)]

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

llm = llm.bind_tools([create_students_table,create_courses_table,create_enrollments_table,
                      add_details,get_details,get_detail_by_id, update_details,delete_details])

parser = StrOutputParser()
while True:
    user_input = input("Ask Something : ")
    if user_input.lower() in ['exit']:
        print("Thank You")
        exit(0)
    else:
        messages.append(HumanMessage(content=user_input))
        response = llm.invoke(messages)
        if response.tool_calls:
            messages.append(response)
            for i in response.tool_calls:
                tool_name = i['name']
                tool_args = i['args']
                result = avilable_tools.get(tool_name).invoke(tool_args)
                print(f"Agent Reply: {tool_name}")
                print(f"Agent Reply: {tool_args}")
                print(f"Agent Reply: {result}")
                messages.append(ToolMessage(
                    content = str(result),
                    tool_call_id = i['id']
                ))
        else:
            final_response = parser.invoke(response)
            print(f"Agent Reply: {final_response}")
