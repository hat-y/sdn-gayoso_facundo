from intelligent_sdn_controller import IntelligentSDNController
from network import Host, Router, TrafficType, Packet
from simple_dashboard import SimpleDashboard
import threading
import time
import random

class IntelligentNetworkSimulator:
    def __init__(self):
        self.controller = IntelligentSDNController()
        self.dashboard = SimpleDashboard(self.controller)
        self.setup_network()
        self.running = False
        self.start_time = time.time()
        self.controller.start_time = self.start_time

    def setup_network(self):
        """Configura la red con hosts y routers"""
        print("Configurando red SDN Auto-Adaptativa...")

        # Configurar hosts con diferentes roles
        hosts = [
            Host("H1", "192.168.1.1", role="normal"),
            Host("H2", "192.168.1.2", role="normal"),
            Host("H3", "192.168.1.3", role="server"),
            Host("H4", "192.168.1.4", role="server"),
            Host("H5", "192.168.1.5", role="printer"),
            Host("H6", "192.168.1.6", role="attacker")
        ]

        routers = [
            Router("R1"),
            Router("R2"),
            Router("R3")
        ]

        for host in hosts:
            self.controller.add_host(host)

        for router in routers:
            self.controller.add_router(router)

        print("Red configurada exitosamente")

    def generate_intelligent_traffic(self):
        """Genera trafico con patrones realistas y aprendizaje"""
        normal_hosts = [h for h in self.controller.hosts.values() if h.role != 'attacker']
        servers = [h for h in self.controller.hosts.values() if h.role == 'server']

        while self.running:
            try:
                # Trafico normal con patrones diurnos
                src_host = random.choice(normal_hosts)

                # Prioridad hacia servidores durante el dia
                if random.random() < 0.7 and servers:
                    dst_host = random.choice(servers)
                    traffic_type = TrafficType.WEB
                else:
                    dst_host = random.choice([h for h in normal_hosts if h != src_host])
                    traffic_type = random.choice([TrafficType.WEB, TrafficType.TEXT, TrafficType.PRINT])

                packet = src_host.send_packet(dst_host.ip, traffic_type, "TCP")
                self.controller.route_packet(packet)

                # Variar la tasa de trafico (simular patrones de uso)
                current_hour = time.localtime().tm_hour
                if 8 <= current_hour <= 18:  # Horas laborales
                    sleep_time = random.uniform(0.1, 0.3)
                else:  # Horas no laborales
                    sleep_time = random.uniform(0.3, 0.8)

                time.sleep(sleep_time)

            except Exception as e:
                print(f"Error en trafico normal: {e}")
                break

    def generate_adaptive_attack_traffic(self):
        """Genera trafico de ataque que se adapta a las defensas"""
        attacker = self.controller.hosts.get("192.168.1.6")
        if not attacker:
            return

        victim_ip = "192.168.1.3"  # Servidor principal
        attack_intensity = 0.5  # Comienza sutil

        print(f"Iniciando ataque adaptativo hacia {victim_ip}")

        while self.running:
            try:
                # El ataque se intensifica gradualmente
                if attacker.traffic_count > 50:  # Si detecta que esta siendo monitoreado
                    attack_intensity = random.uniform(0.01, 0.02)  # Ataque sigiloso
                else:
                    attack_intensity = random.uniform(0.001, 0.01)  # Ataque normal

                # Enviar paquetes de ataque
                for _ in range(random.randint(1, 5)):
                    packet = attacker.send_packet(victim_ip, TrafficType.ATTACK, "UDP")
                    self.controller.route_packet(packet)
                    time.sleep(attack_intensity)

                # Pausas para evitar deteccion inmediata
                time.sleep(random.uniform(0.5, 2.0))

            except Exception as e:
                print(f"Error en trafico de ataque: {e}")
                break

    def run_intelligent_detector(self):
        """Ejecuta el detector con aprendizaje continuo"""
        print("Iniciando detector inteligente...")

        while self.running:
            try:
                # Ejecutar deteccion avanzada
                attacks = self.controller.detect_attacks()

                # Predecir congestion y optimizar
                self.controller.predict_congestion()

                # Mostrar alertas importantes
                if attacks > 0:
                    print(f"ALERTA: Se detectaron {attacks} ataques en el ultimo ciclo")

                time.sleep(1.0)  # Analisis cada segundo

            except Exception as e:
                print(f"Error en detector: {e}")
                break

    def run_simulation_with_dashboard(self, duration=60):
        """Ejecuta la simulacion completa con dashboard en tiempo real"""
        print(f"\nIniciando simulacion SDN Auto-Adaptativa por {duration} segundos...")
        print("Presione Ctrl+C para detener en cualquier momento")
        print("-" * 60)

        self.running = True

        # Iniciar hilos de simulacion
        traffic_thread = threading.Thread(target=self.generate_intelligent_traffic, daemon=True)
        attack_thread = threading.Thread(target=self.generate_adaptive_attack_traffic, daemon=True)
        detector_thread = threading.Thread(target=self.run_intelligent_detector, daemon=True)
        dashboard_thread = threading.Thread(target=self.dashboard.start, daemon=True)

        # Iniciar todos los hilos
        traffic_thread.start()
        attack_thread.start()
        detector_thread.start()
        dashboard_thread.start()

        try:
            # Esperar a que termine el tiempo
            start_time = time.time()
            while time.time() - start_time < duration and self.running:
                time.sleep(1)

        except KeyboardInterrupt:
            print("\nSimulacion interrumpida por el usuario")

        finally:
            self.running = False
            print("\nDeteniendo simulacion...")

            # Esperar que terminen los hilos
            time.sleep(2)

            # Mostrar reporte final
            print("\n" + "=" * 60)
            print("           SIMULACION COMPLETADA")
            print("=" * 60)
            self.dashboard.show_final_report()

if __name__ == "__main__":
    simulator = IntelligentNetworkSimulator()
    simulator.run_simulation_with_dashboard(duration=30)