"""Seed the knowledge base with GlowUp Salon & Spa info."""

import asyncio
import sys
from pathlib import Path

# Allow running from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.database import get_db, close_db
from backend.services.knowledge_service import create_knowledge_entry
from backend.models import KnowledgeEntryCreate

SEED_DATA = [
    {
        "question": "What are your hours?",
        "answer": "We're open Monday-Friday 9 AM to 7 PM, Saturday 9 AM to 5 PM, and closed on Sundays.",
    },
    {
        "question": "Where are you located?",
        "answer": "We're located at 456 Oak Avenue, Suite 12, downtown Westfield. There's free parking in the lot behind the building.",
    },
    {
        "question": "What services do you offer?",
        "answer": "We offer haircuts, coloring, highlights, balayage, blowouts, keratin treatments, perms, updos, beard trims, manicures, pedicures, facials, and waxing.",
    },
    {
        "question": "How much is a haircut?",
        "answer": "Women's haircut starts at $45, men's haircut at $30, and children's (under 12) at $20. Prices vary by stylist experience level.",
    },
    {
        "question": "How much is coloring?",
        "answer": "Single-process color starts at $75, partial highlights at $95, full highlights at $130, and balayage at $150+. A consultation is recommended for custom color work.",
    },
    {
        "question": "Who are your stylists?",
        "answer": "Our team includes Maria (owner, 15 years experience, specializes in color), Jake (senior stylist, men's cuts and fades), Priya (balayage specialist), and Sam (nail technician and esthetician).",
    },
    {
        "question": "How do I book an appointment?",
        "answer": "You can book by calling us at (555) 234-5678, through our website at glowupsalon.com/book, or just walk in! We recommend booking in advance for weekend appointments.",
    },
    {
        "question": "What is your cancellation policy?",
        "answer": "We ask for 24-hour notice for cancellations. Late cancellations or no-shows may be charged a $25 fee. We understand emergencies happen and handle those on a case-by-case basis.",
    },
    {
        "question": "Do you accept walk-ins?",
        "answer": "Yes, we accept walk-ins based on availability! Weekday afternoons tend to have the most openings. For guaranteed availability, we recommend booking ahead.",
    },
    {
        "question": "What products do you use?",
        "answer": "We use Redken, Pureology, and Moroccan Oil product lines. All products used during services are available for purchase at the salon.",
    },
    {
        "question": "Do you offer gift cards?",
        "answer": "Yes! Gift cards are available in any amount, both physical and digital. You can purchase them at the salon or on our website.",
    },
    {
        "question": "What payment methods do you accept?",
        "answer": "We accept cash, all major credit cards, Apple Pay, Google Pay, and Venmo.",
    },
]


async def seed():
    await get_db()
    count = 0
    for item in SEED_DATA:
        await create_knowledge_entry(
            KnowledgeEntryCreate(
                question=item["question"],
                answer=item["answer"],
                source="seed",
            )
        )
        count += 1
    await close_db()
    print(f"Seeded {count} knowledge base entries.")


if __name__ == "__main__":
    asyncio.run(seed())
