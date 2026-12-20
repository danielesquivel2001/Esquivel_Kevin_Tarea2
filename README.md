# Portal de Pedidos — CI/CD y Modo Mantenimiento
## Modo de mantenimiento (`MAINTENANCE_MODE`)
La aplicación `portal-pedidos` (`app/main.py`) evalúa la variable de entorno `MAINTENANCE_MODE` al consultar `/salud`:


- `MAINTENANCE_MODE=true`: responde **HTTP 503** con `"estado": "mantenimiento"`.
https://github.com/danielesquivel2001/Esquivel_Kevin_Tarea2/actions/runs/50687882248/job/156408226731


- `MAINTENANCE_MODE=false` (o no definida): responde **HTTP 200** con `"estado": "activo"`.
https://github.com/danielesquivel2001/Esquivel_Kevin_Tarea2/actions/runs/50687776259
