from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROXMOX_HOST: str = "192.168.122.240" # Mock
    PROXMOX_USER: str = "root@pam"
    PROXMOX_TOKEN_NAME: str = "myToken"
    PROXMOX_TOKEN_VALUE: str = "5b5e9be0-4a26-42f6-95aa-d400cf3429fa"
    # Proxmox node name (match the node visible in Proxmox GUI)
    PROXMOX_NODE: str = "node1"
    

    class Config:
        env_file = ".env"

settings = Settings()
