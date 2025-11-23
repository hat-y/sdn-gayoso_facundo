import time
import random
from collections import defaultdict, deque
from network import Packet, Host, Router

class IntelligentSDNController:
    def __init__(self):
        self.hosts = {}
        self.routers = {}
        self.blocked_hosts = set()
        self.traffic_history = []
        self.attack_threshold = 30

        # Nuevas caracteristicas inteligentes
        self.traffic_patterns = defaultdict(list)
        self.congestion_history = deque(maxlen=100)
        self.route_optimization = {}
        self.prediction_window = 10
        self.auto_learning_enabled = True

        # Estadisticas de red
        self.total_packets = 0
        self.blocked_packets = 0
        self.optimized_routes = 0
        self.predicted_congestion = 0

        print("Controlador SDN Inteligente iniciado")
        print("Modo auto-aprendizaje activado")

    def add_host(self, host: Host):
        self.hosts[host.ip] = host
        self.traffic_patterns[host.ip] = deque(maxlen=50)
        print(f"Host {host.id} ({host.ip}) agregado a la red")

    def add_router(self, router: Router):
        self.routers[router.id] = router
        print(f"Router {router.id} agregado a la red")

    def analyze_traffic_pattern(self, host_ip):
        """Analiza patrones de trafico para predicciones"""
        if host_ip not in self.traffic_patterns:
            return 0

        pattern = list(self.traffic_patterns[host_ip])
        if len(pattern) < 5:
            return 0

        # Tendencia simple: crecimiento del trafico
        recent = pattern[-5:]
        older = pattern[-10:-5] if len(pattern) >= 10 else pattern[:5]

        recent_avg = sum(recent) / len(recent) if recent else 0
        older_avg = sum(older) / len(older) if older else 0

        return recent_avg - older_avg

    def predict_congestion(self):
        """Predice congestion basada en patrones actuales"""
        current_time = time.time()
        total_current_traffic = 0

        for host_ip, host in self.hosts.items():
            elapsed = current_time - host.last_reset
            if elapsed > 0:
                current_rate = host.traffic_count / elapsed
                self.traffic_patterns[host_ip].append(current_rate)
                total_current_traffic += current_rate

        # Prediccion simple basada en tendencia
        trend = sum(self.analyze_traffic_pattern(ip) for ip in self.hosts.keys())
        predicted_load = total_current_traffic + (trend * self.prediction_window)

        # Registrar para analisis
        self.congestion_history.append({
            'timestamp': current_time,
            'current': total_current_traffic,
            'predicted': predicted_load
        })

        return predicted_load > (len(self.hosts) * 20)  # Umbral de prediccion

    def optimize_routing(self, packet):
        """Optimiza rutas dinamicamente basado en carga"""
        if packet.src not in self.hosts or packet.dst not in self.hosts:
            return "FORWARD"

        # Analizar carga en ruta
        src_host = self.hosts[packet.src]
        dst_host = self.hosts[packet.dst]

        # Calcular mejor router basado en congestion
        best_router = None
        min_congestion = float('inf')

        for router_id, router in self.routers.items():
            current_load = router.congestion + random.uniform(0, 0.5)  # Ruido realista

            if current_load < min_congestion:
                min_congestion = current_load
                best_router = router_id

        if best_router:
            self.route_optimization[packet.src + "_" + packet.dst] = best_router
            self.optimized_routes += 1

        return "FORWARD"

    def detect_attacks(self):
        """Deteccion mejorada con aprendizaje"""
        current_time = time.time()
        attacks_detected = 0

        for host_ip, host_data in self.hosts.items():
            if host_ip in self.blocked_hosts:
                continue

            elapsed = current_time - host_data.last_reset
            if elapsed >= 1.0:
                packet_rate = host_data.traffic_count / elapsed

                # Analisis adaptativo del umbral
                trend = self.analyze_traffic_pattern(host_ip)
                adaptive_threshold = self.attack_threshold + max(0, trend * 2)

                # Deteccion por umbral y patr anomalo
                is_burst_attack = packet_rate > adaptive_threshold
                is_pattern_anomaly = trend > adaptive_threshold * 0.8

                if is_burst_attack or is_pattern_anomaly:
                    attacks_detected += 1
                    print(f"ATAQUE DETECTADO: Host {host_data.id}")
                    print(f"  Tasa: {packet_rate:.2f} pps")
                    print(f"  Tendencia: {trend:.2f}")
                    print(f"  Umbral adaptativo: {adaptive_threshold:.2f}")

                    self.blocked_hosts.add(host_ip)
                    print(f"Host {host_data.id} bloqueado automaticamente")

                host_data.traffic_count = 0
                host_data.last_reset = current_time

        return attacks_detected

    def route_packet(self, packet: Packet):
        """Ruteo inteligente con optimizacion"""
        self.total_packets += 1
        self.traffic_history.append((packet.timestamp, packet.traffic_type))

        # Verificar si host esta bloqueado
        if packet.src in self.blocked_hosts:
            self.blocked_packets += 1
            return "BLOCKED"

        # Actualizar contador del host
        host = self.hosts.get(packet.src)
        if not host:
            return "DROP"

        host.traffic_count += 1

        # Optimizar ruta
        routing_decision = self.optimize_routing(packet)

        return routing_decision

    def get_network_metrics(self):
        """Obtiene metricas de red para el dashboard"""
        current_time = time.time()

        # Calcular trafico actual
        current_traffic = 0
        active_hosts = 0

        for host_ip, host in self.hosts.items():
            elapsed = current_time - host.last_reset
            if elapsed > 0:
                current_traffic += host.traffic_count / elapsed
                if host.traffic_count > 0:
                    active_hosts += 1

        # Obtener prediccion
        predicted_congestion = self.predict_congestion()

        return {
            'total_packets': self.total_packets,
            'blocked_packets': self.blocked_packets,
            'current_traffic': current_traffic,
            'active_hosts': active_hosts,
            'blocked_hosts': len(self.blocked_hosts),
            'optimized_routes': self.optimized_routes,
            'predicted_congestion': predicted_congestion,
            'network_health': self.calculate_network_health()
        }

    def calculate_network_health(self):
        """Calcula salud general de la red"""
        if self.total_packets == 0:
            return 100

        blocked_ratio = self.blocked_packets / self.total_packets
        base_health = 100 - (blocked_ratio * 100)

        # Ajustar por congestion predicha
        recent_congestion = list(self.congestion_history)[-5:] if self.congestion_history else []
        if recent_congestion:
            avg_predicted = sum(c['predicted'] for c in recent_congestion) / len(recent_congestion)
            congestion_penalty = min(avg_predicted / 100, 30)
            base_health -= congestion_penalty

        return max(0, min(100, base_health))