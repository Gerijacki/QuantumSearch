import requests
import time
import json
import sys

BASE_URL = "http://localhost:8000"

def print_header(text):
    print(f"\n{'='*60}")
    print(f"  {text}")
    print(f"{'='*60}")

def check_status():
    try:
        resp = requests.get(f"{BASE_URL}/status")
        resp.raise_for_status()
        data = resp.json()
        print(f"✅ Sistema Online - Cola actual: {data['queue_length']}")
        return data['queue_length']
    except Exception as e:
        print(f"❌ Error conectando a la API: {e}")
        sys.exit(1)

def crawl_urls(urls):
    print(f"🚀 Enviando {len(urls)} URLs para indexar...")
    for url in urls:
        try:
            resp = requests.post(f"{BASE_URL}/crawl", json={"url": url})
            if resp.status_code == 200:
                print(f"  + Encolada: {url}")
            else:
                print(f"  - Fallo ({resp.status_code}): {url}")
        except Exception as e:
            print(f"  - Error en {url}: {e}")

def wait_for_workers():
    print("\n⏳ Esperando a que los workers procesen las tareas...")
    while True:
        resp = requests.get(f"{BASE_URL}/status").json()
        q_len = resp['queue_length']
        if q_len == 0:
            print("✅ ¡Cola vacía! Procesamiento completado.")
            break
        print(f"   ... Tareas restantes: {q_len}")
        time.sleep(2)

def perform_search(query):
    print(f"\n🔍 Buscando: '{query}'")
    try:
        resp = requests.get(f"{BASE_URL}/search", params={"q": query})
        resp.raise_for_status()
        results = resp.json().get('results', [])
        
        if not results:
            print("   ⚠️ No se encontraron resultados.")
        else:
            print(f"   Found {len(results)} results:")
            for i, res in enumerate(results, 1):
                print(f"   {i}. [{res['score']:.4f}] {res['title']}")
                print(f"      URL: {res['url']}")
    except Exception as e:
        print(f"   ❌ Error en búsqueda: {e}")

def run_demo():
    print_header("DEMO: MOTOR DE BÚSQUEDA DISTRIBUIDO")
    
    # 1. Check Status
    check_status()
    
    # 2. Add URLs
    test_urls = [
        "https://es.wikipedia.org/wiki/Inteligencia_artificial",
        "https://es.wikipedia.org/wiki/Python",
        "https://es.wikipedia.org/wiki/Docker_(software)",
        "https://es.wikipedia.org/wiki/Redis",
        "https://es.wikipedia.org/wiki/FastAPI",
        "https://es.wikipedia.org/wiki/Google"
    ]
    crawl_urls(test_urls)
    
    # 3. Monitor Queue
    wait_for_workers()
    
    # 4. Search Tests
    print_header("RESULTADOS DE BÚSQUEDA (Ranking TF-IDF)")
    perform_search("lenguaje de programación")
    perform_search("contenedores")
    perform_search("algoritmo inteligencia")
    perform_search("base de datos clave valor")

    print_header("DEMO FINALIZADA")

if __name__ == "__main__":
    run_demo()
