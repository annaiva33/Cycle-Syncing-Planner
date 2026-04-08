import random

RECOMMENDATIONS = {
    "Menstrual": {
        "emoji": "🌸",
        "color": "#E53E3E",
        "energy_level": "Low",
        "mood": "Introspective",
        "domains": {
            "Workload": "Light cognitive load, reflective work, reviewing progress, administrative tasks.",
            "Social_Life": "Rest, solitude, or close social circles.",
            "Romantic": "Low libido; self-care and rest preferable.",
            "Travel": "Minimize strenuous travel; recovery time ideal.",
            "Wellness": "Gentle exercise (yoga, walking), iron-rich foods."
        },
        "daily_tips": [
            "Prioritize rest and recovery",
            "Journal or reflect on the past cycle",
            "Nourish yourself with iron-rich foods",
            "Take a gentle walk",
            "Practice gentle stretching or yin yoga"
        ]
    },
    "Follicular": {
        "emoji": "🌼",
        "color": "#D69E2E",
        "energy_level": "Rising",
        "mood": "Optimistic, Energetic",
        "domains": {
            "Workload": "Tackle high-focus projects, creative problem-solving, brainstorming.",
            "Social_Life": "Best period for networking, public speaking, collaboration.",
            "Romantic": "Increased attraction, confidence, libido.",
            "Travel": "Excellent phase for exploration and social travel.",
            "Wellness": "High-intensity workouts (HIIT, cardio)."
        },
        "daily_tips": [
            "Schedule important meetings or presentations",
            "Start new creative projects",
            "Network and make new connections",
            "Try high-intensity training",
            "Practice public speaking"
        ]
    },
    "Ovulatory": {
        "emoji": "🌕",
        "color": "#F6AD55",
        "energy_level": "Peak",
        "mood": "Confident, Social, Empathetic",
        "domains": {
            "Workload": "Public-facing roles, negotiations, presentations.",
            "Social_Life": "Peak sociability — group events, networking.",
            "Romantic": "Highest libido and confidence.",
            "Travel": "Good for social or work travel.",
            "Wellness": "Moderate–high intensity training."
        },
        "daily_tips": [
            "Schedule your most important presentations",
            "Plan social events and gatherings",
            "Try strength training or intense cardio",
            "Focus on collaborative projects",
            "Build new professional relationships"
        ]
    },
    "Luteal": {
        "emoji": "🍂",
        "color": "#9F7AEA",
        "energy_level": "Declining",
        "mood": "Introspective, Detail-Oriented",
        "domains": {
            "Workload": "Early: strategic planning, detail-oriented. Late: routine, low-stress.",
            "Social_Life": "Early: nurturing relationships. Late: self-care, reduced exposure.",
            "Romantic": "Early: emotional closeness. Late: practice self-awareness.",
            "Travel": "Short, restorative getaways.",
            "Wellness": "Low-impact workouts (yoga, pilates)."
        },
        "daily_tips": [
            "Focus on detail-oriented work and planning",
            "Plan quality time with loved ones",
            "Practice low-impact exercise like yoga",
            "Ensure adequate sleep and hydration",
            "Prioritize self-care rituals"
        ]
    }
}

def get_phase_recommendations(phase_name):
    return RECOMMENDATIONS.get(phase_name, {})

def get_all_recommendations():
    return RECOMMENDATIONS

def get_daily_tip(phase_name):
    recommendations = get_phase_recommendations(phase_name)
    tips = recommendations.get('daily_tips', [])
    return random.choice(tips) if tips else "Focus on self-care today."
