# Deployment

To deploy our application, we start with the image we intend to use for our application, with a specific tag (in this case, using the GitHub commit hash). The initial YAML files needed for Kubernetes include a Deployment for both the application and Redis, a Service for both the application and Redis, and a namespace.

In the deployment YAMLs, a template for the pods is created. For the application as a base there are specifications for the following: `readinessProbe`, `livenessProbe`, `startupProbe`; to check if the app is live and ready. There are two `initContainers` to check if the Redis DNS and service are ready, being `init-verify-redis-service-dns` and `init-verify-redis-ready`. The `imagePullPolicy` is set to `IfNotPresent` as the local image is intended to be used. An environment variable for the Redis connection is set, using the DNS and correct port. In the Redis deployment, a basic configuration can be used, with the official Redis image.

The service YAMLs exist to help give the pods a endpoint that can be connected to, so the port and targetPort should be set, in this case for the application both ports as 8000 and for Redis both ports as 6379.

From here, we can create a Kustomization file which will group the above files, so any change in the Kustomization will be reflected across those files (such as namespace). Furthermore with Kustomization, we can create sets of overlays, such as for dev or production, each having their own directory. 

For dev overlays, there is a namespace YAML which creates the namespace, and the Kustomization YAML points to the necessary files, being the namespace, and the directory in which the Kustomization YAML for the deployment/service files are in. Patches can also be specified in the Kustomization YAML. An individual YAML is created for the patch (for example, a `LoadBalancer`), then noted with the type as a patch in the Kustomization file.

For the prod overlays, the Kustomization file is not too different but two more files are included, being a `HorizontalPodAutoscaler` and a `VirtualService`, for scaling and networking. The `VirtualService` needs to point to the correct host and gateway, and list out endpoints that will be redirected to paths with the host URL (such as `lab/...` to `namespace.mids255.com/lab/...`). The service needs to be set to the DNS of the application service (set in the base). The Kustomization then applies to the base as well as the HPA and virtual service, and then also sets the intended image name and tag.

Finally to deploy the application, given the Kustomization files grouping files in the base and overlays, and the namespace already existing (if not, it should be created first), `kubectl apply -k` can be used with the Kustomization file in the prod overlay.
