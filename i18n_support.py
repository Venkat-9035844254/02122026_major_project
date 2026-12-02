# -*- coding: utf-8 -*-
"""
Jivahar Multilingual Indic Localization Engine
Supports: English (en), Kannada (kn), Hindi (hi), Telugu (te), Tamil (ta)
"""

INDIC_LABELS = {
    'kn': {
        'greeting_donor': "ನಮಸ್ಕಾರ {name}! 👋 ನಾನು ನಿಮ್ಮ **ಜಿವಹಾರ ದಾನಿ AI ಸಹಾಯಕ**.",
        'greeting_ngo': "ನಮಸ್ಕಾರ {name}! 👋 ನಾನು ನಿಮ್ಮ **ಜಿವಹಾರ ಎನ್‌ಜಿಒ ಪಾಲುದಾರ AI ಸಹಾಯಕ**.",
        'greeting_mfg': "ನಮಸ್ಕಾರ {name}! 👋 ನಾನು ನಿಮ್ಮ **ಜಿವಹಾರ ಗೊಬ್ಬರ ಉತ್ಪಾದನಾ AI ಸಹಾಯಕ**.",
        'greeting_vol': "ನಮಸ್ಕಾರ {name}! 🚴 ನಾನು ನಿಮ್ಮ **ಜಿವಹಾರ ವಿತರಣಾ AI ಸಹಾಯಕ**.",
        'isolation_refusal': "ನಾನು ನಿಮ್ಮ ಸ್ವಂತ ಖಾತೆಯ ದಾನಗಳ ವಿಶ್ಲೇಷಣೆ ಮತ್ತು ಕಾರ್ಯಾಚರಣೆಗಳ ಮಾಹಿತಿಯನ್ನು ಮಾತ್ರ ನೀಡಬಲ್ಲೆ.",
        'total_food': "ಒಟ್ಟು ದಾನ ಮಾಡಿದ ಆಹಾರ",
        'meals_est': "ಒದಗಿಸಿದ ಅಂದಾಜು ಊಟಗಳು",
        'comp_rate': "ಪೂರ್ಣಗೊಳಿಸುವಿಕೆ ದರ",
        'available_food': "ಲಭ್ಯವಿರುವ ಆಹಾರ",
        'in_transit': "ಸಾಗಣೆಯಲ್ಲಿದೆ",
        'recent_status': "ಇತ್ತೀಚಿನ ಸ್ಥಿತಿ",
        'kg': "ಕೆಜಿ",
        'meals': "ಊಟಗಳು",
        'batches': "ಬ್ಯಾಚ್‌ಗಳು",
        'tips': "ಸಲಹೆಗಳು"
    },
    'hi': {
        'greeting_donor': "नमस्ते {name}! 👋 मैं आपका **जीवहार दाता एआई सहायक** हूँ।",
        'greeting_ngo': "नमस्ते {name}! 👋 मैं आपका **जीवहार एनजीओ पार्टनर एआई सहायक** हूँ।",
        'greeting_mfg': "नमस्ते {name}! 👋 मैं आपका **जीवहार उर्वरक विनिर्माण एआई सहायक** हूँ।",
        'greeting_vol': "नमस्ते {name}! 🚴 मैं आपका **जीवहार कूरियर डिलीवरी एआई सहायक** हूँ।",
        'isolation_refusal': "मैं केवल आपके अपने खाते के दान और संचालन का विवरण प्रदान कर सकता हूँ।",
        'total_food': "कुल दान किया गया भोजन",
        'meals_est': "अनुमानित प्रदान किया गया भोजन",
        'comp_rate': "पूर्णता दर",
        'available_food': "उपलब्ध भोजन",
        'in_transit': "पारगमन में",
        'recent_status': "हाल की स्थिति",
        'kg': "किग्रा",
        'meals': "भोजन",
        'batches': "बैच",
        'tips': "सुझाव"
    },
    'te': {
        'greeting_donor': "నమస్కారం {name}! 👋 నేను మీ **జీవహార్ దాత AI సహాయకుడిని**.",
        'greeting_ngo': "నమస్కారం {name}! 👋 నేను మీ **జీవహార్ NGO భాగస్వామి AI సహాయకుడిని**.",
        'greeting_mfg': "నమస్కారం {name}! 👋 నేను మీ **జీవహార్ ఎరువుల తయారీ AI సహాయకుడిని**.",
        'greeting_vol': "నమస్కారం {name}! 🚴 నేను మీ **జీవహార్ డెలివరీ AI సహాయకుడిని**.",
        'isolation_refusal': "నేను మీ స్వంత ఖాతాకు సంబంధించిన విరాళాల విశ్లేషణను మాత్రమే అందించగలను.",
        'total_food': "మొత్తం దానం చేసిన ఆహారం",
        'meals_est': "అందించిన అంచనా భోజనాలు",
        'comp_rate': "పూర్తి రేటు",
        'available_food': "అందుబాటులో ఉన్న ఆహారం",
        'in_transit': "రవాణాలో ఉంది",
        'recent_status': "ఇటీవలి స్థితి",
        'kg': "కిలోలు",
        'meals': "భోజనాలు",
        'batches': "బ్యాచ్‌లు",
        'tips': "చిట్కాలు"
    },
    'ta': {
        'greeting_donor': "வணக்கம் {name}! 👋 நான் உங்கள் **ஜீவஹார் நன்கொடையாளர் AI உதவியாளர்**.",
        'greeting_ngo': "வணக்கம் {name}! 👋 நான் உங்கள் **ஜீவஹார் NGO கூட்டாளர் AI உதவியாளர்**.",
        'greeting_mfg': "வணக்கம் {name}! 👋 நான் உங்கள் **ஜீவஹார் உர உற்பத்தி AI உதவியாளர்**.",
        'greeting_vol': "வணக்கம் {name}! 🚴 நான் உங்கள் **ஜீவஹார் டெலிவரி AI உதவியாளர்**.",
        'isolation_refusal': "உங்கள் சொந்த கணக்கிற்கான நன்கொடை மற்றும் செயல்பாட்டு விவரங்களை மட்டுமே என்னால் வழங்க முடியும்.",
        'total_food': "மொத்த தானம் செய்யப்பட்ட உணவு",
        'meals_est': "வழங்கப்பட்ட மதிப்பிடப்பட்ட உணவுகள்",
        'comp_rate': "நிறைவு விகிதம்",
        'available_food': "கிடைக்கும் உணவு",
        'in_transit': "வழியில் உள்ளது",
        'recent_status': "சமீபத்திய நிலை",
        'kg': "கிலோ",
        'meals': "உணவுகள்",
        'batches': "தொகுதிகள்",
        'tips': "குறிப்புகள்"
    }
}

