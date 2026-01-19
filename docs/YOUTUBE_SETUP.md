# YouTube Integration - Quick Setup Guide

Este guia rápido mostra como configurar a integração do YouTube na plataforma kconect.

## Pré-requisitos

1. **Chave da API do YouTube**
   - Acesse [Google Cloud Console](https://console.cloud.google.com/)
   - Crie um projeto (ou selecione um existente)
   - Ative a "YouTube Data API v3"
   - Crie uma chave de API
   - Copie a chave gerada

## Configuração

### Método 1: Variável de Ambiente

```bash
export YOUTUBE_API_KEY="sua-chave-aqui"
export YOUTUBE_ENABLED="true"
```

### Método 2: Arquivo .env

Crie ou edite o arquivo `.env` na raiz do projeto:

```env
YOUTUBE_API_KEY=sua-chave-aqui
YOUTUBE_ENABLED=true
```

## Instalação

1. **Instalar dependências**:
```bash
cd /home/pzau/Documents/kconect
source .venv/bin/activate
pip install -r requirements.txt
```

2. **Executar migração do banco de dados**:
```bash
flask db upgrade
```

3. **Iniciar a aplicação**:
```bash
flask run
```

## Uso

1. Abra o navegador em `http://localhost:5000`
2. Clique em **📺 YouTube** no menu lateral
3. Navegue pelos canais curados ou pesquise vídeos
4. Selecione categoria (Programação ou Cibersegurança)
5. Filtre por idioma (Português ou Inglês)
6. Clique em qualquer vídeo para assistir

## Canais Curados

### Programação (Português)
- Código Fonte TV
- Filipe Deschamps
- Programador BR
- Fabio Akita
- Attekita Dev

### Programação (Inglês)
- Fireship
- Traversy Media
- The Net Ninja
- Code With Mosh
- freeCodeCamp.org

### Cibersegurança (Português)
- Guia do Hacker
- Diolinux
- Hackeando

### Cibersegurança (Inglês)
- NetworkChuck
- John Hammond
- LiveOverflow
- The Cyber Mentor
- IppSec
- Computerphile
- NahamSec

## Recursos

- ✅ Navegação por canais curados
- ✅ Pesquisa de vídeos
- ✅ Filtros por categoria e idioma
- ✅ Vídeos em destaque (trending)
- ✅ Player integrado do YouTube
- ✅ Rastreamento de progresso
- ✅ Favoritos
- ✅ Histórico de visualização
- ✅ Continuar de onde parou

## Limites da API

O plano gratuito do YouTube tem cota de **10.000 unidades/dia**.

**Custos por operação**:
- Pesquisa: ~100 unidades
- Detalhes do canal: ~3 unidades
- Detalhes do vídeo: ~3 unidades

**Otimizações implementadas**:
- Cache de respostas da API (1 hora por padrão)
- Canais pré-selecionados
- Limite de resultados por requisição

## Resolução de Problemas

### Seção YouTube não aparece
- Verifique se `YOUTUBE_ENABLED=true`
- Verifique se `YOUTUBE_API_KEY` está configurada

### Erro "YouTube integration not enabled"
- Confirme que as variáveis de ambiente estão carregadas
- Reinicie a aplicação após configurar

### Vídeos não carregam
- Verifique se a chave da API é válida
- Verifique se a cota diária não foi excedida
- Consulte os logs do servidor para erros da API

## Documentação Completa

Para documentação mais detalhada, consulte o [walkthrough completo](file:///home/pzau/.gemini/antigravity/brain/7be97b5d-9e08-43e2-b579-6755eeb971a2/walkthrough.md).

## Suporte

Se encontrar problemas, verifique:
1. Console do navegador por erros JavaScript
2. Logs do servidor Flask
3. Status da API do YouTube no Google Cloud Console
