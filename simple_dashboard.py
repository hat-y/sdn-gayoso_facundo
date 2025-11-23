import time
import os
from datetime import datetime

class SimpleDashboard:
    def __init__(self, controller):
        self.controller = controller
        self.running = False
        self.update_interval = 2.0

    def clear_screen(self):
        """Limpia la pantalla de consola"""
        os.system('cls' if os.name == 'nt' else 'clear')

    def format_bytes(self, value):
        """Formatea bytes para mejor lectura"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if value < 1024:
                return f"{value:.2f} {unit}"
            value /= 1024
        return f"{value:.2f} TB"

    def draw_header(self):
        """Dibuja el encabezado del dashboard"""
        print("=" * 60)
        print("         SDN AUTO-ADAPTATIVA - DASHBOARD")
        print("=" * 60)
        print(f"Hora: {datetime.now().strftime('%H:%M:%S')}")
        print(f"Modo: Aprendizaje Automatico Activado")
        print("-" * 60)

    def draw_network_status(self, metrics):
        """Muestra estado general de la red"""
        print("\nESTADO DE LA RED")
        print("-" * 30)
        print(f"Salud de Red:     {metrics['network_health']:.1f}%")
        print(f"Hosts Activos:    {metrics['active_hosts']}/{len(self.controller.hosts)}")
        print(f"Hosts Bloqueados: {metrics['blocked_hosts']}")
        print(f"Trafico Actual:   {metrics['current_traffic']:.2f} pps")

        # Indicador de congestion predicha
        congestion_status = "ALTO" if metrics['predicted_congestion'] else "NORMAL"
        print(f"Prediccion:       {congestion_status}")

    def draw_packet_statistics(self, metrics):
        """Muestra estadisticas de paquetes"""
        print("\nESTADISTICAS DE PAQUETES")
        print("-" * 30)
        print(f"Total Procesados: {metrics['total_packets']}")
        print(f"Paquetes Bloqueados: {metrics['blocked_packets']}")

        if metrics['total_packets'] > 0:
            block_rate = (metrics['blocked_packets'] / metrics['total_packets']) * 100
            print(f"Tasa Bloqueo:    {block_rate:.2f}%")
        else:
            print(f"Tasa Bloqueo:    0.00%")

        print(f"Rutas Optimizadas: {metrics['optimized_routes']}")

    def draw_hosts_info(self):
        """Muestra informacion detallada de hosts"""
        print("\nDETALLES DE HOSTS")
        print("-" * 50)

        for host_ip, host in self.controller.hosts.items():
            status = "BLOQUEADO" if host_ip in self.controller.blocked_hosts else "ACTIVO"
            elapsed = time.time() - host.last_reset
            current_rate = host.traffic_count / max(elapsed, 0.001)

            print(f"Host: {host.id:12} | IP: {host_ip:15} |")
            print(f"      Rol: {host.role:8} | Estado: {status:8} |")
            print(f"      Tasa: {current_rate:6.2f} pps")

            # Mostrar patron de trafico si hay datos
            if host_ip in self.controller.traffic_patterns:
                pattern = list(self.controller.traffic_patterns[host_ip])
                if len(pattern) >= 3:
                    recent_avg = sum(pattern[-3:]) / 3
                    older_avg = sum(pattern[-6:-3]) / 3 if len(pattern) >= 6 else recent_avg
                    trend = "ALZA" if recent_avg > older_avg else "BAJA"
                    print(f"      Tendencia: {trend}")
            print()

    def draw_learning_info(self):
        """Muestra informacion del sistema de aprendizaje"""
        print("\nSISTEMA DE APRENDIZAJE")
        print("-" * 40)

        total_hosts = len(self.controller.hosts)
        learned_hosts = len([h for h in self.controller.hosts.keys()
                           if len(self.controller.traffic_patterns[h]) >= 5])

        print(f"Hosts con patron aprendido: {learned_hosts}/{total_hosts}")

        # Mostrar congestion historica
        if self.controller.congestion_history:
            recent = list(self.controller.congestion_history)[-5:]
            avg_current = sum(c['current'] for c in recent) / len(recent)
            avg_predicted = sum(c['predicted'] for c in recent) / len(recent)

            print(f"Congestion Actual: {avg_current:.2f} pps")
            print(f"Congestion Predicha: {avg_predicted:.2f} pps")

            if avg_predicted > avg_current:
                print("PRECAUCION: Se predice aumento de trafico")

    def draw_footer(self):
        """Dibuja pie de pagina"""
        print("-" * 60)
        print("Presione Ctrl+C para detener la simulacion")
        print("=" * 60)

    def update(self):
        """Actualiza y muestra el dashboard completo"""
        try:
            self.clear_screen()
            metrics = self.controller.get_network_metrics()

            self.draw_header()
            self.draw_network_status(metrics)
            self.draw_packet_statistics(metrics)
            self.draw_hosts_info()
            self.draw_learning_info()
            self.draw_footer()

        except KeyboardInterrupt:
            print("\nDashboard detenido")
            self.running = False
        except Exception as e:
            print(f"Error actualizando dashboard: {e}")

    def start(self):
        """Inicia el dashboard en modo interactivo"""
        print("Iniciando Dashboard SDN...")
        self.running = True

        try:
            while self.running:
                self.update()
                time.sleep(self.update_interval)
        except KeyboardInterrupt:
            print("\nDeteniendo dashboard...")
            self.running = False

    def show_final_report(self):
        """Muestra reporte final de la simulacion"""
        print("\n" + "=" * 60)
        print("           REPORTE FINAL DE SIMULACION")
        print("=" * 60)

        metrics = self.controller.get_network_metrics()

        print(f"\nDuracion total: {time.time() - self.controller.start_time:.2f} segundos")
        print(f"Paquetes totales procesados: {metrics['total_packets']}")
        print(f"Hosts bloqueados: {metrics['blocked_hosts']}")
        print(f"Rutas optimizadas: {metrics['optimized_routes']}")
        print(f"Salud final de la red: {metrics['network_health']:.1f}%")

        print(f"\nEficiencia del sistema:")
        if metrics['total_packets'] > 0:
            efficiency = ((metrics['total_packets'] - metrics['blocked_packets']) /
                         metrics['total_packets']) * 100
            print(f"- Tasa de procesamiento exitoso: {efficiency:.2f}%")

        print(f"- Auto-optimizacion activa: {self.controller.auto_learning_enabled}")
        print(f"- Predicciones realizadas: {len(self.controller.congestion_history)}")

        print("\n" + "=" * 60)