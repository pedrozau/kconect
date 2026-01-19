"""
Exemplo de uso do módulo Settings
==================================

Este arquivo demonstra como usar o módulo settings para gerenciar
diretórios de forma multiplataforma.
"""

import sys
from pathlib import Path

# Adiciona o diretório pai ao path para importar o módulo
sys.path.insert(0, str(Path(__file__).parent.parent))

from settings_helper import DirectoryManager, get_directories, choose_directory, ensure_directory


def example_1_get_all_directories():
    """Exemplo 1: Obter todos os diretórios do sistema"""
    print("\n" + "=" * 70)
    print("EXEMPLO 1: Obter todos os diretórios")
    print("=" * 70)
    
    # Usando a função de conveniência
    dirs = get_directories()
    
    print(f"\n🖥️  Sistema Operacional: {dirs['os']}")
    print(f"📋 Detalhes: {dirs['os_details']['system']} {dirs['os_details']['release']}")
    print(f"🏗️  Arquitetura: {dirs['os_details']['machine']}")
    
    print("\n📁 Diretórios disponíveis:\n")
    for name, info in dirs['directories'].items():
        status = "✅" if info['exists'] else "❌"
        writable = "🔓" if info['is_writable'] else "🔒"
        print(f"  {status} {writable} {info['name']:12} → {info['path']}")


def example_2_choose_specific_directory():
    """Exemplo 2: Escolher um diretório específico"""
    print("\n" + "=" * 70)
    print("EXEMPLO 2: Escolher diretório específico")
    print("=" * 70)
    
    # Escolher o diretório de Downloads
    downloads = choose_directory('downloads')
    
    print(f"\n📥 Diretório de Downloads:")
    print(f"   Nome: {downloads['name']}")
    print(f"   Caminho: {downloads['path']}")
    print(f"   Existe: {'Sim ✅' if downloads['exists'] else 'Não ❌'}")
    print(f"   Gravável: {'Sim 🔓' if downloads['is_writable'] else 'Não 🔒'}")


def example_3_custom_directory():
    """Exemplo 3: Usar um caminho personalizado"""
    print("\n" + "=" * 70)
    print("EXEMPLO 3: Caminho personalizado")
    print("=" * 70)
    
    # Usar um caminho personalizado
    custom = choose_directory(custom_path="~/meus_videos")
    
    print(f"\n🎬 Diretório personalizado:")
    print(f"   Caminho: {custom['path']}")
    print(f"   Existe: {'Sim ✅' if custom['exists'] else 'Não ❌'}")


def example_4_ensure_directory():
    """Exemplo 4: Garantir que um diretório existe (criar se necessário)"""
    print("\n" + "=" * 70)
    print("EXEMPLO 4: Garantir existência de diretório")
    print("=" * 70)
    
    # Criar um diretório para a aplicação kconect
    kconect_dir = ensure_directory(custom_path="~/kconect_data/videos")
    
    print(f"\n📂 Diretório kconect_data/videos:")
    print(f"   Caminho: {kconect_dir['path']}")
    print(f"   Criado agora: {'Sim 🆕' if kconect_dir['created'] else 'Não (já existia)'}")
    print(f"   Existe: {'Sim ✅' if kconect_dir['exists'] else 'Não ❌'}")
    print(f"   Gravável: {'Sim 🔓' if kconect_dir['is_writable'] else 'Não 🔒'}")


def example_5_using_manager_class():
    """Exemplo 5: Usar a classe DirectoryManager diretamente"""
    print("\n" + "=" * 70)
    print("EXEMPLO 5: Usando DirectoryManager (orientado a objetos)")
    print("=" * 70)
    
    # Criar instância do gerenciador
    manager = DirectoryManager()
    
    print(f"\n🔍 Sistema detectado: {manager.os_type.value}")
    print(f"🏠 Diretório home: {manager.home_dir}")
    
    # Listar conteúdo do diretório Downloads
    print(f"\n📋 Conteúdo do diretório Downloads (primeiros 10 itens):")
    contents = manager.list_directory_contents('downloads')
    
    for i, item in enumerate(contents[:10]):
        icon = "📁" if item['is_directory'] else "📄"
        size = f" ({item.get('size_bytes', 0):,} bytes)" if item['is_file'] else ""
        print(f"   {icon} {item['name']}{size}")
    
    if len(contents) > 10:
        print(f"   ... e mais {len(contents) - 10} itens")


def example_6_json_export():
    """Exemplo 6: Exportar informações para JSON"""
    print("\n" + "=" * 70)
    print("EXEMPLO 6: Exportar para JSON")
    print("=" * 70)
    
    manager = DirectoryManager()
    json_output = manager.to_json(indent=2)
    
    print("\n📄 JSON gerado (primeiros 600 caracteres):")
    print("-" * 70)
    print(json_output[:600] + "..." if len(json_output) > 600 else json_output)
    print("-" * 70)
    
    # Salvar em arquivo
    output_file = Path.home() / "kconect_directories.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(json_output)
    
    print(f"\n💾 JSON salvo em: {output_file}")


def example_7_error_handling():
    """Exemplo 7: Tratamento de erros"""
    print("\n" + "=" * 70)
    print("EXEMPLO 7: Tratamento de erros")
    print("=" * 70)
    
    try:
        # Tentar escolher um diretório inválido
        invalid = choose_directory('diretorio_invalido')
    except ValueError as e:
        print(f"\n❌ Erro esperado capturado:")
        print(f"   {e}")
    
    # Tentar criar um diretório em local sem permissão (exemplo)
    print(f"\n⚠️  Tentando criar diretório em local potencialmente restrito:")
    try:
        restricted = ensure_directory(custom_path="/root/test_kconect")
        
        if 'error' in restricted:
            print(f"   ❌ {restricted['error']}")
        else:
            print(f"   ✅ Criado com sucesso: {restricted['path']}")
    except PermissionError as e:
        print(f"   ❌ Erro de permissão capturado: {e}")


def main():
    """Função principal que executa todos os exemplos"""
    print("\n" + "🚀" * 35)
    print("MÓDULO SETTINGS - Exemplos de Uso")
    print("🚀" * 35)
    
    # Executar todos os exemplos
    example_1_get_all_directories()
    example_2_choose_specific_directory()
    example_3_custom_directory()
    example_4_ensure_directory()
    example_5_using_manager_class()
    example_6_json_export()
    example_7_error_handling()
    
    print("\n" + "=" * 70)
    print("✅ Todos os exemplos executados com sucesso!")
    print("=" * 70)
    print()


if __name__ == "__main__":
    main()
