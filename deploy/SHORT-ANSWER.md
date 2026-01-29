# Short Answer Questions

## What are the downsides of using `latest` as your docker image tag?

If `latest` is used as the image tag, every time the image is updated, whatever is associated with `latest` will change. This would then affect the entire deployment, every pod that uses that image will also update, so if the change would affect compatibility with other pods/services, this would be a problem. Furthermore if the image is updated multiple times in quick succession it would also be difficult to identify at what version the problem started occurring.

## What does `kustomize` do for us?

`kustomize` in our use case helps us reduce the number of files we need to change if we need to make a change. First we can group our deployments and services together into a namespace and just change the namespace name in the kustomize YAML, then we can utilize overlays to set different variables (like image name and tag) between dev and production and apply patches if necessary. We can select which files we want the kustomization to apply to and so reduce the number of changes in the original YAMLs, and reduce the risk of a typo or mistake in one file causing problems.
