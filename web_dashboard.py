from flask import Flask, render_template_string, jsonify, request
from intelligent_sdn_controller import IntelligentSDNController
from network import Host, Router, TrafficType, Packet
import threading
import time
import random

app = Flask(__name__)

class WebNetworkSimulator:
    def __init__(self):
        self.controller = IntelligentSDNController()
        self.setup_network()
        self.running = False
        self.attack_running = False
        self.attack_intensity = 50
        self.attack_target = "192.168.1.3"
        self.start_time = time.time()
        self.controller.start_time = self.start_time

    def setup_network(self):
        print("Configurando red para dashboard web...")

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

    def generate_traffic(self):
        """Genera tráfico en segundo plano"""
        normal_hosts = [h for h in self.controller.hosts.values() if h.role != 'attacker']
        servers = [h for h in self.controller.hosts.values() if h.role == 'server']
        attacker = self.controller.hosts.get("192.168.1.6")

        while self.running:
            try:
                # Tráfico normal
                src_host = random.choice(normal_hosts)
                if random.random() < 0.7 and servers:
                    dst_host = random.choice(servers)
                    traffic_type = TrafficType.WEB
                else:
                    dst_host = random.choice([h for h in normal_hosts if h != src_host])
                    traffic_type = random.choice([TrafficType.WEB, TrafficType.TEXT])

                packet = src_host.send_packet(dst_host.ip, traffic_type, "TCP")
                self.controller.route_packet(packet)

                # Tráfico de ataque controlado
                if attacker and (self.attack_running or random.random() < 0.1):
                    victim_ip = self.attack_target if self.attack_running else random.choice(servers).ip
                    intensity = self.attack_intensity if self.attack_running else random.randint(1, 10)

                    for _ in range(intensity // 10 + 1):
                        packet = attacker.send_packet(victim_ip, TrafficType.ATTACK, "UDP")
                        self.controller.route_packet(packet)
                        if self.attack_running:
                            time.sleep(1.0 / self.attack_intensity)
                        else:
                            break

                time.sleep(random.uniform(0.1, 0.3))

            except Exception as e:
                print(f"Error en generación de tráfico: {e}")
                break

    def start_ddos_attack(self, intensity, target):
        """Inicia un ataque DDoS controlado"""
        self.attack_running = True
        self.attack_intensity = intensity
        self.attack_target = target
        print(f"DDoS Attack iniciado: {intensity} pps hacia {target}")

    def stop_ddos_attack(self):
        """Detiene el ataque DDoS"""
        self.attack_running = False
        print("DDoS Attack detenido")

    def get_attack_packets(self):
        """Calcula paquetes de ataque totales"""
        # Estimación basada en la actividad reciente
        attacker = self.controller.hosts.get("192.168.1.6")
        if attacker:
            return max(0, attacker.traffic_count - 100)  # Asumir que los primeros 100 son normales
        return 0

    def run_detector(self):
        """Detector en segundo plano"""
        while self.running:
            try:
                self.controller.detect_attacks()
                self.controller.predict_congestion()
                time.sleep(1.0)
            except Exception as e:
                print(f"Error en detector: {e}")
                break

# Template HTML simple
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>SDN Auto-Adaptativa</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            background: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 5px;
        }
        .header {
            text-align: center;
            background: #333;
            color: white;
            padding: 15px;
            margin: -20px -20px 20px -20px;
        }
        .section {
            margin: 20px 0;
            padding: 15px;
            border: 1px solid #ddd;
            border-radius: 3px;
        }
        .metrics {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 10px;
        }
        .metric {
            text-align: center;
            padding: 10px;
            background: #f9f9f9;
        }
        .metric-value {
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
        .metric-label {
            font-size: 12px;
            color: #666;
        }
        table {
            width: 100%;
            border-collapse: collapse;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 8px;
            text-align: left;
        }
        th {
            background: #f2f2f2;
        }
        .status-active { color: green; font-weight: bold; }
        .status-blocked { color: red; font-weight: bold; }
        .health-good { color: green; }
        .health-warning { color: orange; }
        .health-bad { color: red; }
        .attack-active { color: red; font-weight: bold; }
        .attack-stopped { color: gray; }
        .button {
            background: #333;
            color: white;
            border: none;
            padding: 10px 20px;
            margin: 5px;
            cursor: pointer;
        }
        .button:hover {
            background: #555;
        }
        .button-danger {
            background: #d32f2f;
        }
        .button-danger:hover {
            background: #b71c1c;
        }
        .button-success {
            background: #388e3c;
        }
        .button-success:hover {
            background: #2e7d32;
        }
        .attack-section {
            background: #fff3e0;
            border: 2px solid #ff9800;
        }
        .controls {
            display: flex;
            gap: 10px;
            align-items: center;
            flex-wrap: wrap;
        }
        .control-group {
            display: flex;
            align-items: center;
            gap: 5px;
        }
        input[type="number"] {
            width: 80px;
            padding: 5px;
            border: 1px solid #ddd;
        }
        .refresh-info {
            text-align: center;
            margin: 10px 0;
            color: #666;
            font-size: 14px;
        }
        .alert {
            background: #ffebee;
            border: 1px solid #f44336;
            color: #c62828;
            padding: 10px;
            border-radius: 3px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>SDN Auto-Adaptativa con Aprendizaje Automático</h1>
            <p>Simulación de ataques DDoS en tiempo real</p>
        </div>

        <div class="section attack-section">
            <h3>Simulador de Ataques DDoS</h3>
            <div class="controls">
                <div class="control-group">
                    <label>Intensidad:</label>
                    <input type="number" id="attack-intensity" min="1" max="1000" value="50" />
                    <span>pps</span>
                </div>
                <div class="control-group">
                    <label>Objetivo:</label>
                    <select id="attack-target">
                        <option value="192.168.1.3">Servidor 1 (192.168.1.3)</option>
                        <option value="192.168.1.4">Servidor 2 (192.168.1.4)</option>
                    </select>
                </div>
                <button class="button button-danger" onclick="startAttack()">Iniciar Ataque DDoS</button>
                <button class="button button-success" onclick="stopAttack()">Detener Ataque</button>
                <span id="attack-status" class="attack-stopped">Ataque: Detenido</span>
            </div>
            <div id="attack-alert" class="alert" style="display: none;">
                <strong>¡ALERTA DE ATAQUE!</strong> La red está bajo ataque DDoS. El sistema SDN está respondiendo automáticamente.
            </div>
        </div>

        <div class="section">
            <h3>Estado de la Red</h3>
            <div class="metrics">
                <div class="metric">
                    <div class="metric-value" id="health">-</div>
                    <div class="metric-label">Salud de Red (%)</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="active-hosts">-</div>
                    <div class="metric-label">Hosts Activos</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="blocked-hosts">-</div>
                    <div class="metric-label">Hosts Bloqueados</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="traffic">-</div>
                    <div class="metric-label">Tráfico Total (pps)</div>
                </div>
            </div>
        </div>

        <div class="section">
            <h3>Estadísticas de Seguridad</h3>
            <div class="metrics">
                <div class="metric">
                    <div class="metric-value" id="total-packets">-</div>
                    <div class="metric-label">Total Procesados</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="blocked-packets">-</div>
                    <div class="metric-label">Paquetes Bloqueados</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="attack-packets">-</div>
                    <div class="metric-label">Paquetes de Ataque</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="block-rate">-</div>
                    <div class="metric-label">Tasa Bloqueo (%)</div>
                </div>
            </div>
        </div>

        <div class="section">
            <h3>Detalles de Hosts</h3>
            <table>
                <thead>
                    <tr>
                        <th>Host</th>
                        <th>IP</th>
                        <th>Rol</th>
                        <th>Estado</th>
                        <th>Tasa (pps)</th>
                        <th>Tendencia</th>
                        <th>Paquetes Ataque</th>
                    </tr>
                </thead>
                <tbody id="hosts-table">
                    <!-- Se llenará dinámicamente -->
                </tbody>
            </table>
        </div>

        <div class="section">
            <h3>Sistema de Aprendizaje y Defensa</h3>
            <div class="metrics">
                <div class="metric">
                    <div class="metric-value" id="learned-hosts">-</div>
                    <div class="metric-label">Hosts con Patrón</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="congestion-current">-</div>
                    <div class="metric-label">Congestión Actual</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="congestion-predicted">-</div>
                    <div class="metric-label">Congestión Predicha</div>
                </div>
                <div class="metric">
                    <div class="metric-value" id="prediction">-</div>
                    <div class="metric-label">Predicción</div>
                </div>
            </div>
        </div>

        <div class="refresh-info">
            Última actualización: <span id="last-update">-</span> |
            Auto-actualización cada 2 segundos
        </div>
    </div>

    <script>
        let attackRunning = false;
        let attackInterval = null;

        function startAttack() {
            if (attackRunning) return;

            const intensity = document.getElementById('attack-intensity').value;
            const target = document.getElementById('attack-target').value;

            fetch('/api/attack/start', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    intensity: parseInt(intensity),
                    target: target
                })
            })
            .then(response => response.json())
            .then(data => {
                attackRunning = true;
                document.getElementById('attack-status').textContent = 'Ataque: ACTIVO';
                document.getElementById('attack-status').className = 'attack-active';
                document.getElementById('attack-alert').style.display = 'block';
            });
        }

        function stopAttack() {
            if (!attackRunning) return;

            fetch('/api/attack/stop', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                attackRunning = false;
                document.getElementById('attack-status').textContent = 'Ataque: Detenido';
                document.getElementById('attack-status').className = 'attack-stopped';
                document.getElementById('attack-alert').style.display = 'none';
            });
        }

        function updateData() {
            fetch('/api/data')
                .then(response => response.json())
                .then(data => {
                    // Estado de la red
                    document.getElementById('health').textContent = data.network_health.toFixed(1);
                    document.getElementById('health').className = 'metric-value ' +
                        (data.network_health > 80 ? 'health-good' :
                         data.network_health > 60 ? 'health-warning' : 'health-bad');

                    document.getElementById('active-hosts').textContent = data.active_hosts + '/' + data.total_hosts;
                    document.getElementById('blocked-hosts').textContent = data.blocked_hosts;
                    document.getElementById('traffic').textContent = data.current_traffic.toFixed(1);

                    // Estadísticas
                    document.getElementById('total-packets').textContent = data.total_packets;
                    document.getElementById('blocked-packets').textContent = data.blocked_packets;
                    document.getElementById('attack-packets').textContent = data.attack_packets || 0;
                    document.getElementById('block-rate').textContent = data.block_rate.toFixed(2);

                    // Tabla de hosts
                    const hostsTable = document.getElementById('hosts-table');
                    hostsTable.innerHTML = '';
                    data.hosts.forEach(host => {
                        const row = document.createElement('tr');
                        row.innerHTML = `
                            <td>${host.id}</td>
                            <td>${host.ip}</td>
                            <td>${host.role}</td>
                            <td class="${host.status === 'ACTIVO' ? 'status-active' : 'status-blocked'}">${host.status}</td>
                            <td>${host.rate.toFixed(2)}</td>
                            <td>${host.trend}</td>
                            <td class="attack-active">${host.attack_packets || 0}</td>
                        `;
                        hostsTable.appendChild(row);
                    });

                    // Sistema de aprendizaje
                    document.getElementById('learned-hosts').textContent = data.learned_hosts + '/' + data.total_hosts;
                    document.getElementById('congestion-current').textContent = data.congestion_current.toFixed(1);
                    document.getElementById('congestion-predicted').textContent = data.congestion_predicted.toFixed(1);
                    document.getElementById('prediction').textContent = data.prediction;

                    // Última actualización
                    document.getElementById('last-update').textContent = new Date().toLocaleTimeString();
                })
                .catch(error => console.error('Error:', error));
        }

        // Actualizar cada 2 segundos
        setInterval(updateData, 2000);

        // Primera carga
        updateData();
    </script>
