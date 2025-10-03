import pulumi
import pulumi_azure_native as azure

# -----------------------
# 1. Resource Group
# -----------------------
resource_group = azure.resources.ResourceGroup("rg-tp1")

# -----------------------
# 2. Storage Account + Blob Container (hébergement statique)
# -----------------------
storage_account = azure.storage.StorageAccount(
    "stp1storage",
    resource_group_name=resource_group.name,
    sku=azure.storage.SkuArgs(
        name="Standard_LRS"
    ),
    kind="StorageV2",
    allow_blob_public_access=True
)

storage_container = azure.storage.BlobContainer(
    "static-container-2",
    account_name=storage_account.name,
    public_access="Blob",
    resource_group_name=resource_group.name
)

# Ajouter un fichier statique (index.html)
blob = azure.storage.Blob(
    "index-html",
    resource_group_name=resource_group.name,
    account_name=storage_account.name,
    container_name=storage_container.name,
    blob_name="index.html",
    type="Block",
    source=pulumi.AssetArchive({
        ".": pulumi.FileAsset("index.html")
    })
)


# -----------------------
# 3. Déploiement Nginx via Azure Container Instance
# -----------------------
container_group = azure.containerinstance.ContainerGroup(
    "nginx-container",
    resource_group_name=resource_group.name,
    os_type="Linux",
    containers=[azure.containerinstance.ContainerArgs(
        name="nginx",
        image="mcr.microsoft.com/azuredocs/aci-helloworld",
        resources=azure.containerinstance.ResourceRequirementsArgs(
            requests=azure.containerinstance.ResourceRequestsArgs(
                cpu=1,
                memory_in_gb=1
            )
        ),
        ports=[azure.containerinstance.ContainerPortArgs(port=80)]
    )],
    ip_address=azure.containerinstance.IpAddressArgs(
        ports=[azure.containerinstance.PortArgs(port=80, protocol="Tcp")],
        type="Public"
    )
)

# -----------------------
# 4. Outputs
# -----------------------
pulumi.export("resource_group", resource_group.name)
pulumi.export("storage_account", storage_account.name)
pulumi.export("static_url", pulumi.Output.concat("https://", storage_account.name, ".blob.core.windows.net/", storage_container.name, "/index.html"))
pulumi.export("nginx_url", pulumi.Output.concat("http://", container_group.ip_address.apply(lambda ip: ip.ip)))
