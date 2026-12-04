from .models import LoveLetterConfig, Photo, ReasonWhyILoveYou, HeartClickCount

DEFAULT_PHOTOS = [
    {
        "url": "photos/memory1.jpg",
        "caption": "Our first trip by the water",
        "date": "Spring 2023",
        "order": 1
    },
    {
        "url": "photos/memory2.jpg",
        "caption": "That sunset we promised never to forget",
        "date": "Summer 2023",
        "order": 2
    },
    {
        "url": "photos/memory3.jpg",
        "caption": "The evening we laughed until tears came",
        "date": "Autumn 2024",
        "order": 3
    },
    {
        "url": "photos/memory4.jpg",
        "caption": "Cozy hot chocolate on a rainy Sunday",
        "date": "Winter 2024",
        "order": 4
    },
    {
        "url": "photos/memory5.jpg",
        "caption": "Dancing in the kitchen when nobody was watching",
        "date": "Spring 2025",
        "order": 5
    },
    {
        "url": "photos/memory6.jpg",
        "caption": "Every adventure is sweeter with you",
        "date": "Always",
        "order": 6
    }
]

DEFAULT_REASONS = [
    {
        "icon": "✨",
        "title": "Your Contagious Laugh",
        "description": "The way your entire face lights up whenever something truly tickles your funny bone.",
        "order": 1
    },
    {
        "icon": "☕",
        "title": "Our Quiet Mornings",
        "description": "Sharing morning coffee in comfortable silence, knowing we understand each other without words.",
        "order": 2
    },
    {
        "icon": "🤝",
        "title": "Your Unfailing Kindness",
        "description": "How deeply and gently you care for everyone around you, always making people feel seen.",
        "order": 3
    },
    {
        "icon": "🌟",
        "title": "Your Big Dreams",
        "description": "Your fierce determination and the passion you pour into everything you set your heart on.",
        "order": 4
    },
    {
        "icon": "🌧️",
        "title": "Comfort in the Storms",
        "description": "The calm sanctuary you provide whenever the outside world gets overwhelming.",
        "order": 5
    },
    {
        "icon": "♾️",
        "title": "Simply Being You",
        "description": "Because out of eight billion souls on this earth, it was your heart mine fell hopelessly in love with.",
        "order": 6
    }
]

HEART_MILESTONES = {
    1: "You sent your first love spark! ♥",
    5: "5 loves! Feeling warmer already.",
    10: "10 loves! You make my heart flutter.",
    25: "25 loves! Sending you a million warm hugs.",
    50: "50 loves! That's a whole constellation of fondness.",
    100: "100 loves! You are my infinite favorite person!"
}


def get_milestone_message(count):
    message = HEART_MILESTONES.get(count, "")
    if not message and count > 0 and count % 10 == 0:
        message = f"You've sent {count} hearts! My heart is overflowing."
    return message


def ensure_seed_data():
    """Ensure baseline initial records exist so the page renders beautifully immediately."""
    config = LoveLetterConfig.get_solo()

    if not Photo.objects.exists():
        for p in DEFAULT_PHOTOS:
            Photo.objects.create(
                caption=p["caption"],
                date=p["date"],
                image_url=p["url"],
                order=p["order"]
            )

    if not ReasonWhyILoveYou.objects.exists():
        for r in DEFAULT_REASONS:
            ReasonWhyILoveYou.objects.create(
                icon=r["icon"],
                title=r["title"],
                description=r["description"],
                order=r["order"]
            )

    HeartClickCount.get_solo()
    return config


# Sample letter shown at /demo/ (Lovable's demo, built from the original seeded letter).
DEMO_LETTER = {
    "letterType": "LOVE",
    "recipientName": "Sarah",
    "senderName": "Alex",
    "anniversaryDate": "2023-02-14",
    "siteTitle": "A Love Letter for You ♥",
    "letter": {
        "title": "To the Love of My Life",
        "date": "Today and Everyday",
        "salutation": "My Dearest Darling,",
        "bodyParagraphs": [
            "From the very first moment our worlds intertwined, you introduced a quiet, luminous magic into my everyday life. "
            "Before you, days passed in simple rhythms; with you, every sunrise carries the promise of laughter, and every quiet evening feels like coming home.",
            "I adore the way your eyes crinkle when you genuinely laugh, the effortless comfort of our shared silences, and the way your hand fits so naturally into mine. "
            "You inspire me to be kinder, to dream larger, and to cherish the gentle, fleeting wonders of this world.",
            "No matter where the winding currents of life guide us, please know this certainty: my heart has found its anchor in you. "
            "Thank you for your warmth, your boundless patience, and for loving me just as I am.",
        ],
        "closing": "With all my love and devotion,",
        "signature": "Forever Yours",
    },
    "memories": [],
    "memoriesTitle": "Our Memories",
    "music": {"title": "Our Favorite Melody", "artist": "Acoustic Serenade", "url": ""},
    "reasons": [
        {"icon": r["icon"], "title": r["title"], "description": r["description"]}
        for r in DEFAULT_REASONS
    ],
    "welcomeHeading": "Hello, Sarah",
    "welcomeIntro": "I made something special, just for you. Take a deep breath, turn the sound on, and let's go on a little journey together.",
    "heartTarget": 12,
    "timeline": [
        {"icon": "☕", "dateLabel": "June 2023", "title": "We Met", "description": "At that little coffee shop on Main Street."},
        {"icon": "🌙", "dateLabel": "August 2023", "title": "Our First Date", "description": "Dinner, a long walk, and a goodnight I didn't want to end."},
        {"icon": "🌅", "dateLabel": "February 2024", "title": "Our First Trip", "description": "Sunsets by the water and too many photos."},
        {"icon": "💞", "dateLabel": "Today", "title": "Still Falling", "description": "Every day with you is my favorite chapter."},
    ],
    "questions": [
        {
            "question": "What do I love doing most with you?",
            "options": ["Watching movies", "Traveling", "Cooking", "All of the above"],
            "isQuiz": True,
            "correctIndex": 3,
            "correctFeedback": "Exactly! Everything is better with you.",
            "wrongFeedback": "Close... but it's all of them!",
        },
        {
            "question": "Where should our next trip be?",
            "options": ["Beach", "Mountains", "A big city", "Anywhere with you"],
            "isQuiz": False,
            "correctIndex": None,
            "correctFeedback": "",
            "wrongFeedback": "",
        },
    ],
    "finalHeading": "You Are My Forever",
    "finalMessage": "Thank you for every smile, every laugh and every moment. I love you more than words can say.",
}
