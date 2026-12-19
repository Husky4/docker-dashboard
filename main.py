import docker, json

from flask import Flask, jsonify

from datetime import datetime, timezone


app = Flask(__name__)

client = docker.from_env()


@app.route("/info", methods=["GET"])

def get_docker_info():

    info = client.info()

    data = {"docker_version": info['ServerVersion'], "total": len(client.containers.list()), "containers": []}


    for c in client.containers.list():

        stats = c.stats(stream=False)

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


        data["containers"].append({

            "id": c.short_id,

            "status": c.status,

            "image": c.attrs['Config']['Image'],

            "cpu": stats['cpu_stats']['cpu_usage']['total_usage'],

            "mem": stats['memory_stats'].get('usage', 0),

            "ports": ports,

            "created": c.attrs['Created'],

            "uptime": str(uptime)

        })


    with open("docker_data.json", "w", encoding="utf-8") as f:

        json.dump(data, f, indent=4, ensure_ascii=False)


    return jsonify(data)


if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000)
