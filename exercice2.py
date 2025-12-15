from scapy.all import *
import sys
import platform

def check_scapy_windows():
    """Vérifier si Scapy est correctement configuré sur Windows"""
    if platform.system() == "Windows":
        try:
            conf.iface
            return True
        except:
            print("❌ Erreur: Npcap n'est pas installé correctement")
            print("📥 Téléchargez Npcap depuis: https://npcap.com/#download")
            print("⚠️  Pendant l'installation, cochez 'Install Npcap in WinPcap API-compatible Mode'")
            return False
    return True

def get_windows_interface():
    """Obtenir une interface réseau valide sur Windows"""
    try:
        # Lister toutes les interfaces disponibles
        ifaces = get_windows_if_list()
        if ifaces:
            # Utiliser la première interface active
            for iface in ifaces:
                if iface['name'] and 'Loopback' not in iface['name']:
                    return iface['name']
        return None
    except:
        return None

def syn_scan(host, port, iface=None):
    """Scan SYN avec gestion spéciale pour Windows"""
    try:
        # Créer le paquet SYN
        pkt = IP(dst=host)/TCP(dport=port, flags='S')
        
        # Sur Windows, spécifier l'interface si fournie
        if iface:
            resp = sr1(pkt, timeout=1, verbose=0, iface=iface)
        else:
            resp = sr1(pkt, timeout=1, verbose=0)
        
        # Vérifier la réponse
        if resp and resp.haslayer(TCP):
            if resp[TCP].flags == 'SA':  # SYN-ACK = port ouvert
                # Envoyer RST pour fermer proprement
                rst = IP(dst=host)/TCP(dport=port, flags='R')
                send(rst, verbose=0)
                return True
        return False
    except Exception as e:
        print(f"Erreur lors du scan du port {port}: {e}")
        return False

if __name__ == "__main__":
    # Vérifier la configuration
    if not check_scapy_windows():
        sys.exit(1)
    
    host = "127.0.0.1"
    
    # Sur Windows, essayer de trouver une interface valide
    if platform.system() == "Windows":
        print("🔍 Détection de l'interface réseau...")
        iface = get_windows_interface()
        if iface:
            print(f"✅ Interface trouvée: {iface}")
        else:
            print("⚠️  Aucune interface valide trouvée")
            iface = None
    else:
        iface = None
    
    print(f"\n🔍 Scanning {host}...")
    
    # Scanner quelques ports communs
    common_ports = [21, 22, 23, 25, 53, 80, 110, 143, 443, 445, 3306, 3389, 5432, 8080]
    open_ports = []
    
    for port in common_ports:
        print(f"Scanning port {port}...", end=" ")
        if syn_scan(host, port, iface):
            print("✅ OUVERT")
            open_ports.append(port)
        else:
            print("❌ Fermé")
    
    print(f"\n{'='*50}")
    print(f"Ports ouverts sur {host}: {open_ports}")
    print(f"{'='*50}")