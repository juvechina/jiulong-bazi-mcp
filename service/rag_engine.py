import os
import glob
from sentence_transformers import SentenceTransformer
import chromadb

TAG_KEYWORDS = [
    "正财格", "偏财格", "正官格", "七杀格", "正印格", "偏印格", "食神格", "伤官格", 
    "子午冲", "卯酉冲", "寅申冲", "巳亥冲", "辰戌冲", "丑未冲", 
    "三合", "六合", "三刑", "华盖", "太极贵人", "天乙贵人", "空亡", "墓库", "阳刃", "劫财",
    "身强", "身弱", "从强", "从弱", "调候", "燥湿", "婚姻", "配偶宫", "财运", "事业", "行业"
]

def extract_chunk_tags(text: str) -> list[str]:
    found = []
    for kw in TAG_KEYWORDS:
        if kw in text:
            found.append(kw)
    return found

class JiulongRAGEngine:
    def __init__(self, notes_dir=None, db_path=None):
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.notes_dir = notes_dir or os.path.join(base_dir, "data", "notes")
        self.db_path = db_path or os.path.join(base_dir, "data", "chroma_db")
        self.model_name = "shibing624/text2vec-base-chinese"
        self.encoder = None
        self.client = None
        self.collection = None

    def initialize(self, force_reindex=False):
        print("Initializing embedding model...")
        self.encoder = SentenceTransformer(self.model_name)
        
        os.makedirs(self.db_path, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.db_path)
        if force_reindex:
            try:
                self.client.delete_collection(name="jiulong_bazi_notes")
            except Exception:
                pass
        self.collection = self.client.get_or_create_collection(name="jiulong_bazi_notes")
        
        if self.collection.count() == 0 or force_reindex:
            print("Ingesting and tagging processed notes into ChromaDB...")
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
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
                
            paragraphs = text.split(chr(10) + chr(10))
            for p in paragraphs:
                p = p.strip()
                if len(p) > 20:
                    tags = extract_chunk_tags(p)
                    tags_str = ",".join(tags) if tags else "通用命理"
                    
                    enriched_doc = "【场景标签: " + tags_str + "】【课程: " + lesson_name + "】" + chr(10) + p
                    
                    documents.append(enriched_doc)
                    metadatas.append({
                        "lesson": lesson_name, 
                        "source": filename,
                        "tags": tags_str
                    })
                    ids.append("chunk_" + str(chunk_id))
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
            print(f"Successfully ingested and tagged {len(documents)} chunks into ChromaDB.")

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
