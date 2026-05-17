# debug_local_search.py
from src.search_kb_local import search_kb_local  # o como se llame tu función local

if __name__ == "__main__":
    query = "¿Qué campos hay en General Details?"  # pon una pregunta que sepas que está en los PDFs locales
    passages = search_kb_local(query)

    print(f"Pasajes recuperados: {len(passages)}")
    for i, p in enumerate(passages, start=1):
        print(f"\n[{i}] {p['file_name']} (pág. {p['page_number']})")
        print(p['snippet'][:400], "...")
