# Settings Module - Documentação

## 📋 Visão Geral

O módulo **Settings** fornece funcionalidades completas para gerenciamento de diretórios multiplataforma, com detecção automática do sistema operacional e suporte para Windows, Linux e macOS.

## ✨ Funcionalidades

- ✅ **Detecção automática do sistema operacional** (Windows, Linux, macOS)
- ✅ **Obtenção dinâmica de pastas principais** do sistema
- ✅ **Listagem de diretórios** com caminhos absolutos
- ✅ **Seleção de diretórios** (automática ou manual)
- ✅ **Criação automática** de diretórios inexistentes
- ✅ **Suporte a caminhos personalizados**
- ✅ **Exportação para JSON**
- ✅ **Verificação de permissões** de escrita
- ✅ **Listagem de conteúdo** de diretórios

## 🚀 Instalação

O módulo usa apenas bibliotecas padrão do Python, não requer instalação de dependências externas.

```python
# Importar o módulo
from app.settings import DirectoryManager, get_directories, choose_directory, ensure_directory
```

## 📖 Uso Básico

### 1. Obter todos os diretórios do sistema

```python
from app.settings import get_directories

# Obter informações sobre todos os diretórios
dirs = get_directories()

print(f"Sistema Operacional: {dirs['os']}")
print(f"Diretórios disponíveis:")
for name, info in dirs['directories'].items():
    print(f"  {info['name']}: {info['path']}")
```

**Saída esperada:**
```json
{
  "os": "Linux",
  "os_details": {
    "system": "Linux",
    "release": "5.15.0",
    "version": "#1 SMP",
    "machine": "x86_64"
  },
  "directories": {
    "home": {
      "name": "Home",
      "path": "/home/usuario",
      "exists": true,
      "is_writable": true
    },
    "documents": {
      "name": "Documents",
      "path": "/home/usuario/Documents",
      "exists": true,
      "is_writable": true
    },
    "downloads": {
      "name": "Downloads",
      "path": "/home/usuario/Downloads",
      "exists": true,
      "is_writable": true
    }
    // ... outros diretórios
  }
}
```

### 2. Escolher um diretório específico

```python
from app.settings import choose_directory

# Escolher o diretório de Downloads
downloads = choose_directory('downloads')

print(f"Caminho: {downloads['path']}")
print(f"Existe: {downloads['exists']}")
print(f"Gravável: {downloads['is_writable']}")
```

### 3. Usar caminho personalizado

```python
from app.settings import choose_directory

# Usar um caminho personalizado
custom = choose_directory(custom_path="~/meus_videos")

print(f"Caminho: {custom['path']}")
```

### 4. Garantir que um diretório existe

```python
from app.settings import ensure_directory

# Criar diretório se não existir
kconect_dir = ensure_directory(custom_path="~/kconect_data/videos")

print(f"Caminho: {kconect_dir['path']}")
print(f"Criado agora: {kconect_dir['created']}")
print(f"Existe: {kconect_dir['exists']}")
```

## 🎯 Uso Avançado

### Usando a classe DirectoryManager

```python
from app.settings import DirectoryManager

# Criar instância do gerenciador
manager = DirectoryManager()

# Obter informações do sistema
print(f"Sistema: {manager.os_type.value}")
print(f"Home: {manager.home_dir}")

# Listar conteúdo de um diretório
contents = manager.list_directory_contents('downloads')
for item in contents:
    print(f"{item['name']} - {'Pasta' if item['is_directory'] else 'Arquivo'}")

# Exportar para JSON
json_output = manager.to_json(indent=2)
print(json_output)
```

### Listar conteúdo de diretórios

```python
manager = DirectoryManager()

# Listar conteúdo (sem arquivos ocultos)
contents = manager.list_directory_contents('documents')

# Listar conteúdo (incluindo arquivos ocultos)
all_contents = manager.list_directory_contents('documents', include_hidden=True)

for item in contents:
    if item['is_directory']:
        print(f"📁 {item['name']}")
    else:
        size_kb = item['size_bytes'] / 1024
        print(f"📄 {item['name']} ({size_kb:.2f} KB)")
```

## 📚 API Reference

### Funções de Conveniência

#### `get_directories()`

Retorna todos os diretórios detectados do sistema.

**Retorno:**
```python
Dict[str, Dict[str, Union[str, bool]]]
```

---

#### `choose_directory(directory_name=None, custom_path=None)`

Escolhe um diretório específico.

**Parâmetros:**
- `directory_name` (str, opcional): Nome do diretório ('home', 'documents', 'downloads', 'videos', 'pictures', 'desktop', 'music')
- `custom_path` (str, opcional): Caminho personalizado

**Retorno:**
```python
Dict[str, Union[str, bool]]
```

**Exceções:**
- `ValueError`: Se o nome do diretório for inválido

---

#### `ensure_directory(directory_name=None, custom_path=None, create_parents=True)`

Garante que um diretório existe, criando-o se necessário.

