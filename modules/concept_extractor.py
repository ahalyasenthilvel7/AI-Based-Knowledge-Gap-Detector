
import spacy

nlp = spacy.load("en_core_web_sm")


def extract_concepts(text):

    doc = nlp(text)

    concepts = set()

    # Extract named entities
    for entity in doc.ents:
        if len(entity.text.strip()) > 2:
            concepts.add(entity.text.strip())

    # Extract important noun phrases
    for chunk in doc.noun_chunks:
        phrase = chunk.text.strip()

        if len(phrase.split()) <= 5:
            if len(phrase) > 2:
                concepts.add(phrase)

    return sorted(concepts)
