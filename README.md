# SDN Auto-Adaptativa

## Descripción

Red Definida por Software con aprendizaje automático que detecta patrones de tráfico y se adapta sin intervención humana.

## Características

- Aprendizaje automático de patrones de tráfico
- Predicción de congestión basada en tendencias
- Detección adaptativa de ataques
- Auto-optimización de rutas
- Dashboard web minimalista
- Respuesta automática a amenazas

## Archivos Principales

```
sdn_simulador/
├── intelligent_sdn_controller.py  # Controlador con aprendizaje
├── web_dashboard.py              # Dashboard web
├── simple_dashboard.py           # Dashboard de texto
├── run_with_dashboard.py         # Simulador con dashboard
├── network.py                    # Componentes de red
├── main.py                       # Simulador básico
└── requirements.txt              # Dependencias
```

## Instalación

1. Descargar el proyecto
2. Instalar dependencias:
```bash
pip install flask
```

## Ejecución

### Dashboard Web (Recomendado)
```bash
python web_dashboard.py
```
Abrir: http://localhost:5000

### Simulación Básica
```bash
python main.py
```

### Dashboard de Texto
```bash
python run_with_dashboard.py
```

## Métricas Principales

- Salud de la red (0-100%)
- Hosts activos y bloqueados
- Tasa de tráfico actual (paquetes/segundo)
- Predicción de congestión
- Paquetes procesados vs bloqueados
- Rutas optimizadas automáticamente

## Tipos de Tráfico

- WEB: Tráfico HTTP/HTTPS
- VIDEO: Streaming multimedia
- AUDIO: Llamadas y audio
- TEXT: Mensajes y documentos
- PRINT: Tráfico a impresoras
- ATTACK: Paquetes maliciosos

## Ventajas

- Auto-aprendizaje sin configuración manual
- Predicción de problemas antes de que ocurran
- Optimización continua del rendimiento
- Detección inteligente con menos falsos positivos
- Operación automática sin intervención

## Requisitos

- Python 3.7+
- Flask (para dashboard web)
- Navegador web moderno

## Notas

Proyecto enfocado en la funcionalidad y simplicidad sobre elementos visuales complejos.