
from sentence_transformers import SentenceTransformer, util

# load the multilingual model
model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# example translation memory
sentences = [
    "The door is locked.",
    "The door is open.",
    "Your quest is complete.",
    "Welcome back."
]

# encode the stored sentences
embeddings = model.encode(
    sentences,
    convert_to_tensor=True
)

query = "The entrance is shut."

# encode the search query
query_embedding = model.encode(
    query,
    convert_to_tensor=True
)

# calculate cosine similarities
similarities = util.cos_sim(
    query_embedding,
    embeddings
)[0]

# sort results from most to least similar
ranked_results = similarities.argsort(descending=True)

# display results
print("\nSemantic search results:")

for index in ranked_results:
    score = similarities[index].item()

    print(
        f"{score:.4f} | {sentences[index]}"
    )

