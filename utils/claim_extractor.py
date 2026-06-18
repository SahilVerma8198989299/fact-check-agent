import re

def extract_claims(text):
    text = text.replace("\n", " ")

    claims = []

    sentences = re.split(r'(?<=[.!?])\s+', text)

    for sentence in sentences:
        sentence = sentence.strip()

        if len(sentence) < 15:
            continue

        has_number = bool(re.search(r'\d', sentence))
        has_stat_word = bool(re.search(
            r'\b(percent|population|revenue|founded|launched|users|billion|million|trillion|km|year|years|active)\b',
            sentence,
            re.IGNORECASE
        ))

        if has_number or has_stat_word:
            claims.append(sentence)

    return list(dict.fromkeys(claims))[:20]