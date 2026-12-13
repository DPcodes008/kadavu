import docker
client = docker.from_env()

class ImageNotAvailable(Exception):
    pass

class ContainerStartFailed(Exception):
    pass

class FetchContainerError(Exception):
    pass

class CleanupFailed(Exception):
    pass

class StatusCheckFailed(Exception):
    pass

class NginxConfigInvalid(Exception):
    pass

class ReloadNginxFailed(Exception):
    pass

class StreamLogsFailed(Exception):
    pass

def ensure_image(image_tag):
    try:
        image = client.images.get(image_tag)
        print(f"'{image_tag}' is found locally")
    except docker.errors.ImageNotFound:
        try:
            print(f"'{image_tag}' is not found locally. Pulling '{image_tag}'")
            image = client.images.pull(image_tag)
        except docker.errors.NotFound as e:
            raise ImageNotAvailable(f"Error:{e}")from e
        except docker.errors.APIError as e:
            raise ImageNotAvailable(f"Error:{e}")from e
    return image

def find_container(container_name):
    try:
        return client.containers.get(container_name)
    except docker.errors.NotFound as e:
        return None
    except docker.errors.APIError as e:
        raise FetchContainerError(f"Error: {e}")from e

def start_container(image_tag,container_name,container_network="kadavu-net",container_labels=None):
    try:
        if find_container(container_name) is not None:
            raise ContainerStartFailed(f"Container '{container_name}' already exists")
    except FetchContainerError as e:
        raise ContainerStartFailed(f"Container check failed': {e}" )from e
    try:
        ensure_image(image_tag)
    except ImageNotAvailable as e:
        raise ContainerStartFailed(f"Image '{image_tag}' unavailable: {e}")from e
    try:
        container=client.containers.run(image=image_tag,name=container_name,detach=True,network=container_network,labels=container_labels)
    except docker.errors.APIError as e:
        stop_and_remove(container_name)
        raise ContainerStartFailed(f"Could not start '{container_name}': {e}" )from e
    return container

def stop_and_remove(container_name):
    try:
        container=find_container(container_name)
    except FetchContainerError as e:
        raise CleanupFailed(f"Container finding failed:{e}")from e 
    if container is None:
        return False    
    try:
        container.stop()
    except docker.errors.APIError as e:
        raise CleanupFailed(f"Container stopping failed:{e}")from e
    try:
        container.remove()
    except docker.errors.APIError as e:
        raise CleanupFailed(f"Container removing failed:{e}")from e    
    return True    

def get_status(container_name):
    exit_code=None
    try:
        container=find_container(container_name)
    except FetchContainerError as e:
        raise StatusCheckFailed(f"Status checking failed:{e}")from e 
    if container is None:
        status="not_found"
    else:
        status=container.status
        if(status=="exited"):  
            exit_code=container.attrs["State"]["ExitCode"]
    return {"container_name":container_name,"status":status,"exit_code":exit_code}

def reload_nginx(proxy_container_name):
    try:
        container= find_container(proxy_container_name)
    except FetchContainerError as e:
        raise ReloadNginxFailed(f"Error: {e}")from e
    if container is not None:
        try:
            result=container.exec_run("nginx -t")
            if result.exit_code!=0:
                raise NginxConfigInvalid(f"Config invalid: {result.output.decode()}")
            elif result.exit_code==0:
                result=container.exec_run("nginx -s reload")
                if result.exit_code!=0:
                    raise ReloadNginxFailed(f"Reload failed: {result.output.decode()}")
                elif result.exit_code==0:
                    return True
        except docker.errors.APIError as e:
            raise ReloadNginxFailed(f"Error: {e}")from e
    else:
        raise ReloadNginxFailed(f"{proxy_container_name} does not exist")
    return False

def stream_logs(container_name, follow=False):
    try:
        container= find_container(container_name)
    except FetchContainerError as e:
        raise StreamLogsFailed(f"Error: {e}")from e
    if container is not None:
        try:
            logs=container.logs(follow=follow,stream=True)
        except docker.errors.APIError as e:
            raise StreamLogsFailed(f"Error: {e}")from e
        for log in logs:
            yield log.decode()
    else:
        raise StreamLogsFailed(f"{container_name} does not exist")