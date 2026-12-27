from pathlib import Path

import numpy as np
import onnxruntime as ort
from langchain_chroma import Chroma
from langchain_core.embeddings import Embeddings
from sentencepiece import SentencePieceProcessor

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "embedding_model"
MODEL_FILE = "onnx/model_quint8_avx2.onnx"


class MiniLM(Embeddings):
    def __init__(self):
        options = ort.SessionOptions()
        options.intra_op_num_threads = 1
        options.inter_op_num_threads = 1
        options.enable_cpu_mem_arena = False
        options.add_session_config_entry("session.disable_prepacking", "1")
        self.session = ort.InferenceSession(
            str(MODEL_DIR / MODEL_FILE), options, providers=["CPUExecutionProvider"]
        )
        self.tokenizer = SentencePieceProcessor(
            model_file=str(MODEL_DIR / "sentencepiece.bpe.model")
        )

    def embed_query(self, text):
        # XLM-R reserves 0/1/2/3 for BOS, padding, EOS and unknown.
        pieces = self.tokenizer.encode(text.replace("\n", " "))[:126]
        ids = [0, *(piece + 1 if piece else 3 for piece in pieces), 2]
        inputs = {
            "input_ids": np.array([ids], dtype=np.int64),
            "attention_mask": np.ones((1, len(ids)), dtype=np.int64),
            "token_type_ids": np.zeros((1, len(ids)), dtype=np.int64),
        }
        # MiniLM uses mean pooling. Single unpadded inputs have no padding to mask.
        hidden = self.session.run(None, inputs)[0]
        return hidden[0].mean(axis=0).tolist()

    def embed_documents(self, texts):
        return [self.embed_query(text) for text in texts]


def open_store(*, create=False):
    return Chroma(
        collection_name="zentromart_kb_int8",
        persist_directory=str(ROOT / "chroma_db"),
        embedding_function=MiniLM(),
        create_collection_if_not_exists=create,
    )