**Parâmetros:**
- `directory_name` (str, opcional): Nome do diretório
- `custom_path` (str, opcional): Caminho personalizado
- `create_parents` (bool): Se True, cria diretórios pais

**Retorno:**
```python
Dict[str, Union[str, bool]]
```

### Classe DirectoryManager

#### Métodos

##### `__init__()`
Inicializa o gerenciador de diretórios.

##### `get_directories()`
Retorna todos os diretórios detectados com informações detalhadas.

##### `choose_directory(directory_name=None, custom_path=None)`
Escolhe um diretório específico.

##### `ensure_directory(directory_name=None, custom_path=None, create_parents=True)`
Garante que um diretório existe.

##### `to_json(indent=2)`
Converte as informações dos diretórios para JSON.

##### `list_directory_contents(directory_name=None, custom_path=None, include_hidden=False)`
Lista o conteúdo de um diretório.

**Parâmetros:**
- `directory_name` (str, opcional): Nome do diretório
- `custom_path` (str, opcional): Caminho personalizado
- `include_hidden` (bool): Se True, inclui arquivos/pastas ocultos

**Retorno:**
```python
List[Dict[str, Union[str, bool, int]]]
```

## 🌍 Suporte Multiplataforma

### Windows
- Detecta pastas padrão do Windows
- Suporta nomes localizados (ex: "Documentos", "Área de Trabalho")
- Usa caminhos com barras invertidas

### Linux
- Usa diretórios XDG quando disponíveis
- Lê configurações de `~/.config/user-dirs.dirs`
- Fallback para nomes padrão em inglês

### macOS
- Usa estrutura padrão do macOS
- Suporta todos os diretórios principais do usuário

## 🔒 Segurança e Permissões

O módulo verifica automaticamente:
- ✅ Se o diretório existe
- ✅ Se há permissão de escrita
- ✅ Se é possível criar o diretório

```python
dir_info = choose_directory('documents')

if not dir_info['is_writable']:
    print("⚠️ Sem permissão de escrita neste diretório!")
```

## ⚠️ Tratamento de Erros

```python
from app.settings import choose_directory, ensure_directory

# Exemplo 1: Diretório inválido
try:
    invalid = choose_directory('diretorio_invalido')
except ValueError as e:
    print(f"Erro: {e}")

# Exemplo 2: Sem permissão
result = ensure_directory(custom_path="/root/test")
if 'error' in result:
    print(f"Erro: {result['error']}")
```

## 💡 Exemplos Práticos

### Integração com kconect

```python
from app.settings import ensure_directory, DirectoryManager

# Configurar diretórios da aplicação
videos_dir = ensure_directory(custom_path="~/kconect_data/videos")
thumbnails_dir = ensure_directory(custom_path="~/kconect_data/thumbnails")
cache_dir = ensure_directory(custom_path="~/kconect_data/cache")

print(f"Diretório de vídeos: {videos_dir['path']}")
print(f"Diretório de thumbnails: {thumbnails_dir['path']}")
print(f"Diretório de cache: {cache_dir['path']}")

# Salvar configuração em JSON
manager = DirectoryManager()
config = {
    "app_name": "kconect",
    "version": "1.0.0",
    "directories": {
        "videos": videos_dir['path'],
        "thumbnails": thumbnails_dir['path'],
        "cache": cache_dir['path']
    },
    "system": manager.get_directories()
}

import json
with open('kconect_config.json', 'w') as f:
    json.dump(config, f, indent=2)
```

### Seletor de diretório para upload

```python
from app.settings import DirectoryManager

def select_upload_directory():
    """Permite ao usuário escolher onde fazer upload de vídeos"""
    manager = DirectoryManager()
    dirs = manager.get_directories()
    
    print("Escolha um diretório para upload:")
    options = ['videos', 'documents', 'downloads', 'desktop']
    
    for i, opt in enumerate(options, 1):
        dir_info = dirs['directories'][opt]
        status = "✅" if dir_info['exists'] else "❌"
        print(f"{i}. {status} {dir_info['name']} - {dir_info['path']}")
    
    choice = int(input("\nEscolha (1-4): ")) - 1
    selected = manager.choose_directory(options[choice])
    
    return selected['path']

# Uso
upload_path = select_upload_directory()
print(f"\nVídeos serão salvos em: {upload_path}")
```

## 🧪 Testes

Execute o arquivo de exemplos para testar todas as funcionalidades:

```bash
python examples/settings_example.py
```

## 📝 Notas

- O módulo usa apenas bibliotecas padrão do Python (pathlib, platform, os, json)
- Compatível com Python 3.6+
- Todos os caminhos são retornados como strings absolutas
- Suporta expansão de `~` para o diretório home do usuário
- Thread-safe para operações de leitura

## 🤝 Contribuindo

Para adicionar novos diretórios ou funcionalidades:

1. Edite a classe `DirectoryManager` em `app/settings.py`
2. Adicione testes em `examples/settings_example.py`
3. Atualize esta documentação

## 📄 Licença

Este módulo faz parte do projeto kconect.
