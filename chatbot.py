import json
import random
import re
from datetime import datetime

BOT_NAME = "TechBuddy"
EXIT_WORDS = {"bye", "exit", "quit", "goodbye"}
FAQ_FILE = "faq.json"  # optional: downloaded sample FAQ dataset

# Rule-based intents: (name, regex patterns, responses)
INTENTS = [
    ("greeting",
     [r"\b(hi|hello|hey|hii|good (morning|afternoon|evening))\b"],
     ["Hello! How can I help you today?", "Hi there! What can I do for you?"]),
    ("how_are_you",
     [r"\bhow are you\b", r"\bhow('s| is) it going\b"],
     ["I'm doing great, thanks for asking! How can I help?"]),
    ("hours",
     [r"\b(hours?|timings?|open|opening|close|closing|schedule)\b"],
     ["We are open Monday to Saturday, 9:00 AM - 6:00 PM. Closed on Sundays."]),
    ("contact",
     [r"\b(contact|phone|call|email|mail|reach|support)\b"],
     ["You can reach us at support@example.com or call +91-00000-00000."]),
    ("location",
     [r"\b(where|location|address|located)\b"],
     ["We are located at 123 Tech Park, Hyderabad, India."]),
    ("price",
     [r"\b(price|prices|pricing|cost|costs|how much|fee|fees|plan|plans)\b"],
     ["Our plans: Basic - Rs.499/month, Pro - Rs.999/month, Enterprise - custom pricing."]),
    ("product",
     [r"\b(product|products|service|services|offer|offers|sell)\b"],
     ["We offer AI automation tools, chatbots and custom Python solutions."]),
    ("refund",
     [r"\b(refund|return|cancel|cancellation|money back)\b"],
     ["We offer a 7-day refund policy. Write to support@example.com with your order ID."]),
    ("shipping",
     [r"\b(ship|shipping|delivery|deliver|track|tracking)\b"],
     ["Delivery takes 3-5 business days. You'll get a tracking link by email."]),
    ("payment",
     [r"\b(pay|payment|payments|upi|card|credit|debit)\b"],
     ["We accept UPI, credit/debit cards and net banking."]),
    ("thanks",
     [r"\b(thanks|thank you|thx|ty)\b"],
     ["You're welcome! Anything else I can help with?"]),
    ("name",
     [r"\b(your name|who are you|what are you)\b"],
     [f"I'm {BOT_NAME}, a rule-based assistant built with Python."]),
    ("time",
     [r"\b(time|date|day|today)\b"],
     [None]),  # dynamic response (handled below)
    ("help",
     [r"\b(help|options|menu|what can you do)\b"],
     ["I can help with: business hours, prices, products, location, contact, "
      "refunds, shipping and payments. Just ask!"]),
]

FALLBACKS = [
    "Sorry, I didn't understand that. Try asking about hours, prices or products.",
    "Hmm, I'm not sure about that. Type 'help' to see what I can do.",
    "I couldn't find an answer. Could you rephrase your question?",
]


def normalize(text: str) -> str:
    """Lowercase, strip whitespace and remove extra punctuation/spaces."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def load_faq(path: str = FAQ_FILE):
    """Load optional JSON FAQ: list of {question, answer} or {question: answer}."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []
    if isinstance(data, dict):
        data = [{"question": k, "answer": v} for k, v in data.items()]
    faqs = []
    for item in data if isinstance(data, list) else []:
        if isinstance(item, dict):
            q = item.get("question") or item.get("q")
            a = item.get("answer") or item.get("a")
            if q and a:
                faqs.append((set(normalize(q).split()), a))
    return faqs


def match_faq(text: str, faqs, threshold: float = 0.5):
    """Keyword-overlap match against the JSON FAQ dataset (confidence check)."""
    words = set(text.split())
    best, best_score = None, 0.0
    for q_words, answer in faqs:
        if not q_words:
            continue
        score = len(words & q_words) / len(q_words)
        if score > best_score:
            best, best_score = answer, score
    return best if best_score >= threshold else None


def detect_intents(text: str):
    """Return ALL matching intents (multi-intent recognition)."""
    found = []
    for name, patterns, responses in INTENTS:
        if any(re.search(p, text) for p in patterns):
            found.append((name, responses))
    return found


def respond(text: str, faqs, state: dict) -> str:
    clean = normalize(text)
    if not clean:
        return "Please type something so I can help."

    intents = detect_intents(clean)
    if intents:
        parts = []
        for name, responses in intents:
            if name == "time":
                parts.append(datetime.now().strftime("It's %A, %d %B %Y, %I:%M %p."))
            else:
                parts.append(random.choice(responses))
        state["last_intent"] = intents[-1][0]
        state["fallbacks"] = 0
        return "\n".join(parts)

    faq_answer = match_faq(clean, faqs)
    if faq_answer:
        state["fallbacks"] = 0
        return faq_answer

    # Fallback (graceful, escalates after repeated misses)
    state["fallbacks"] += 1
    if state["fallbacks"] >= 3:
        state["fallbacks"] = 0
        return ("I'm still not getting it. Please contact support@example.com "
                "and a human will help you.")
    return random.choice(FALLBACKS)


def chat():
    faqs = load_faq()
    # Conversational state: greeting -> intent identification -> resolution -> exit
    state = {"stage": "greeting", "last_intent": None, "fallbacks": 0}

    print("=" * 50)
    print(f" {BOT_NAME} - Customer Support Assistant")
    print(" Type 'help' for options, or 'bye' to exit.")
    print("=" * 50)
    print(f"{BOT_NAME}: Hello! Welcome. How can I help you today?")
    state["stage"] = "intent"

    while True:
        try:
            user = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{BOT_NAME}: Goodbye! Have a great day!")
            break

        if normalize(user) in EXIT_WORDS:
            state["stage"] = "exit"
            print(f"{BOT_NAME}: Goodbye! Have a great day!")
            break

        reply = respond(user, faqs, state)
        state["stage"] = "resolution" if state["last_intent"] else "intent"
        print(f"{BOT_NAME}: {reply}")


if __name__ == "__main__":
    chat()