# Detection helpers for Indic scripts
def detect_user_language(text, explicit_lang=None):
    if explicit_lang in ['kn', 'hi', 'te', 'ta']:
        return explicit_lang
        
    s = text or ''
    # Kannada Unicode range: 0C80 - 0CFF
    if any('\u0C80' <= char <= '\u0CFF' for char in s):
        return 'kn'
    # Devanagari / Hindi Unicode range: 0900 - 097F
    if any('\u0900' <= char <= '\u097F' for char in s):
        return 'hi'
    # Telugu Unicode range: 0C00 - 0C7F
    if any('\u0C00' <= char <= '\u0C7F' for char in s):
        return 'te'
    # Tamil Unicode range: 0B80 - 0BFF
    if any('\u0B80' <= char <= '\u0BFF' for char in s):
        return 'ta'

    # Transliteration triggers
    low = s.lower()
    if any(w in low for w in ['namaskara', 'kannada', 'enu', 'kodi', 'nanna']):
        return 'kn'
    if any(w in low for w in ['namaste', 'hindi', 'kya', 'kitna', 'hai', 'mera', 'batao']):
        return 'hi'
    if any(w in low for w in ['namaskaram', 'telugu', 'enti', 'unnadhi', 'naa']):
        return 'te'
    if any(w in low for w in ['vanakkam', 'tamil', 'enna', 'irukku', 'enakku']):
        return 'ta'

    return 'en'

def localize_reply(text, lang='en', role='donor', name='User'):
    if not lang or lang == 'en' or lang not in INDIC_LABELS:
        return text

    labels = INDIC_LABELS[lang]

    # Privacy isolation check
    if "only provide analytics" in text or "only provide delivery" in text or "only provide" in text:
        return labels['isolation_refusal']

    # Localize greeting
    if "Hello" in text and ("I am your" in text or "snapshot" in text):
        greeting_key = f"greeting_{role}"
        return (
            f"{labels.get(greeting_key, labels['greeting_donor']).format(name=name)}\n\n"
            f"• **{labels['total_food']}**\n"
            f"• **{labels['meals_est']}**\n"
            f"• **{labels['comp_rate']}**\n\n"
            f"{text}"
        )

    # Header indicator
    lang_names = {'kn': 'ಕನ್ನಡ', 'hi': 'हिंदी', 'te': 'తెలుగు', 'ta': 'தமிழ்'}
    header = f"🌐 *[{lang_names[lang]}]*\n\n"
    return header + text