</body>
</html>
"""

# Inicializar simulador global
simulator = WebNetworkSimulator()

@app.route('/')
def dashboard():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/data')
def get_data():
    try:
        metrics = simulator.controller.get_network_metrics()

        # Preparar datos de hosts
        hosts_data = []
        current_time = time.time()

        for host_ip, host in simulator.controller.hosts.items():
            elapsed = current_time - host.last_reset
            current_rate = host.traffic_count / max(elapsed, 0.001)

            status = "BLOQUEADO" if host_ip in simulator.controller.blocked_hosts else "ACTIVO"

            # Calcular tendencia
            trend = "ESTABLE"
            if host_ip in simulator.controller.traffic_patterns:
                pattern = list(simulator.controller.traffic_patterns[host_ip])
                if len(pattern) >= 3:
                    recent_avg = sum(pattern[-3:]) / 3
                    older_avg = sum(pattern[-6:-3]) / 3 if len(pattern) >= 6 else recent_avg
                    trend = "ALZA" if recent_avg > older_avg else "BAJA"

            hosts_data.append({
                'id': host.id,
                'ip': host_ip,
                'role': host.role,
                'status': status,
                'rate': current_rate,
                'trend': trend
            })

        # Datos de aprendizaje
        learned_hosts = len([h for h in simulator.controller.hosts.keys()
                           if len(simulator.controller.traffic_patterns[h]) >= 5])

        congestion_current = 0
        congestion_predicted = 0
        if simulator.controller.congestion_history:
            recent = list(simulator.controller.congestion_history)[-3:]
            congestion_current = sum(c['current'] for c in recent) / len(recent)
            congestion_predicted = sum(c['predicted'] for c in recent) / len(recent)

        prediction = "NORMAL"
        if congestion_predicted > congestion_current * 1.2:
            prediction = "ALTO"
        elif congestion_predicted > congestion_current:
            prediction = "MODERADO"

        block_rate = 0
        if metrics['total_packets'] > 0:
            block_rate = (metrics['blocked_packets'] / metrics['total_packets']) * 100

        # Calcular paquetes de ataque
        attack_packets = simulator.get_attack_packets()

        return jsonify({
            # Estado de red
            'network_health': metrics['network_health'],
            'active_hosts': metrics['active_hosts'],
            'blocked_hosts': metrics['blocked_hosts'],
            'total_hosts': len(simulator.controller.hosts),
            'current_traffic': metrics['current_traffic'],

            # Estadísticas
            'total_packets': metrics['total_packets'],
            'blocked_packets': metrics['blocked_packets'],
            'block_rate': block_rate,
            'optimized_routes': metrics['optimized_routes'],
            'attack_packets': attack_packets,

            # Hosts
            'hosts': hosts_data,

            # Aprendizaje
            'learned_hosts': learned_hosts,
            'congestion_current': congestion_current,
            'congestion_predicted': congestion_predicted,
            'prediction': prediction,
            'attack_running': simulator.attack_running,
            'attack_intensity': simulator.attack_intensity,
            'attack_target': simulator.attack_target
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/start')
def start_simulation():
    global simulator
    if not simulator.running:
        simulator.running = True
        traffic_thread = threading.Thread(target=simulator.generate_traffic, daemon=True)
        detector_thread = threading.Thread(target=simulator.run_detector, daemon=True)

        traffic_thread.start()
        detector_thread.start()

        return "Simulación iniciada"
    return "Simulación ya está corriendo"

@app.route('/stop')
def stop_simulation():
    global simulator
    simulator.running = False
    return "Simulación detenida"

@app.route('/api/attack/start', methods=['POST'])
def start_attack():
    try:
        data = request.get_json()
        intensity = data.get('intensity', 50)
        target = data.get('target', '192.168.1.3')

        simulator.start_ddos_attack(intensity, target)
        return jsonify({
            'status': 'success',
            'message': f'Ataque DDoS iniciado: {intensity} pps hacia {target}'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/attack/stop', methods=['POST'])
def stop_attack():
    try:
        simulator.stop_ddos_attack()
        return jsonify({
            'status': 'success',
            'message': 'Ataque DDoS detenido'
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    # Iniciar simulación automáticamente
    print("Iniciando SDN Auto-Adaptativa en modo web...")
    simulator.running = True

    traffic_thread = threading.Thread(target=simulator.generate_traffic, daemon=True)
    detector_thread = threading.Thread(target=simulator.run_detector, daemon=True)

    traffic_thread.start()
    detector_thread.start()

    print("Dashboard web disponible en: http://localhost:5000")
    app.run(debug=False, host='0.0.0.0', port=5000, use_reloader=False)