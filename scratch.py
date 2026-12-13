import docker
client=docker.from_env()
print(type(client.version()))
print(type(client))
print(type(client.containers))
print(type(client.images))
containers=client.containers.list(all=True)
print(containers)
for container in containers:
    print(container.name,container.status)
print(containers.get("blue"))



                                
if __name__=="__main__":
    for name,net in [("t1","kadavu-net"),("t5","kadavu-net"),("t6","thankan")]:
        try:
            stop_and_remove(name)
            c=start_container(image_tag="hello-world:latest",container_name=name,container_network=net)
            print("Started",c.name)
        except ContainerStartFailed as err:
            print("Failed with error:",err)
    for name,net in [("t1","kadavu-net"),("only-create","kadavu-net"),("t4","kadavu-net"),("doesnotexistlolly","kadavu-net")]:
        print(get_status(name))
    for proxy in ["kadavu-proxy", "no-such-proxy"]:
        try:
            print(proxy, reload_nginx(proxy))
        except (NginxConfigInvalid, ReloadNginxFailed) as e:
            print(proxy, type(e).__name__, e)
    for target in ["t1", "no-such-container","kadavu-proxy"]:
        try:
            for chunk in stream_logs(target):
                print(chunk, end="")
        except StreamLogsFailed as e:
            print(target, "->", e)
