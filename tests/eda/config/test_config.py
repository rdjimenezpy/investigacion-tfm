"""Pruebas unitarias para la configuración del proyecto tfm-dncp."""

import unittest
from pathlib import Path
from tfm_dncp.config import AppConfig, config


class TestAppConfig(unittest.TestCase):
    """Casos de prueba para verificar AppConfig y variables de entorno."""

    def test_app_config_initialization(self) -> None:
        """Verifica la carga adecuada de rutas y parámetros en AppConfig."""
        cfg = AppConfig()
        self.assertIsInstance(cfg.repo_root, Path)
        self.assertIsInstance(cfg.data_root, Path)
        self.assertIsInstance(cfg.duckdb_dir, Path)
        self.assertIsInstance(cfg.duckdb_tmp_dir, Path)
        self.assertTrue("GB" in cfg.duckdb_memory_limit or "GiB" in cfg.duckdb_memory_limit)
        self.assertGreaterEqual(cfg.duckdb_threads, 1)

    def test_config_paths_validation(self) -> None:
        """Verifica que los directorios requeridos existan en el sistema."""
        validation = config.validate_environment()
        self.assertTrue(validation["repo_root"])
        self.assertTrue(validation["data_root"])
        self.assertTrue(validation["duckdb_dir"])
        self.assertTrue(validation["duckdb_tmp_dir"])
        self.assertTrue(validation["outputs_dir"])
        self.assertTrue(validation["outputs_eda_dir"])
        self.assertTrue(validation["docs_eda_dir"])
        self.assertEqual(config.docs_eda_dir.name, "eda")
        self.assertTrue(config.outputs_eda_ingesta_dir.is_dir())
        self.assertTrue(config.outputs_eda_metadatos_dir.is_dir())
        self.assertTrue(config.outputs_eda_metricas_dir.is_dir())


if __name__ == "__main__":
    unittest.main()
