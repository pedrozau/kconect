"""
Integração do módulo Settings com o projeto kconect
====================================================

Este arquivo demonstra como integrar o módulo settings com a aplicação kconect
para gerenciar diretórios de vídeos, thumbnails e cache de forma dinâmica.
"""

import os
import json
from pathlib import Path
import sys

# Adiciona o diretório pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from settings_helper import DirectoryManager


class KconectSettings:
    """
    Gerenciador de configurações do kconect usando o módulo settings.
    """
    
    def __init__(self, config_file: str = None):
        """
        Inicializa as configurações do kconect.
        
        Args:
            config_file: Caminho para arquivo de configuração (opcional)
        """
        self.manager = DirectoryManager()
        self.config_file = config_file or str(Path.home() / '.kconect' / 'config.json')
        self.config = self._load_or_create_config()
    
    def _load_or_create_config(self) -> dict:
        """
        Carrega configuração existente ou cria uma nova.
        
        Returns:
            dict: Configuração do kconect
        """
        config_path = Path(self.config_file)
        
        if config_path.exists():
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Criar configuração padrão
            return self._create_default_config()
    
    def _create_default_config(self) -> dict:
        """
        Cria configuração padrão do kconect.
        
        Returns:
            dict: Configuração padrão
        """
        # Obter diretório de vídeos do sistema
        videos_dir = self.manager.choose_directory('videos')
        
        # Criar diretórios do kconect
        kconect_base = Path.home() / '.kconect'
        
        config = {
            'version': '1.0.0',
            'app_name': 'kconect',
            'system': {
                'os': self.manager.os_type.value,
                'home': str(self.manager.home_dir)
            },
            'directories': {
                'videos': str(Path(videos_dir['path']) / 'kconect'),
                'thumbnails': str(kconect_base / 'thumbnails'),
                'cache': str(kconect_base / 'cache'),
                'database': str(kconect_base / 'data'),
                'logs': str(kconect_base / 'logs')
            },
            'server': {
                'host': '0.0.0.0',
                'port': 5000,
                'debug': False
            },
            'video': {
                'allowed_extensions': ['.mp4', '.mkv', '.avi', '.mov', '.webm'],
                'thumbnail_size': [320, 180],
                'max_upload_size_mb': 500
            }
        }
        
        return config
    
    def setup_directories(self) -> dict:
        """
        Cria todos os diretórios necessários para o kconect.
        
        Returns:
            dict: Status da criação dos diretórios
        """
        results = {}
        
        for name, path in self.config['directories'].items():
            result = self.manager.ensure_directory(custom_path=path)
            results[name] = {
                'path': result['path'],
                'created': result['created'],
                'exists': result['exists'],
                'writable': result['is_writable']
            }
        
        return results
    
    def save_config(self):
        """Salva a configuração em arquivo JSON."""
        config_path = Path(self.config_file)
        
        # Garantir que o diretório de configuração existe
        self.manager.ensure_directory(custom_path=str(config_path.parent))
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
    
    def get_video_directory(self) -> str:
        """Retorna o diretório de vídeos."""
        return self.config['directories']['videos']
    
    def get_thumbnail_directory(self) -> str:
        """Retorna o diretório de thumbnails."""
        return self.config['directories']['thumbnails']
    
    def get_cache_directory(self) -> str:
        """Retorna o diretório de cache."""
        return self.config['directories']['cache']
    
    def get_database_directory(self) -> str:
        """Retorna o diretório do banco de dados."""
        return self.config['directories']['database']
    
    def get_logs_directory(self) -> str:
        """Retorna o diretório de logs."""
        return self.config['directories']['logs']
    
    def change_video_directory(self, new_path: str = None, directory_name: str = None):
        """
        Altera o diretório de vídeos.
        
        Args:
            new_path: Novo caminho personalizado
            directory_name: Nome do diretório do sistema (ex: 'videos', 'documents')
        """
        if new_path:
            dir_info = self.manager.choose_directory(custom_path=new_path)
        elif directory_name:
            dir_info = self.manager.choose_directory(directory_name)
        else:
            raise ValueError("Forneça new_path ou directory_name")
        
        self.config['directories']['videos'] = dir_info['path']
        self.save_config()
    
    def get_system_info(self) -> dict:
        """
        Retorna informações do sistema.
        
        Returns:
            dict: Informações do sistema operacional e diretórios
        """
        return self.manager.get_directories()
    
    def export_config(self, output_file: str = None) -> str:
        """
        Exporta a configuração para um arquivo.
        
        Args:
            output_file: Caminho do arquivo de saída
            
        Returns:
            str: Caminho do arquivo criado
        """
        if not output_file:
            output_file = str(Path.home() / 'kconect_config_export.json')
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)
        
        return output_file
    
    def print_summary(self):
        """Imprime um resumo das configurações."""
        print("\n" + "=" * 70)
        print("KCONECT - Resumo de Configurações")
        print("=" * 70)
        
        print(f"\n🖥️  Sistema Operacional: {self.config['system']['os']}")
        print(f"🏠 Diretório Home: {self.config['system']['home']}")
        
        print("\n📁 Diretórios:")
        for name, path in self.config['directories'].items():
            exists = "✅" if Path(path).exists() else "❌"
            print(f"  {exists} {name.capitalize():12} → {path}")
        
        print(f"\n🌐 Servidor:")
        print(f"  Host: {self.config['server']['host']}")
        print(f"  Porta: {self.config['server']['port']}")
        print(f"  Debug: {self.config['server']['debug']}")
        
        print(f"\n🎬 Vídeos:")
        print(f"  Extensões permitidas: {', '.join(self.config['video']['allowed_extensions'])}")
        print(f"  Tamanho máximo: {self.config['video']['max_upload_size_mb']} MB")
        
        print("\n" + "=" * 70)


def main():
    """Função principal de demonstração."""
    print("\n" + "🎬" * 35)
    print("KCONECT SETTINGS - Integração com Settings Module")
    print("🎬" * 35)
    
    # Criar instância das configurações
    settings = KconectSettings()
    
    # Configurar diretórios
    print("\n📂 Configurando diretórios do kconect...")
    results = settings.setup_directories()
    
    print("\nResultados:")
    for name, info in results.items():
        status = "🆕 Criado" if info['created'] else "✅ Existente"
        writable = "🔓" if info['writable'] else "🔒"
        print(f"  {status} {writable} {name.capitalize():12} → {info['path']}")
    
    # Salvar configuração
    print(f"\n💾 Salvando configuração em: {settings.config_file}")
    settings.save_config()
    
    # Mostrar resumo
    settings.print_summary()
    
    # Exportar configuração
    export_path = settings.export_config()
    print(f"\n📤 Configuração exportada para: {export_path}")
    
    # Exemplo de uso dos diretórios
    print("\n" + "=" * 70)
    print("Exemplo de uso dos diretórios:")
    print("=" * 70)
    print(f"\n📹 Salvar vídeos em: {settings.get_video_directory()}")
    print(f"🖼️  Salvar thumbnails em: {settings.get_thumbnail_directory()}")
    print(f"💾 Salvar cache em: {settings.get_cache_directory()}")
    print(f"🗄️  Salvar banco de dados em: {settings.get_database_directory()}")
    print(f"📝 Salvar logs em: {settings.get_logs_directory()}")
    
    print("\n" + "=" * 70)
    print("✅ Integração concluída com sucesso!")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
