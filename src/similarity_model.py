from sklearn.metrics.pairwise import cosine_similarity
import pandas as pd

def compute_similarity(matrix):
    similarity = cosine_similarity(matrix.T)   # Transpose to get item-item similarity


    similarity_df = pd.DataFrame(
        similarity,
        index=matrix.columns,
        columns=matrix.columns
    )

    return similarity_df
