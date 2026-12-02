
from sentence_transformers import SentenceTransformer

# 1. Load the multilingual model
model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)


sentences = [
    "The door is locked.",
    "The door is open.",
    "Your quest is complete.",
    "Welcome back.",
    "The entrance is shut."
]

embeddings = model.encode(sentences)

print("Number of sentences:", len(embeddings))
print("Dimensions per sentence:", len(embeddings[0]))

