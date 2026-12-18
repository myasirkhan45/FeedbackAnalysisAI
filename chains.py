from llm import model
from schemas import SentimentAnalysis,ComplaintAnalysis
from prompts import sentiment_prompt,summary_prompt,complaint_prompt,high_priority_prompt,medium_priority_prompt,low_priority_prompt,recommendation_prompt
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel,RunnableLambda,RunnablePassthrough,RunnableBranch
from utils import calculate_priority,assign_department

structured_model = model.with_structured_output(SentimentAnalysis)

# result = structured_model.invoke("The product is terrible i am very angry")

# print(result.sentiment)
# print(result.emotion)

sentiment_model = model.with_structured_output(
    SentimentAnalysis
)

sentiment_chain = sentiment_prompt | sentiment_model

complaint_model = model.with_structured_output(
    ComplaintAnalysis
)

complaint_chain = complaint_prompt | complaint_model

summary_chain = (
    summary_prompt | model | StrOutputParser()
)

# result = summary_chain.invoke({
#     "review": """
#     My laptop arrived five days late
#     and it has a broken screen.
#     I want a refund immediately.
#     """
# })
# print(result)

analysis_chain = RunnableParallel(
    sentiment = sentiment_chain,
    complaints = complaint_chain,
    summary = summary_chain,

    original_review = RunnableLambda(
        lambda x : x["review"]
    )
)


decision_chain = (
    analysis_chain
    | RunnablePassthrough.assign(
        priority = RunnableLambda(calculate_priority),
        department = RunnableLambda(assign_department)
    )
)


# result = decision_chain.invoke({
#     "review": """
#     My phone arrived late with a broken screen.
#     I want a refund immediately.
#     """
# })
# print(result)

high_priority = (
    high_priority_prompt | model | StrOutputParser()
)
medium_priority = (
    medium_priority_prompt | model | StrOutputParser()
)
low_priority = (
    low_priority_prompt | model | StrOutputParser()
)

# def select_response(data):
#     if data["priority"] == "High":
#         return high_priority.invoke(data)
#     elif data["priority"] == "Medium":
#         return medium_priority.invoke(data)
#     else:
#         return low_priority.invoke(data)

response_branch = RunnableBranch(

    (
        lambda x: x["priority"] == "High",

        high_priority
    ),

    (
        lambda x: x["priority"] == "Medium",

        medium_priority
    ),

    low_priority

)

# chain = decision_chain | response_branch

response_chain = (
    decision_chain 
    | RunnablePassthrough.assign(
        suggested_reply = response_branch
    )
)

recommendation_chain = (

    recommendation_prompt

    | model

    | StrOutputParser()

)

final_chain = (
    decision_chain 
    | RunnablePassthrough.assign(
        suggested_reply = response_branch,
        recommendation = recommendation_chain
    )
)
