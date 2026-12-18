from llm import model
from pydantic import BaseModel,Field
from typing import Literal

class SentimentAnalysis(BaseModel):
    sentiment: Literal[
        "Positive",
        "Negative",
        "Neutral"
    ]= Field(description="Overall sentiment of customer review")
    emotion : Literal[
        "Happy",
        "Angry",
        "Frustrated",
        "Disappointed",
        "Satisfied",
        "Neutral"
    ] = Field(description="Primary emotion expressed by the customer")


# result = SentimentAnalysis(

#     sentiment="Negative",

#     emotion="Angry"

# )

# print(result.sentiment)

# print(result.emotion)

class ComplaintAnalysis(BaseModel):
    categories: list[Literal[
        "Delivery",
        "Product Quality",
        "Payment",
        "Packaging",
        "Customer Support",
        "Refund",
        "Other"
    ]]= Field(
        description="Complaint categories mention in review"
    )
    product_damage: bool = Field(description="Whether the product is damaged or not")

    refund_requested: bool = Field(description="Whether the customer requested for refund")

    duplicate_payment: bool = Field(description="Whether the cutomer mentions being charged twice")

    