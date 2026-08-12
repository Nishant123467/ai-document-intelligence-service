
import json
from pathlib import Path

import faiss
import numpy as np


class VectorStore:

    def __init__(
        self,
        dimension: int = 384,
        index_path: str = "data/faiss.index",
        ids_path: str = "data/chunk_ids.json"
    ):

        self.dimension = dimension

        self.index_path = Path(index_path)
        self.ids_path = Path(ids_path)

        self.index_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.chunk_ids = []

        self._load()

    # =========================================================
    # LOAD
    # =========================================================

    def _load(self):

        if self.index_path.exists():

            self.index = faiss.read_index(
                str(self.index_path)
            )

        else:

            self.index = faiss.IndexFlatIP(
                self.dimension
            )

        if self.ids_path.exists():

            with open(
                self.ids_path,
                "r"
            ) as file:

                self.chunk_ids = json.load(file)

    # =========================================================
    # SAVE
    # =========================================================

    def _save(self):

        faiss.write_index(
            self.index,
            str(self.index_path)
        )

        with open(
            self.ids_path,
            "w"
        ) as file:

            json.dump(
                self.chunk_ids,
                file
            )

    # =========================================================
    # ADD
    # =========================================================

    def add(
        self,
        embedding: list[float],
        chunk_id: int
    ) -> None:

        vector = np.array(
            [embedding],
            dtype="float32"
        )

        faiss.normalize_L2(vector)

        self.index.add(vector)

        self.chunk_ids.append(
            chunk_id
        )

        self._save()

    # =========================================================
    # SEARCH
    # =========================================================

    def search(
        self,
        embedding: list[float],
        top_k: int = 5
    ):

        if self.index.ntotal == 0:

            return []

        vector = np.array(
            [embedding],
            dtype="float32"
        )

        faiss.normalize_L2(vector)

        top_k = min(
            top_k,
            self.index.ntotal
        )

        scores, indices = self.index.search(
            vector,
            top_k
        )

        results = []

        for score, index in zip(
            scores[0],
            indices[0]
        ):

            if index == -1:
                continue

            results.append({
                "chunk_id": self.chunk_ids[index],
                "score": float(score)
            })

        return results

    # =========================================================
    # DELETE CHUNK VECTOR
    # =========================================================

    def delete(
        self,
        chunk_id: int
    ) -> None:

        # Find FAISS position of the chunk
        if chunk_id not in self.chunk_ids:
            return

        delete_position = self.chunk_ids.index(
            chunk_id
        )

        # -----------------------------------------------------
        # If this is the only vector, create an empty index
        # -----------------------------------------------------

        if self.index.ntotal == 1:

            self.index = faiss.IndexFlatIP(
                self.dimension
            )

            self.chunk_ids = []

            self._save()

            return

        # -----------------------------------------------------
        # Reconstruct all existing vectors
        # -----------------------------------------------------

        vectors = self.index.reconstruct_n(
            0,
            self.index.ntotal
        )

        # Remove the vector at the target position
        vectors = np.delete(
            vectors,
            delete_position,
            axis=0
        )

        # Remove corresponding chunk ID
        self.chunk_ids.pop(
            delete_position
        )

        # -----------------------------------------------------
        # Rebuild FAISS index
        # -----------------------------------------------------

        self.index = faiss.IndexFlatIP(
            self.dimension
        )

        if len(vectors) > 0:

            vectors = np.asarray(
                vectors,
                dtype="float32"
            )

            self.index.add(
                vectors
            )

        # Save rebuilt index
        self._save()

