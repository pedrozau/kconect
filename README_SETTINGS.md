# 📁 Módulo Settings - Gerenciamento de Diretórios Multiplataforma

## 🎯 Visão Geral

O módulo **Settings** é uma solução completa para gerenciamento de diretórios multiplataforma, desenvolvido para o projeto kconect. Ele detecta automaticamente o sistema operacional e fornece acesso dinâmico aos diretórios principais do usuário.

## ✨ Funcionalidades Principais

- ✅ **Detecção automática do SO** (Windows, Linux, macOS)
- ✅ **Obtenção dinâmica de pastas** (Home, Documents, Downloads, Videos, Pictures, Desktop, Music)
- ✅ **Listagem com caminhos absolutos**
- ✅ **Seleção de diretórios** (automática ou manual)
- ✅ **Criação automática** de diretórios inexistentes
- ✅ **Suporte a caminhos personalizados**
- ✅ **Exportação para JSON**
- ✅ **Verificação de permissões**
- ✅ **Listagem de conteúdo** de diretórios
- ✅ **100% Python puro** (sem dependências externas)

## 📦 Estrutura de Arquivos

```
kconect/
├── app/
│   └── settings.py              # Módulo principal
├── examples/
│   ├── settings_example.py      # 7 exemplos de uso
│   └── kconect_integration.py   # Integração com kconect
├── tests/
│   └── test_settings.py         # 17 testes unitários
├── docs/
│   └── SETTINGS_MODULE.md       # Documentação completa
└── README_SETTINGS.md           # Este arquivo
```

## 🚀 Início Rápido

### Uso Básico

```python
from app.settings import get_directories, choose_directory, ensure_directory

# 1. Obter todos os diretórios do sistema
dirs = get_directories()
print(f"Sistema: {dirs['os']}")
for name, info in dirs['directories'].items():
    print(f"{info['name']}: {info['path']}")

# 2. Escolher um diretório específico
downloads = choose_directory('downloads')
print(f"Downloads: {downloads['path']}")

# 3. Garantir que um diretório existe (cria se necessário)
videos = ensure_directory(custom_path="~/kconect_data/videos")
print(f"Criado: {videos['created']}, Existe: {videos['exists']}")
```

### Uso Avançado (Orientado a Objetos)

```python
from app.settings import DirectoryManager

# Criar gerenciador
manager = DirectoryManager()

# Obter informações do sistema
print(f"SO: {manager.os_type.value}")
print(f"Home: {manager.home_dir}")

# Listar conteúdo de um diretório
contents = manager.list_directory_contents('downloads')
for item in contents:
    print(f"{'📁' if item['is_directory'] else '📄'} {item['name']}")

# Exportar para JSON
json_output = manager.to_json(indent=2)
print(json_output)
```

## 📖 Exemplos Disponíveis

### 1. Executar todos os exemplos

```bash
cd /home/pzau/Documents/kconect
python examples/settings_example.py
```

**Saída:**
- ✅ Detecção do sistema operacional
- ✅ Listagem de todos os diretórios
- ✅ Seleção de diretórios específicos
- ✅ Uso de caminhos personalizados
- ✅ Criação de diretórios
- ✅ Listagem de conteúdo
- ✅ Exportação para JSON
- ✅ Tratamento de erros

### 2. Integração com kconect

```bash
python examples/kconect_integration.py
```

**O que faz:**
- Cria estrutura de diretórios do kconect
- Configura caminhos para vídeos, thumbnails, cache, database e logs
- Salva configuração em `~/.kconect/config.json`
- Exporta configuração completa

### 3. Executar testes unitários

```bash
python tests/test_settings.py
```

**Cobertura:**
- ✅ 17 testes unitários
- ✅ Detecção de SO
- ✅ Gerenciamento de diretórios
- ✅ Comportamento multiplataforma
- ✅ Funções de conveniência
- ✅ Tratamento de erros

## 🌍 Suporte Multiplataforma

### Windows
```python
# Detecta automaticamente:
# C:\Users\usuario\Documents
# C:\Users\usuario\Downloads
# C:\Users\usuario\Videos
# etc.
```

### Linux
```python
# Usa XDG user directories quando disponível:
# /home/usuario/Documents
# /home/usuario/Downloads
# /home/usuario/Videos
# etc.
```

### macOS
```python
# Estrutura padrão do macOS:
# /Users/usuario/Documents
# /Users/usuario/Downloads
# /Users/usuario/Movies
# etc.
```

