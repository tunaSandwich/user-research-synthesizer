"""Unit tests for configuration and initiative detection."""
import pytest
from pathlib import Path
import json
import tempfile

from config import load_initiatives, detect_initiative, Settings


class TestInitiativeDetection:
    """Test initiative detection from meeting titles."""
    
    @pytest.fixture
    def test_config(self):
        """Provide test configuration for initiative detection."""
        return {
            "initiatives": {
                "goodpods-pro": {
                    "name": "GoodPods Pro Research",
                    "description": "Premium features research"
                },
                "onboarding": {
                    "name": "Onboarding Experience",
                    "description": "New user onboarding research"
                },
                "discovery": {
                    "name": "Discovery Features",
                    "description": "Content discovery research"
                },
                "general": {
                    "name": "General Research",
                    "description": "Miscellaneous research"
                }
            },
            "default_initiative": "general"
        }
    
    def test_detects_prefix_in_brackets(self, test_config):
        """Test detection of initiative from [prefix] format."""
        title = "[goodpods-pro] User Research - Jane"
        result = detect_initiative(title, test_config)
        assert result == "goodpods-pro"
    
    def test_case_insensitive_matching(self, test_config):
        """Test case-insensitive initiative detection."""
        # Test with brackets
        title1 = "[GOODPODS-PRO] Interview"
        result1 = detect_initiative(title1, test_config)
        assert result1 == "goodpods-pro"
        
        # Test without brackets
        title2 = "ONBOARDING research session"
        result2 = detect_initiative(title2, test_config)
        assert result2 == "onboarding"
    
    def test_matches_prefix_without_brackets(self, test_config):
        """Test detection without bracket notation."""
        title = "goodpods-pro interview with Jane"
        result = detect_initiative(title, test_config)
        assert result == "goodpods-pro"
    
    def test_returns_default_for_no_match(self, test_config):
        """Test default initiative returned when no match found."""
        title = "Random Meeting Title"
        result = detect_initiative(title, test_config)
        assert result == "general"
    
    def test_returns_default_for_empty_title(self, test_config):
        """Test default returned for empty title."""
        result = detect_initiative("", test_config)
        assert result == "general"
    
    def test_first_match_wins_with_multiple_keywords(self, test_config):
        """Test behavior when title contains multiple initiative keywords."""
        # Create a title with multiple keywords
        title = "[goodpods-pro] onboarding discovery session"
        result = detect_initiative(title, test_config)
        # First match (goodpods-pro) should win due to bracket priority
        assert result == "goodpods-pro"
        
        # Without brackets, first keyword match wins (depends on dict order)
        title2 = "discovery and onboarding research"
        result2 = detect_initiative(title2, test_config)
        # Either could match first depending on dict iteration order
        assert result2 in ["discovery", "onboarding"]
    
    def test_handles_special_characters(self, test_config):
        """Test initiative detection with special characters in title."""
        title = "[onboarding] User Research: What's working? (Part 2)"
        result = detect_initiative(title, test_config)
        assert result == "onboarding"
    
    def test_whitespace_handling(self, test_config):
        """Test initiative detection with various whitespace."""
        title_with_spaces = "  [goodpods-pro]   Interview   "
        result = detect_initiative(title_with_spaces, test_config)
        assert result == "goodpods-pro"


class TestConfigLoading:
    """Test configuration loading functionality."""
    
    def test_loads_initiatives_from_config_json(self, tmp_path, monkeypatch):
        """Test loading initiatives from config.json file."""
        # Create test config.json
        config_data = {
            "initiatives": {
                "test-init": {
                    "name": "Test Initiative",
                    "description": "Test description"
                }
            },
            "default_initiative": "test-init"
        }
        
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps(config_data))
        
        # Monkeypatch to use our test file
        monkeypatch.chdir(tmp_path)
        
        result = load_initiatives()
        assert "initiatives" in result
        assert "test-init" in result["initiatives"]
        assert result["initiatives"]["test-init"]["name"] == "Test Initiative"
    
    def test_config_has_required_fields(self, tmp_path, monkeypatch):
        """Test that each initiative has required fields."""
        config_data = {
            "initiatives": {
                "init1": {
                    "name": "Initiative 1",
                    "description": "Description 1"
                },
                "init2": {
                    "name": "Initiative 2",
                    "description": "Description 2"
                }
            },
            "default_initiative": "init1"
        }
        
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps(config_data))
        monkeypatch.chdir(tmp_path)
        
        result = load_initiatives()
        
        for key, initiative in result["initiatives"].items():
            assert "name" in initiative, f"Initiative {key} missing 'name'"
            assert "description" in initiative, f"Initiative {key} missing 'description'"
    
    def test_default_initiative_exists(self, tmp_path, monkeypatch):
        """Test that default_initiative references an existing initiative."""
        config_data = {
            "initiatives": {
                "research": {"name": "Research", "description": "Research desc"},
                "general": {"name": "General", "description": "General desc"}
            },
            "default_initiative": "general"
        }
        
        config_file = tmp_path / "config.json"
        config_file.write_text(json.dumps(config_data))
        monkeypatch.chdir(tmp_path)
        
        result = load_initiatives()
        
        assert "default_initiative" in result
        assert result["default_initiative"] in result["initiatives"]
    
    def test_returns_default_config_when_file_missing(self, tmp_path, monkeypatch):
        """Test fallback config returned when config.json doesn't exist."""
        monkeypatch.chdir(tmp_path)
        
        result = load_initiatives()
        
        assert "initiatives" in result
        assert "general" in result["initiatives"]
        assert result["default_initiative"] == "general"
    
    def test_handles_malformed_json(self, tmp_path, monkeypatch):
        """Test graceful handling of malformed JSON in config file."""
        config_file = tmp_path / "config.json"
        config_file.write_text("{ invalid json }")
        monkeypatch.chdir(tmp_path)
        
        # Should return default config or raise appropriate error
        result = load_initiatives()
        assert "initiatives" in result  # Falls back to default


class TestSettings:
    """Test Settings configuration class."""
    
    def test_settings_has_required_fields(self):
        """Test that Settings class has all required fields."""
        # Note: This will fail without proper .env, so we'll mock it
        import os
        os.environ["ANTHROPIC_API_KEY"] = "test-key"
        
        from config import Settings
        settings = Settings()
        
        assert hasattr(settings, "anthropic_api_key")
        assert hasattr(settings, "fathom_webhook_secret")
        assert hasattr(settings, "data_dir")
        assert hasattr(settings, "outputs_dir")
        
        # Clean up
        del os.environ["ANTHROPIC_API_KEY"]
    
    def test_settings_uses_path_objects(self):
        """Test that directory settings are Path objects."""
        import os
        os.environ["ANTHROPIC_API_KEY"] = "test-key"
        
        from config import Settings
        settings = Settings()
        
        assert isinstance(settings.data_dir, Path)
        assert isinstance(settings.outputs_dir, Path)
        
        # Clean up
        del os.environ["ANTHROPIC_API_KEY"]