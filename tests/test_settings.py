"""
Testes unitários para o módulo Settings
========================================

Este arquivo contém testes para validar o funcionamento do módulo settings.
"""

import unittest
import sys
import os
import tempfile
import shutil
from pathlib import Path

# Adiciona o diretório pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from settings_helper import DirectoryManager, get_directories, choose_directory, ensure_directory, OSType


class TestDirectoryManager(unittest.TestCase):
    """Testes para a classe DirectoryManager"""
    
    def setUp(self):
        """Configuração antes de cada teste"""
        self.manager = DirectoryManager()
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Limpeza após cada teste"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def test_os_detection(self):
        """Testa se o sistema operacional é detectado corretamente"""
        self.assertIsInstance(self.manager.os_type, OSType)
        self.assertIn(self.manager.os_type, [OSType.WINDOWS, OSType.LINUX, OSType.MACOS, OSType.UNKNOWN])
    
    def test_home_directory(self):
        """Testa se o diretório home é detectado"""
        self.assertIsNotNone(self.manager.home_dir)
        self.assertTrue(self.manager.home_dir.exists())
    
    def test_get_directories(self):
        """Testa a obtenção de todos os diretórios"""
        dirs = self.manager.get_directories()
        
        # Verifica estrutura do retorno
        self.assertIn('os', dirs)
        self.assertIn('os_details', dirs)
        self.assertIn('directories', dirs)
        
        # Verifica se tem pelo menos o diretório home
        self.assertIn('home', dirs['directories'])
        
        # Verifica estrutura de cada diretório
        for name, info in dirs['directories'].items():
            self.assertIn('name', info)
            self.assertIn('path', info)
            self.assertIn('exists', info)
            self.assertIn('is_writable', info)
    
    def test_choose_directory_home(self):
        """Testa a seleção do diretório home"""
        home = self.manager.choose_directory()
        
        self.assertEqual(home['name'], 'home')
        self.assertTrue(home['exists'])
        self.assertIsInstance(home['path'], str)
    
    def test_choose_directory_by_name(self):
        """Testa a seleção de diretório por nome"""
        # Testa com diretório válido
        downloads = self.manager.choose_directory('downloads')
        self.assertEqual(downloads['name'], 'downloads')
        
        # Testa com diretório inválido
        with self.assertRaises(ValueError):
            self.manager.choose_directory('diretorio_invalido')
    
    def test_choose_directory_custom_path(self):
        """Testa a seleção de diretório com caminho personalizado"""
        custom = self.manager.choose_directory(custom_path=self.temp_dir)
        
        self.assertEqual(custom['name'], 'custom')
        self.assertTrue(custom['exists'])
        self.assertEqual(custom['path'], str(Path(self.temp_dir).absolute()))
    
    def test_ensure_directory_existing(self):
        """Testa ensure_directory com diretório existente"""
        result = self.manager.ensure_directory(custom_path=self.temp_dir)
        
        self.assertTrue(result['exists'])
        self.assertFalse(result['created'])
    
    def test_ensure_directory_new(self):
        """Testa ensure_directory criando novo diretório"""
        new_dir = os.path.join(self.temp_dir, 'novo_diretorio')
        result = self.manager.ensure_directory(custom_path=new_dir)
        
        self.assertTrue(result['exists'])
        self.assertTrue(result['created'])
        self.assertTrue(os.path.exists(new_dir))
    
    def test_ensure_directory_with_parents(self):
        """Testa ensure_directory criando diretórios pais"""
        nested_dir = os.path.join(self.temp_dir, 'nivel1', 'nivel2', 'nivel3')
        result = self.manager.ensure_directory(custom_path=nested_dir, create_parents=True)
        
        self.assertTrue(result['exists'])
        self.assertTrue(result['created'])
        self.assertTrue(os.path.exists(nested_dir))
    
    def test_to_json(self):
        """Testa a exportação para JSON"""
        json_str = self.manager.to_json()
        
        self.assertIsInstance(json_str, str)
        self.assertIn('"os":', json_str)
        self.assertIn('"directories":', json_str)
        
        # Verifica se é JSON válido
        import json
        data = json.loads(json_str)
        self.assertIn('os', data)
    
    def test_list_directory_contents(self):
        """Testa a listagem de conteúdo de diretório"""
        # Criar alguns arquivos e pastas de teste
        test_file = os.path.join(self.temp_dir, 'test.txt')
        test_subdir = os.path.join(self.temp_dir, 'subdir')
        
        with open(test_file, 'w') as f:
            f.write('test')
        os.makedirs(test_subdir)
        
        # Listar conteúdo
        contents = self.manager.list_directory_contents(custom_path=self.temp_dir)
        
        self.assertEqual(len(contents), 2)
        
        # Verificar estrutura dos itens
        for item in contents:
            self.assertIn('name', item)
            self.assertIn('path', item)
            self.assertIn('is_directory', item)
            self.assertIn('is_file', item)
    
    def test_list_directory_contents_with_hidden(self):
        """Testa a listagem incluindo arquivos ocultos"""
        # Criar arquivo oculto
        hidden_file = os.path.join(self.temp_dir, '.hidden')
        with open(hidden_file, 'w') as f:
            f.write('hidden')
        
        # Sem incluir ocultos
        contents_no_hidden = self.manager.list_directory_contents(
            custom_path=self.temp_dir, 
            include_hidden=False
        )
        
        # Com ocultos
        contents_with_hidden = self.manager.list_directory_contents(
            custom_path=self.temp_dir, 
            include_hidden=True
        )
        
        self.assertGreater(len(contents_with_hidden), len(contents_no_hidden))


class TestConvenienceFunctions(unittest.TestCase):
    """Testes para as funções de conveniência"""
    
    def test_get_directories_function(self):
        """Testa a função get_directories"""
        dirs = get_directories()
        
        self.assertIn('os', dirs)
        self.assertIn('directories', dirs)
    
    def test_choose_directory_function(self):
        """Testa a função choose_directory"""
        home = choose_directory()
        
        self.assertEqual(home['name'], 'home')
        self.assertTrue(home['exists'])
    
    def test_ensure_directory_function(self):
        """Testa a função ensure_directory"""
        temp_dir = tempfile.mkdtemp()
        
        try:
            result = ensure_directory(custom_path=temp_dir)
            self.assertTrue(result['exists'])
        finally:
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)


class TestCrossPlatformBehavior(unittest.TestCase):
    """Testes para comportamento multiplataforma"""
    
    def test_path_expansion(self):
        """Testa expansão de ~ para home"""
        manager = DirectoryManager()
        result = manager.choose_directory(custom_path="~/test")
        
        # Verifica que ~ foi expandido
        self.assertNotIn('~', result['path'])
        self.assertTrue(result['path'].startswith(str(Path.home())))
    
    def test_absolute_paths(self):
        """Testa que todos os caminhos são absolutos"""
        manager = DirectoryManager()
        dirs = manager.get_directories()
        
        for name, info in dirs['directories'].items():
            path = Path(info['path'])
            self.assertTrue(path.is_absolute(), f"Path {info['path']} is not absolute")


def run_tests():
    """Executa todos os testes"""
    # Criar suite de testes
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Adicionar testes
    suite.addTests(loader.loadTestsFromTestCase(TestDirectoryManager))
    suite.addTests(loader.loadTestsFromTestCase(TestConvenienceFunctions))
    suite.addTests(loader.loadTestsFromTestCase(TestCrossPlatformBehavior))
    
    # Executar testes
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Retornar código de saída
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    exit_code = run_tests()
    exit(exit_code)
