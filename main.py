import docker, json
from datetime import datetime, timezone

client = docker.from_env()

info = client.info()
data = {"docker_version": info['ServerVersion'], "total": len(client.containers.list())}

for c in client.containers.list():
    stats = c.stats(stream=False)
    started_at_str = c.attrs['State']['StartedAt']
    started_at = datetime.fromisoformat(started_at_str.replace('Z', '+00:00'))
    uptime = datetime.now(timezone.utc) - started_at

    data[c.id] = {
        "status": c.status,
        "image": c.attrs['Config']['Image'],
        "cpu": stats['cpu_stats']['cpu_usage']['total_usage'],
        "mem": stats['memory_stats'].get('usage', 0),
        "ip": c.attrs['NetworkSettings']['IPAddress'],
        "ports": c.attrs['NetworkSettings']['Ports'],
        "created": c.attrs['Created'],
        "uptime": uptime
    }

with open("docker_data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=4, ensure_ascii=False)
