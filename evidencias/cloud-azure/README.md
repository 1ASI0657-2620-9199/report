# FinanZen en Microsoft Azure

Despliegue y comprobaciones del **3 de diciembre de 2026**, America/Lima.

**Aplicación:** https://finanzen-2620-9199.eastus2.cloudapp.azure.com/

**Grupo:** `rg-finanzen-cloud`, East US 2, Azure for Students.

| Evidencia solicitada | Archivos de esta entrega |
| --- | --- |
| 1. Recurso o grupo creado en Azure | [Portal: grupo y seis recursos](ui/01-portal-grupo-recursos.png), [CMD](cmd/01-recursos-azure.png), [inventario Azure](recursos.json) |
| 2. Configuración del backend y contenedores | [CMD: commits, imágenes y volúmenes](cmd/02-configuracion-cloud.png), [configuración consultada](configuracion.json) |
| 3. Deployment y servicios funcionando | [Portal: implementación exitosa](ui/02-portal-implementacion.png), [VM en ejecución](ui/03-portal-vm-running.png), [CMD: contenedores running/healthy](cmd/03-contenedores-cloud.png), [logs](cmd/05-logs-cloud.png), [health checks](cmd/04-health-openapi-cloud.png) |
| 4. Swagger público con URL visible | [Financial](ui/04a-swagger-financial.png), [Budget](ui/04b-swagger-budgets.png), [Notification](ui/04c-swagger-notifications.png), [Devices](ui/04d-swagger-devices.png) |
| 5. Sprint 2 desde Postman Desktop en cloud | [Presupuesto 90 %](ui/05a-postman-presupuesto-90.png), [notificación delivered](ui/05b-postman-notificacion-delivered.png) |
| 6. Sprint 3 desde Postman Desktop en cloud | [Dispositivo activo](ui/06a-postman-dispositivo-activo.png), [1500 Wh a 1.5 kWh](ui/06b-postman-1500Wh-1_5kWh.png), [duplicado ignorado](ui/06c-postman-duplicado-ignorado.png) |
| 7. Inventario final de infraestructura cloud | [Visualizador del portal: infraestructura final](ui/07-portal-infraestructura.png), [grupo y seis recursos](ui/01-portal-grupo-recursos.png) |
| Frontend desplegado | [Resumen](ui/08-front-dashboard.png), [presupuestos](ui/08-front-budgets.png), [alertas](ui/08-front-notifications.png), [dispositivos](ui/08-front-devices.png) |

Las vistas de infraestructura incluyen capturas del **portal real de Microsoft
Azure** y consultas con **Azure CLI en CMD**. El [portal del grupo de recursos](https://portal.azure.com/#resource/subscriptions/2f4aa786-de8d-4cf5-8d24-7cfefa39d332/resourceGroups/rg-finanzen-cloud/overview)
permite consultar esos mismos recursos con una cuenta autorizada. La figura
principal es el [visualizador de los seis recursos](ui/07-portal-infraestructura.png).

Los screenshots de Swagger y frontend muestran **Chrome real y su barra de URL**;
las pruebas visuales usan **Postman Desktop real**, modo Lightweight API Client.
Cada PNG tiene un JSON con fecha, aplicación, método de captura y SHA-256.
Las transcripciones CMD conservan el texto leído del búfer de esa consola.

## Resultados

[17 peticiones y 17 aserciones aprobadas contra Azure](pruebas-sprint-2-3.json).
Los registros contienen las respuestas del presupuesto al 90 %, notificación
`delivered`, lectura inicial HTTP 201, duplicado HTTP 200, una sola lectura y
ausencia de transacciones financieras generadas por la telemetría.

La identidad de esa prueba es `evidence-ab6a6a17-9d35-4e57-a158-5b4d78b5eee8`.
El medidor es `6cbb0a3e-a52b-46d8-919f-d29c49f7046f` y el identificador de
lectura es `reading-ab6a6a17-9d35-4e57-a158-5b4d78b5eee8`.
Postman Desktop consultó el presupuesto, la notificación, el dispositivo y
reenvió esa lectura; el servidor devolvió el original sin volver a sumarla.

También se aprobó el recorrido automatizado del navegador en escritorio y
móvil, con el usuario sintético `browser-40408694`.

## Trazabilidad

Backend desplegado: `4ba9f69f1e7cfa078d74f25e5205475c233b076d`.
Frontend desplegado: `d4f5e8d06667297c25dd23dc40da0dd77bab5062`.
Las actualizaciones posteriores de README y pruebas no cambian los archivos
del frontend que se sirven en Azure.

Scripts de reproducción: [consulta Azure](../../scripts/verificar_cloud_azure.py),
[captura CMD](../../scripts/capturar_cloud_cmd.py),
[captura nativa](../../scripts/capturar_ventana_cloud.py),
[Swagger](../../scripts/capturar_cloud_swagger.py) y
[frontend](../../scripts/capturar_cloud_front.py).

[Sección 5.4 del reporte](../../capitulos/05-implementacion.md#54-cloud-architecture-deployment).
[PDF para revisión](../../entrega/FinanZen-Cloud-Architecture-Deployment.pdf)
y [Word editable](../../entrega/FinanZen-Cloud-Architecture-Deployment.docx).
