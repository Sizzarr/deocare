from fastapi import APIRouter
from schemas.models import RecommendRequest, ChatRequest
from services.nlp_service import detect_intent, recommend_products, get_table_info_answer, get_faq_answer
from routes.product_routes import get_products
from data.nlp_constants import BOT_ANSWERS

router = APIRouter()

@router.post("/recommend")
def recommend(request: RecommendRequest):
    products = get_products()
    results = recommend_products(
        query=request.query,
        products=products,
        min_score=2.0, # Hardcode default min_score untuk mengamankan dari request manipulasi
    )

    return {
        "query": request.query,
        "total_produk_dibandingkan": len(products),
        "total_hasil": len(results),
        "min_score": 2.0,
        "show_products": True,
        "results": results,
    }

@router.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    intent = detect_intent(message)

    if intent == "empty":
        return {
            "type": "fallback",
            "intent": intent,
            "message": "Tulis pertanyaan atau kebutuhan produk dulu ya.",
            "show_products": False,
            "products": [],
        }

    if intent == "greeting":
        return {
            "type": "chat",
            "intent": intent,
            "message": "Halo, aku Deo Assistant. Aku bisa bantu kamu memilih produk Deocare yang cocok sesuai kebutuhanmu.",
            "show_products": False,
            "products": [],
        }

    if intent == "thanks":
        return {
            "type": "chat",
            "intent": intent,
            "message": BOT_ANSWERS["thanks"],
            "show_products": False,
            "products": [],
        }

    if intent == "goodbye":
        return {
            "type": "chat",
            "intent": intent,
            "message": BOT_ANSWERS["goodbye"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_identity":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_identity"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_capability":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_capability"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_usage":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_usage"],
            "show_products": False,
            "products": [],
        }

    if intent == "about_brand":
        return {
            "type": "info",
            "intent": intent,
            "message": "Deocare 명반° adalah deodorant natural berbahan dasar tawas yang membantu mengurangi bau badan dan membuat tubuh tetap segar saat beraktivitas.",
            "show_products": False,
            "products": [],
        }

    if intent == "table_info":
        return {
            "type": "info",
            "intent": intent,
            "message": get_table_info_answer(message),
            "show_products": False,
            "products": [],
        }

    if intent == "faq":
        return {
            "type": "faq",
            "intent": intent,
            "message": get_faq_answer(message),
            "show_products": False,
            "products": [],
        }

    if intent == "recommendation":
        products = get_products()
        results = recommend_products(
            query=message,
            products=products,
            min_score=2.0,
        )

        if not results:
            return {
                "type": "clarification",
                "intent": intent,
                "message": "Aku belum menemukan produk yang cukup sesuai. Coba tulis lebih spesifik, misalnya deodoran murah, aroma lavender, tanpa aroma, atau untuk bau badan.",
                "show_products": False,
                "products": [],
            }

        return {
            "type": "recommendation",
            "intent": intent,
            "message": f"Aku menemukan {len(results)} produk Deocare yang sesuai dengan kebutuhanmu.",
            "show_products": True,
            "products": results,
        }

    return {
        "type": "fallback",
        "intent": intent,
        "message": "Aku belum menangkap kebutuhanmu. Coba tulis lebih spesifik, misalnya ingin deodorant murah, kulit sensitif, tidak suka wangi, atau ingin spray yang praktis.",
        "show_products": False,
        "products": [],
    }
