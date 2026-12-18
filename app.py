from utils import validate_review, clean_review

from chains import final_chain


review = input("Enter your review: ")


if not validate_review(review):

    print("Invalid Review")

else:

    cleaned_review = clean_review(review)

    result = final_chain.invoke({

        "review": cleaned_review

    })

    print("\n===== CUSTOMER ANALYSIS =====")

    print("Review:", result["original_review"])

    print("Sentiment:", result["sentiment"].sentiment)

    print("Emotion:", result["sentiment"].emotion)

    print("Categories:", result["complaints"].categories)

    print("Product Damaged:", result["complaints"].product_damage)

    print("Refund Requested:", result["complaints"].refund_requested)

    print("Summary:", result["summary"])

    print("Priority:", result["priority"])

    print("Department:", result["department"])

    print("\n===== SUGGESTED REPLY =====")

    print(result["suggested_reply"])

    print("\n===== BUSINESS RECOMMENDATION =====")

    print(result["recommendation"])
