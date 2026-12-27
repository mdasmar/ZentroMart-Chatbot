from huggingface_hub import snapshot_download
from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter
from src.embeddings import ROOT, MODEL_DIR, MODEL_FILE, open_store

def split_metadata(text_file):
    parts=text_file.split("---",2)

    metadata=parts[1]
    markdown=parts[2]

    meta={}
    for line in metadata.splitlines():
        if ":" not in line:
            continue
        key,value=line.split(":",1)
        meta[key.strip()]=value.strip()

    return meta,markdown

def knowledge_doc():
    splitter=MarkdownHeaderTextSplitter(
        headers_to_split_on=[("##", "section")],
        strip_headers=False,
    )
    docs=[]
    for file in sorted((ROOT / "kb").glob("*.md")):
        text=file.read_text(encoding="utf-8")
        metadata,markdown=split_metadata(text)
        for sec in splitter.split_text(markdown):
            heading = sec.metadata.get("section")
            if heading is None:
                continue
            sec_id,sec_title=heading[1:].split("]",1)
            sec_title=sec_title.strip()

            docs.append(
                Document(
                    page_content=sec.page_content,
                    metadata={
                        **metadata,
                        "source_file": file.name,
                        "section_id": sec_id,
                        "section_title": sec_title,
                    },
                )
            )

    return docs

def chroma_index():
    docs=knowledge_doc()
    doc_ids=[]
    for doc in docs:
        doc_id=doc.metadata['doc_id']
        sec_id=doc.metadata['section_id']

        doc_ids.append(f"{doc_id}::{sec_id}")

    if not docs or len(set(doc_ids)) != len(docs):
        raise ValueError("Expected non-empty KB with unique document and section IDs")
    snapshot_download(
        "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        revision="e8f8c211226b894fcb81acc59f3b34ba3efd5f42",
        local_dir=MODEL_DIR,
        allow_patterns=["sentencepiece.bpe.model", MODEL_FILE],
    )
    store = open_store(create=True)
    previous = set(store.get(include=[])["ids"])
    store.add_documents(documents=docs, ids=doc_ids)
    stale = previous.difference(doc_ids)
    if stale:
        store.delete(ids=list(stale))
    if set(store.get(include=[])["ids"]) != set(doc_ids):
        raise RuntimeError("Chroma index verification failed")
    print(f"Indexed {len(docs)} sections from {len(set(d.metadata['source_file'] for d in docs))} files")


if __name__=="__main__":
    chroma_index()
    
