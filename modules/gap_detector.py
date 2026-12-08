
from sentence_transformers import SentenceTransformer, util


# Load semantic embedding model
model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)


def detect_gaps(sections, knowledge_base):

    concepts = knowledge_base["concepts"]

    section_texts = [
        section["content"]
        for section in sections
    ]

    if not section_texts:
        return []

    section_embeddings = model.encode(
        section_texts,
        convert_to_tensor=True
    )

    results = []

    for concept in concepts:

        description = concept["description"]

        concept_embedding = model.encode(
            description,
            convert_to_tensor=True
        )

        scores = util.cos_sim(
            concept_embedding,
            section_embeddings
        )[0]

        best_score = float(scores.max())
        best_index = int(scores.argmax())

        if best_score < 0.35:
            status = "Missing"

        elif best_score < 0.55:
            status = "Shallow"

        else:
            status = "Covered"

        results.append({
            "concept": concept["name"],
            "similarity": round(best_score, 3),
            "status": status,
            "section": sections[best_index]["heading"],
            "description": description,
            "prerequisites": concept.get(
                "prerequisites", []
            )
        })

    return results
