"""
Settings Module - Cross-platform Directory Management
=====================================================

Este módulo fornece funcionalidades para detectar automaticamente o sistema operacional
e gerenciar diretórios de forma dinâmica e multiplataforma.

Funcionalidades:
- Detecção automática do sistema operacional (Windows, Linux, macOS)
- Obtenção dinâmica de pastas principais do sistema
- Listagem de diretórios com caminhos absolutos
- Seleção de diretórios (automática ou manual)
- Criação automática de diretórios inexistentes

Autor: Antigravity AI
Data: 2025-11-28
"""

import os
import platform
import json
from pathlib import Path
from typing import Dict, List, Optional, Union
from enum import Enum


class OSType(Enum):
    """Enumeração dos tipos de sistemas operacionais suportados."""
    WINDOWS = "Windows"
    LINUX = "Linux"
    MACOS = "macOS"
    UNKNOWN = "Unknown"


class DirectoryManager:
    """
    Gerenciador de diretórios multiplataforma.
    
    Esta classe fornece métodos para detectar o sistema operacional,
    obter diretórios padrão do sistema e gerenciar a criação de pastas.
    """
    
    def __init__(self):
        """Inicializa o gerenciador de diretórios."""
        self.os_type = self._detect_os()
        self.home_dir = Path.home()
        self.directories = self._get_system_directories()
    
    def _detect_os(self) -> OSType:
        """
        Detecta automaticamente o sistema operacional.
        
        Returns:
            OSType: Tipo do sistema operacional detectado
        """
        system = platform.system()
        
        if system == "Windows":
            return OSType.WINDOWS
        elif system == "Linux":
            return OSType.LINUX
        elif system == "Darwin":  # macOS
            return OSType.MACOS
        else:
            return OSType.UNKNOWN
    
    def _get_system_directories(self) -> Dict[str, Path]:
        """
        Obtém os diretórios principais do sistema de forma dinâmica.
        
        Returns:
            Dict[str, Path]: Dicionário com nome e caminho dos diretórios
        """
        directories = {
            "home": self.home_dir
        }
        
        # Diretórios comuns em todos os sistemas
        common_dirs = {
            "documents": "Documents",
            "downloads": "Downloads",
            "videos": "Videos",
            "pictures": "Pictures",
            "desktop": "Desktop",
            "music": "Music"
        }
        
        # Ajustes específicos por sistema operacional
        if self.os_type == OSType.WINDOWS:
            # Windows usa nomes em inglês ou localizado
            for key, folder_name in common_dirs.items():
                dir_path = self.home_dir / folder_name
                # Tenta também versões localizadas comuns
                if not dir_path.exists():
                    localized_names = {
                        "documents": "Documentos",
                        "downloads": "Downloads",
                        "videos": "Vídeos",
                        "pictures": "Imagens",
                        "desktop": "Área de Trabalho",
                        "music": "Música"
                    }
                    dir_path = self.home_dir / localized_names.get(key, folder_name)
                
                directories[key] = dir_path
                
        elif self.os_type == OSType.LINUX:
            # Linux: tenta usar XDG user directories
            xdg_dirs = {
                "documents": self._get_xdg_dir("DOCUMENTS"),
                "downloads": self._get_xdg_dir("DOWNLOAD"),
                "videos": self._get_xdg_dir("VIDEOS"),
                "pictures": self._get_xdg_dir("PICTURES"),
                "desktop": self._get_xdg_dir("DESKTOP"),
                "music": self._get_xdg_dir("MUSIC")
            }
            
            for key, xdg_path in xdg_dirs.items():
                if xdg_path:
                    directories[key] = xdg_path
                else:
                    # Fallback para nomes padrão
                    directories[key] = self.home_dir / common_dirs[key]
                    
        elif self.os_type == OSType.MACOS:
            # macOS usa nomes em inglês
            for key, folder_name in common_dirs.items():
                directories[key] = self.home_dir / folder_name
        
        else:
            # Sistema desconhecido: usa nomes padrão
            for key, folder_name in common_dirs.items():
                directories[key] = self.home_dir / folder_name
        
        return directories
    
    def _get_xdg_dir(self, dir_type: str) -> Optional[Path]:
        """
        Obtém diretório XDG no Linux.
        
        Args:
            dir_type: Tipo do diretório XDG (ex: DOCUMENTS, DOWNLOAD)
            
        Returns:
            Optional[Path]: Caminho do diretório ou None se não encontrado
        """
        try:
            xdg_config = self.home_dir / ".config" / "user-dirs.dirs"
            if xdg_config.exists():
                with open(xdg_config, 'r') as f:
                    for line in f:
                        if line.startswith(f"XDG_{dir_type}_DIR"):
                            # Extrai o caminho da linha
                            path_str = line.split('=')[1].strip().strip('"')
                            # Substitui $HOME pelo caminho real
                            path_str = path_str.replace("$HOME", str(self.home_dir))
                            return Path(path_str)
        except Exception:
            pass
        
        return None
    
    def get_directories(self) -> Dict[str, Dict[str, Union[str, bool]]]:
        """
        Retorna todos os diretórios detectados com informações detalhadas.
        
        Returns:
            Dict: Dicionário contendo:
                - os: Sistema operacional detectado
                - directories: Lista de diretórios com nome, caminho e existência
        """
        result = {
            "os": self.os_type.value,
            "os_details": {
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine()
            },
            "directories": {}
        }
        
        for name, path in self.directories.items():
            result["directories"][name] = {
                "name": name.capitalize(),
                "path": str(path.absolute()),
                "exists": path.exists(),
                "is_writable": os.access(path.parent if not path.exists() else path, os.W_OK)
            }
        
        return result
    
    def choose_directory(
        self, 
        directory_name: Optional[str] = None,
        custom_path: Optional[str] = None
    ) -> Dict[str, Union[str, bool]]:
        """
        Escolhe um diretório específico.
        
        Args:
            directory_name: Nome do diretório (ex: 'documents', 'downloads')
                          Se None, retorna o diretório home
            custom_path: Caminho personalizado (opcional)
            
        Returns:
            Dict: Informações sobre o diretório selecionado
            
        Raises:
            ValueError: Se o nome do diretório for inválido
            PermissionError: Se não houver permissão para acessar o diretório
        """
        if custom_path:
            selected_path = Path(custom_path).expanduser().absolute()
            selected_name = "custom"
        elif directory_name:
            directory_name = directory_name.lower()
            if directory_name not in self.directories:
                raise ValueError(
                    f"Diretório '{directory_name}' não encontrado. "
                    f"Opções disponíveis: {', '.join(self.directories.keys())}"
                )
            selected_path = self.directories[directory_name]
            selected_name = directory_name
        else:
            selected_path = self.home_dir
            selected_name = "home"
        
        # Verificar existência com tratamento de erro de permissão
        try:
            exists = selected_path.exists()
            is_writable = os.access(
                selected_path.parent if not exists else selected_path, 
                os.W_OK
            )
        except PermissionError:
            # Se não temos permissão para verificar, assumimos que não existe e não é gravável
            exists = False
            is_writable = False
        
        return {
            "name": selected_name,
            "path": str(selected_path.absolute()),
            "exists": exists,
            "is_writable": is_writable
        }
    
    def ensure_directory(
        self, 
        directory_name: Optional[str] = None,
        custom_path: Optional[str] = None,
        create_parents: bool = True
    ) -> Dict[str, Union[str, bool]]:
        """
        Garante que um diretório existe, criando-o se necessário.
        
        Args:
            directory_name: Nome do diretório (ex: 'documents', 'downloads')
            custom_path: Caminho personalizado (opcional)
            create_parents: Se True, cria diretórios pais se necessário
            
        Returns:
            Dict: Informações sobre o diretório, incluindo se foi criado
            
        Raises:
            ValueError: Se o nome do diretório for inválido
            PermissionError: Se não houver permissão para criar o diretório
        """
        dir_info = self.choose_directory(directory_name, custom_path)
        dir_path = Path(dir_info["path"])
        
        created = False
        error = None
        
        if not dir_path.exists():
            try:
                dir_path.mkdir(parents=create_parents, exist_ok=True)
                created = True
            except PermissionError as e:
                error = f"Sem permissão para criar o diretório: {str(e)}"
            except Exception as e:
                error = f"Erro ao criar o diretório: {str(e)}"
        
        result = {
            "name": dir_info["name"],
            "path": str(dir_path.absolute()),
            "exists": dir_path.exists(),
            "created": created,
            "is_writable": os.access(dir_path, os.W_OK) if dir_path.exists() else False
        }
        
        if error:
            result["error"] = error
        
        return result
    
    def to_json(self, indent: int = 2) -> str:
        """
        Converte as informações dos diretórios para JSON.
        
        Args:
            indent: Número de espaços para indentação
            
        Returns:
            str: String JSON formatada
        """
        return json.dumps(self.get_directories(), indent=indent, ensure_ascii=False)
    
    def list_directory_contents(
        self, 
        directory_name: Optional[str] = None,
        custom_path: Optional[str] = None,
        include_hidden: bool = False
    ) -> List[Dict[str, Union[str, bool, int]]]:
        """
        Lista o conteúdo de um diretório.
        
        Args:
            directory_name: Nome do diretório
            custom_path: Caminho personalizado
            include_hidden: Se True, inclui arquivos/pastas ocultos
            
        Returns:
            List[Dict]: Lista de itens no diretório
        """
        dir_info = self.choose_directory(directory_name, custom_path)
        dir_path = Path(dir_info["path"])
        
        if not dir_path.exists():
            return []
        
        contents = []
        
        try:
            for item in dir_path.iterdir():
                # Pula arquivos ocultos se não solicitado
                if not include_hidden and item.name.startswith('.'):
                    continue
                
                item_info = {
                    "name": item.name,
                    "path": str(item.absolute()),
                    "is_directory": item.is_dir(),
                    "is_file": item.is_file(),
                }
                
                if item.is_file():
                    try:
                        item_info["size_bytes"] = item.stat().st_size
                    except:
                        item_info["size_bytes"] = 0
                
                contents.append(item_info)
        except PermissionError:
            pass
        
        return contents


