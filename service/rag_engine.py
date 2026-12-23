import os
import glob
from sentence_transformers import SentenceTransformer
import chromadb

class JiulongRAGEngine:
    def __init__(self, notes_dir="/tmp/chenguang_processed_notes", db_path="/root/jiulong-bazi-mcp/data/chroma_db"):
        self.notes_dir = notes_dir
        self.db_path = db_path
        self.model_name = "shibing624/text2vec-base-chinese"
        self.encoder = None
        self.client = None
        self.collection = None

    def initialize(self):
        print(f"Initializing embedding model: {self.model_name}...")
        self.encoder = SentenceTransformer(self.model_name)
        
        os.makedirs(self.db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.db_path)
        self.collection = self.client.get_or_create_collection(name="jiulong_bazi_notes")
        
        if self.collection.count() == 0:
            print("Ingesting processed notes into ChromaDB...")
            self._ingest_notes()
        else:
            print(f"Loaded existing vector store with {self.collection.count()} chunks.")

    def _ingest_notes(self):
        txt_files = glob.glob(os.path.join(self.notes_dir, "*.txt"))
        documents = []
        metadatas = []
        ids = []
        
        chunk_id = 0
        for filepath in txt_files:
            filename = os.path.basename(filepath)
            lesson_name = os.path.splitext(filename)[0]
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
                
            paragraphs = text.split("

")
            for p in paragraphs:
                p = p.strip()
                if len(p) > 20:
                    documents.append(p)
                    metadatas.append({"lesson": lesson_name, "source": filename})
                    ids.append(f"chunk_{chunk_id}")
                    chunk_id += 1

        if documents:
            batch_size = 64
            for i in range(0, len(documents), batch_size):
                batch_docs = documents[i:i+batch_size]
                batch_metas = metadatas[i:i+batch_size]
                batch_ids = ids[i:i+batch_size]
                
                embeddings = self.encoder.encode(batch_docs).tolist()
                self.collection.add(
                    documents=batch_docs,
                    embeddings=embeddings,
                    metadatas=batch_metas,
                    ids=batch_ids
                )
            print(f"Successfully ingested {len(documents)} chunks into ChromaDB.")

    def search(self, query: str, n_results: int = 3):
        if not self.collection or not self.encoder:
            self.initialize()
            
        query_embedding = self.encoder.encode([query]).tolist()
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=n_results
        )
        
        matches = []
        if results and "documents" in results and results["documents"]:
            docs = results["documents"][0]
            metas = results["metadatas"][0]
            distances = results["distances"][0] if "distances" in results else [0]*len(docs)
            
            for doc, meta, dist in zip(docs, metas, distances):
                matches.append({
                    "lesson": meta.get("lesson"),
                    "content": doc,
                    "score": float(dist)
                })
        return matches
