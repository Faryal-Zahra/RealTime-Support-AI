from langchain.schema import Document
from langchain_pinecone import PineconeVectorStore
import time

# Sample FAQs - extend with your own company data
FAQS = [
    {
        "question": "What is your return policy?",
        "answer": "We offer a 30-day return policy for all products. Items must be unused and in original packaging. To initiate a return, contact support@company.com or call 1-800-SUPPORT."
    },
    {
        "question": "How do I track my order?",
        "answer": "You can track your order by visiting our website and entering your order number in the 'Track Order' section. You'll receive email updates at each shipping milestone. Tracking info is available 24 hours after dispatch."
    },
    {
        "question": "What payment methods do you accept?",
        "answer": "We accept Visa, MasterCard, American Express, PayPal, Apple Pay, Google Pay, and bank transfers. All transactions are secured with 256-bit SSL encryption."
    },
    {
        "question": "How long does shipping take?",
        "answer": "Standard shipping takes 5-7 business days. Express shipping (2-3 days) is available for an extra fee. Free standard shipping on orders over $50. International shipping takes 10-15 business days."
    },
    {
        "question": "How do I cancel my order?",
        "answer": "Orders can be cancelled within 2 hours of placement. After that, the order may have already been processed. Contact us immediately at support@company.com with your order number to request cancellation."
    },
    {
        "question": "Is my personal information secure?",
        "answer": "Yes, we take data privacy seriously. We use industry-standard SSL encryption, never sell your data to third parties, and comply with GDPR and CCPA regulations. You can request deletion of your data at any time."
    },
    {
        "question": "Do you offer customer support 24/7?",
        "answer": "Our AI chatbot is available 24/7. Human support agents are available Monday-Friday, 9 AM - 6 PM EST. For urgent issues, use the priority support channel in your account dashboard."
    },
    {
        "question": "How do I reset my password?",
        "answer": "Click 'Forgot Password' on the login page, enter your email, and you'll receive a reset link within 5 minutes. If you don't receive it, check your spam folder or contact support."
    },
    {
        "question": "Can I change my delivery address after ordering?",
        "answer": "Address changes are possible within 1 hour of placing the order. After that, the order is typically in processing. Contact us ASAP via live chat or email for urgent address changes."
    },
    {
        "question": "Do you offer discounts or loyalty programs?",
        "answer": "Yes! We have a loyalty program where you earn 1 point per dollar spent. 100 points = $5 off. We also offer 10% off for first-time customers and seasonal promotions. Subscribe to our newsletter for exclusive deals."
    },
    {
        "question": "What should I do if I received a damaged product?",
        "answer": "We're sorry to hear that! Please take photos of the damaged item and packaging, then email them to support@company.com within 48 hours of delivery. We'll send a replacement or issue a full refund within 3-5 business days."
    },
    {
        "question": "How do I create an account?",
        "answer": "Click 'Sign Up' on our homepage, enter your email and create a password. You can also sign up with your Google or Facebook account for faster registration. Account creation is free."
    },
    {
        "question": "What is the warranty on your products?",
        "answer": "All our products come with a 1-year manufacturer warranty covering defects. Extended 3-year warranties are available at checkout for an additional fee. Warranty does not cover accidental damage or normal wear and tear."
    },
    {
        "question": "How can I contact customer support?",
        "answer": "You can reach us via: Email: support@company.com | Phone: 1-800-SUPPORT (Mon-Fri 9AM-6PM EST) | Live Chat on our website | This AI chatbot (24/7). Average response time is under 2 hours during business hours."
    },
    {
        "question": "Can I exchange a product?",
        "answer": "Yes! Exchanges are accepted within 30 days of purchase. The item must be in original condition. Visit our website to start an exchange or contact support. We'll cover return shipping for exchanges."
    }
]


def load_faqs_to_pinecone(pc_client, index_name: str, embeddings):
    """Load FAQ documents into Pinecone vector store."""
    print("Loading FAQs into Pinecone...")

    documents = []
    for i, faq in enumerate(FAQS):
        combined_text = f"Q: {faq['question']}\nA: {faq['answer']}"
        doc = Document(
            page_content=combined_text,
            metadata={
                "source": "faq",
                "question": faq["question"],
                "doc_id": str(i)
            }
        )
        documents.append(doc)

    # Wait for index to be ready
    time.sleep(2)

    # Add to Pinecone
    vectorstore = PineconeVectorStore(
        index_name=index_name,
        embedding=embeddings
    )
    vectorstore.add_documents(documents)
    print(f"✅ Loaded {len(documents)} FAQ entries into Pinecone.")