# Funções de conveniência para uso direto
def get_directories() -> Dict[str, Dict[str, Union[str, bool]]]:
    """
    Função de conveniência: retorna todos os diretórios detectados.
    
    Returns:
        Dict: Informações sobre todos os diretórios do sistema
    """
    manager = DirectoryManager()
    return manager.get_directories()


def choose_directory(
    directory_name: Optional[str] = None,
    custom_path: Optional[str] = None
) -> Dict[str, Union[str, bool]]:
    """
    Função de conveniência: escolhe um diretório específico.
    
    Args:
        directory_name: Nome do diretório (ex: 'documents', 'downloads')
        custom_path: Caminho personalizado (opcional)
        
    Returns:
        Dict: Informações sobre o diretório selecionado
    """
    manager = DirectoryManager()
    return manager.choose_directory(directory_name, custom_path)


def ensure_directory(
    directory_name: Optional[str] = None,
    custom_path: Optional[str] = None,
    create_parents: bool = True
) -> Dict[str, Union[str, bool]]:
    """
    Função de conveniência: garante que um diretório existe.
    
    Args:
        directory_name: Nome do diretório
        custom_path: Caminho personalizado
        create_parents: Se True, cria diretórios pais
        
    Returns:
        Dict: Informações sobre o diretório
    """
    manager = DirectoryManager()
    return manager.ensure_directory(directory_name, custom_path, create_parents)


