import docker

client = docker.from_env()

info = client.info()
print(f"Docker version: {info['ServerVersion']}")

for c in client.containers.list():
    stats = c.stats(stream=False)
    print(f"{c.name} | Image: {c.attrs['Config']['Image']} | "
          f"CPU: {stats['cpu_stats']['cpu_usage']['total_usage']} | "
          f"Mem: {stats['memory_stats'].get('usage', 0)}")