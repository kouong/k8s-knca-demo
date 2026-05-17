# Cleanup Notes

Delete the whole demo namespace:

```bash
kubectl delete namespace k8s-kcna-demo
```

Optional cleanup checks:

```bash
kubectl get pvc,pv
kubectl get ingress --all-namespaces
kubectl get pods --all-namespaces
```

If you added this host entry on Windows for Ingress, you can remove it later:

```text
127.0.0.1 taskapp.local
```