# Exemplo de uso
if __name__ == "__main__":
    # Criar instância do gerenciador
    manager = DirectoryManager()
    
    print("=" * 60)
    print("SETTINGS MODULE - Demonstração")
    print("=" * 60)
    print()
    
    # 1. Obter todos os diretórios
    print("1. Diretórios detectados:")
    print("-" * 60)
    dirs_info = manager.get_directories()
    print(f"Sistema Operacional: {dirs_info['os']}")
    print(f"Detalhes: {dirs_info['os_details']['system']} {dirs_info['os_details']['release']}")
    print()
    print("Diretórios disponíveis:")
    for name, info in dirs_info['directories'].items():
        status = "✓" if info['exists'] else "✗"
        print(f"  {status} {info['name']:12} → {info['path']}")
    print()
    
    # 2. Escolher um diretório específico
    print("2. Escolher diretório 'downloads':")
    print("-" * 60)
    downloads = manager.choose_directory('downloads')
    print(f"Nome: {downloads['name']}")
    print(f"Caminho: {downloads['path']}")
    print(f"Existe: {downloads['exists']}")
    print(f"Gravável: {downloads['is_writable']}")
    print()
    
    # 3. Garantir que um diretório existe
    print("3. Garantir diretório personalizado:")
    print("-" * 60)
    custom_dir = manager.ensure_directory(
        custom_path="~/kconect_data/videos"
    )
    print(f"Caminho: {custom_dir['path']}")
    print(f"Criado agora: {custom_dir['created']}")
    print(f"Existe: {custom_dir['exists']}")
    print()
    
    # 4. Exportar para JSON
    print("4. Exportar para JSON:")
    print("-" * 60)
    json_output = manager.to_json(indent=2)
    print(json_output[:500] + "..." if len(json_output) > 500 else json_output)
    print()
    
    print("=" * 60)
    print("Demonstração concluída!")
    print("=" * 60)
