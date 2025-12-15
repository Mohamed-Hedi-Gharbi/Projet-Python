import socket
import threading
from queue import Queue
import time

def scan_port(host, port):
    """Scan un port spécifique sur l'hôte donné"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)  # Timeout de 1 seconde
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception as e:
        return False

def thread_scan(host, port_queue, open_ports, lock):
    """Fonction exécutée par chaque thread"""
    while not port_queue.empty():
        try:
            port = port_queue.get(timeout=1)
            if scan_port(host, port):
                with lock:  # Utilisation d'un lock pour éviter les race conditions
                    open_ports.append(port)
                    print(f"[+] Port {port} ouvert")
            port_queue.task_done()
        except:
            break

if __name__ == "__main__":
    host = "127.0.0.1"
    start_port = 1
    end_port = 1024  # Scanner les ports bien connus (1-1024)
    
    print(f"Scanning {host} de {start_port} à {end_port}...")
    print(f"Démarrage du scan à {time.strftime('%H:%M:%S')}")
    
    start_time = time.time()
    
    open_ports = []
    port_queue = Queue()
    lock = threading.Lock()  # Lock pour synchroniser l'accès à open_ports
    
    # Remplir la queue avec les ports à scanner
    for port in range(start_port, end_port + 1):
        port_queue.put(port)
    
    num_threads = 100
    threads = []
    
    # Créer et démarrer les threads
    for _ in range(num_threads):
        thread = threading.Thread(target=thread_scan, args=(host, port_queue, open_ports, lock))
        thread.daemon = True  # Les threads daemon se terminent avec le programme principal
        threads.append(thread)
        thread.start()
    
    # Attendre que tous les threads se terminent
    for thread in threads:
        thread.join()
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n{'='*50}")
    print(f"Scan terminé en {duration:.2f} secondes")
    print(f"Ports ouverts sur {host}: {sorted(open_ports)}")
    print(f"Total de ports ouverts: {len(open_ports)}")
    print(f"{'='*50}")