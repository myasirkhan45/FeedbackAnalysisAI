def validate_review(review):
    if not isinstance(review,str):
        return False
    if not review.strip():
        return False

    word_count = len(review.split())

    if word_count < 3 or word_count > 500:
        return False

    return True

def clean_review(review):
    words = review.split()
    cleaned_review = " ".join(words)

    return cleaned_review 

def calculate_priority(data):
    sentiment = data["sentiment"].sentiment
    complaints = data["complaints"]

    if (complaints.product_damage
        or complaints.refund_requested
        or complaints.duplicate_payment
        or len(complaints.categories) >=3 ):

        return "High"
    if ( sentiment in ["Negative","Neutral"]
        or  complaints.categories):
        return "Medium"

    return "Low"

def assign_department(data):
    complaints = data["complaints"]
    categories = complaints.categories

    if (
        complaints.duplicate_payment or
        complaints.refund_requested or
        "Payment" in categories or
        "Refund" in categories
    ):
        return "Finance"
    
    if (
        complaints.product_damage or
        "Product Quality" in categories 
    ):
        return "Quality Assurance"
    if (
        "Delivery" in categories or
        "Packaging" in categories
    ):
        return "Logistics"

    if categories or data["sentiment"].sentiment != "Positive":
        return "Customer Support"

    return "Customer Relations"



    
