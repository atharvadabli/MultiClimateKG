"""Small FAISS compatibility shim for environments without faiss-cpu."""
from pathlib import Path
import pickle
import numpy as np
METRIC_INNER_PRODUCT = 0
def normalize_L2(matrix):
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    matrix[:] = matrix / np.where(norms == 0.0, 1.0, norms)
class _HNSW:
    efConstruction = 0
    efSearch = 0
class IndexHNSWFlat:
    def __init__(self, dimension, connectivity, metric):
        self.d = dimension
        self.hnsw = _HNSW()
        self._vectors = np.empty((0, dimension), dtype=np.float32)
    @property
    def ntotal(self):
        return len(self._vectors)
    def add(self, matrix):
        self._vectors = np.vstack((self._vectors, np.asarray(matrix, dtype=np.float32)))
    def search(self, query, top_k):
        if not self.ntotal or top_k <= 0:
            return np.empty((len(query), 0), dtype=np.float32), np.empty((len(query), 0), dtype=np.int64)
        scores = np.asarray(query, dtype=np.float32) @ self._vectors.T
        order = np.argsort(-scores, axis=1)[:, :top_k]
        return np.take_along_axis(scores, order, axis=1), order
def write_index(index, path):
    with Path(path).open("wb") as handle:
        pickle.dump(index, handle)
def read_index(path):
    with Path(path).open("rb") as handle:
        return pickle.load(handle)
