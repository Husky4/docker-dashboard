import docker
from flask import Flask, jsonify
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor

app = Flask(__name__)
client = docker.from_env()

def get_container_data(c):
    stats = c.stats(stream=False, one_shot=True)
    started_at_str = c.attrs['State']['StartedAt']
    started_at = datetime.fromisoformat(started_at_str.replace('Z', '+00:00'))
    uptime = datetime.now(timezone.utc) - started_at

    raw_ports = c.attrs['NetworkSettings']['Ports'] or {}
    ports = []
    for container_port, mappings in raw_ports.items():
        if not mappings:
            ports.append({
                "container_port": container_port,
                "host_ip": None,
                "host_port": None
            })
        else:
            for m in mappings:
                ports.append({
                    "container_port": container_port,
                    "host_ip": m.get("HostIp"),
                    "host_port": m.get("HostPort")
                })

    return {
        "id": c.short_id,
        "name": c.name,
        "status": c.status,
        "image": c.attrs['Config']['Image'],
        "cpu": stats['cpu_stats']['cpu_usage']['total_usage'],
        "mem": stats['memory_stats'].get('usage', 0),
        "ports": ports,
        "created": c.attrs['Created'],
        "uptime": str(uptime)
    }

@app.route("/info", methods=["GET"])
def get_docker_info():
    info = client.info()
    containers_list = client.containers.list(all=True)

    with ThreadPoolExecutor(max_workers=10) as executor:
        containers = list(executor.map(get_container_data, containers_list))

    data = {
        "docker_version": info['ServerVersion'],
        "total": len(containers_list),
        "containers": containers
    }

    return jsonify(data)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