## 📊 Output Esperado

### JSON de Diretórios

```json
{
  "os": "Linux",
  "os_details": {
    "system": "Linux",
    "release": "6.14.0-35-generic",
    "version": "#35~24.04.1-Ubuntu SMP",
    "machine": "x86_64"
  },
  "directories": {
    "home": {
      "name": "Home",
      "path": "/home/pzau",
      "exists": true,
      "is_writable": true
    },
    "documents": {
      "name": "Documents",
      "path": "/home/pzau/Documents",
      "exists": true,
      "is_writable": true
    },
    "downloads": {
      "name": "Downloads",
      "path": "/home/pzau/Downloads",
      "exists": true,
      "is_writable": true
    }
    // ... outros diretórios
  }
}
```

## 🎓 API Reference

### Funções de Conveniência

#### `get_directories()`
Retorna todos os diretórios detectados do sistema.

#### `choose_directory(directory_name=None, custom_path=None)`
Escolhe um diretório específico.

**Parâmetros:**
- `directory_name`: 'home', 'documents', 'downloads', 'videos', 'pictures', 'desktop', 'music'
- `custom_path`: Caminho personalizado (opcional)

#### `ensure_directory(directory_name=None, custom_path=None, create_parents=True)`
Garante que um diretório existe, criando-o se necessário.

### Classe DirectoryManager

#### Métodos Principais

- `__init__()` - Inicializa o gerenciador
- `get_directories()` - Retorna todos os diretórios
- `choose_directory()` - Escolhe um diretório
- `ensure_directory()` - Garante existência de diretório
- `to_json()` - Exporta para JSON
- `list_directory_contents()` - Lista conteúdo de diretório

## 💡 Casos de Uso

### 1. Configuração Inicial do kconect

```python
from examples.kconect_integration import KconectSettings

settings = KconectSettings()
settings.setup_directories()
settings.save_config()
```

### 2. Seletor de Diretório para Upload

```python
from app.settings import DirectoryManager

manager = DirectoryManager()
dirs = manager.get_directories()

print("Escolha onde salvar os vídeos:")
print("1. Vídeos")
print("2. Documentos")
print("3. Downloads")

choice = input("Opção: ")
options = ['videos', 'documents', 'downloads']
selected = manager.choose_directory(options[int(choice)-1])

print(f"Salvando em: {selected['path']}")
```

### 3. Verificação de Espaço Disponível

```python
import shutil
from app.settings import choose_directory

videos_dir = choose_directory('videos')
if videos_dir['exists']:
    total, used, free = shutil.disk_usage(videos_dir['path'])
    print(f"Espaço livre: {free // (2**30)} GB")
```

## 🔒 Segurança

O módulo implementa:
- ✅ Verificação de permissões de escrita
- ✅ Tratamento de erros de permissão
- ✅ Validação de caminhos
- ✅ Expansão segura de `~`
- ✅ Caminhos absolutos

## 📝 Requisitos

- Python 3.6+
- Bibliotecas padrão: `os`, `platform`, `pathlib`, `json`, `enum`

**Nenhuma dependência externa necessária!**

## 🧪 Testes

```bash
# Executar todos os testes
python tests/test_settings.py

# Saída esperada:
# Ran 17 tests in 0.005s
# OK
```

## 📚 Documentação Completa

Para documentação detalhada, consulte:
- [`docs/SETTINGS_MODULE.md`](docs/SETTINGS_MODULE.md) - Documentação completa da API

## 🤝 Integração com kconect

O módulo está pronto para ser integrado com o projeto kconect:

```python
# Em config.py ou __init__.py
from app.settings import DirectoryManager

# Configurar diretórios dinamicamente
manager = DirectoryManager()
VIDEO_DIR = manager.ensure_directory(custom_path="~/kconect_data/videos")['path']
THUMBNAIL_DIR = manager.ensure_directory(custom_path="~/kconect_data/thumbnails")['path']
```

## 🎯 Próximos Passos

1. ✅ Módulo criado e testado
2. ✅ Exemplos funcionando
3. ✅ Testes unitários passando
4. ✅ Integração com kconect demonstrada
5. 🔲 Integrar no código principal do kconect
6. 🔲 Adicionar interface de configuração no frontend

## 📄 Licença

Este módulo faz parte do projeto kconect.

---

**Desenvolvido com ❤️ usando Python puro**
