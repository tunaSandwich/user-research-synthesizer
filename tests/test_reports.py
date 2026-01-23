"""Unit tests for report and survey data file I/O operations."""
import pytest
from pathlib import Path

from reports import load_report, save_report, load_survey_data


class TestReportLoading:
    """Test report loading functionality."""
    
    def test_loads_existing_report(self, tmp_data_dir):
        """Test loading an existing report file."""
        # Create test report
        outputs_dir = tmp_data_dir / "outputs"
        initiative_dir = outputs_dir / "goodpods-pro"
        initiative_dir.mkdir(parents=True)
        
        report_content = "# Test Report\n\nThis is test content."
        report_file = initiative_dir / "report.md"
        report_file.write_text(report_content)
        
        # Load report
        result = load_report("goodpods-pro", outputs_dir)
        
        assert result == report_content
    
    def test_returns_none_for_missing_report(self, tmp_data_dir):
        """Test that None is returned for non-existent report."""
        outputs_dir = tmp_data_dir / "outputs"
        
        result = load_report("nonexistent", outputs_dir)
        
        assert result is None
    
    def test_returns_none_for_missing_initiative_directory(self, tmp_data_dir):
        """Test None returned when initiative directory doesn't exist."""
        outputs_dir = tmp_data_dir / "outputs"
        
        # outputs/ exists but outputs/goodpods-pro/ doesn't
        assert outputs_dir.exists()
        assert not (outputs_dir / "goodpods-pro").exists()
        
        result = load_report("goodpods-pro", outputs_dir)
        
        assert result is None
    
    def test_handles_read_errors_gracefully(self, tmp_data_dir, monkeypatch):
        """Test graceful handling of file read errors."""
        outputs_dir = tmp_data_dir / "outputs"
        initiative_dir = outputs_dir / "test-init"
        initiative_dir.mkdir(parents=True)
        
        report_file = initiative_dir / "report.md"
        report_file.write_text("content")
        
        # Make file unreadable (mock an IOError)
        def mock_open(*args, **kwargs):
            raise IOError("Permission denied")
        
        monkeypatch.setattr("builtins.open", mock_open)
        
        result = load_report("test-init", outputs_dir)
        assert result is None  # Should return None on error


class TestReportSaving:
    """Test report saving functionality."""
    
    def test_saves_report_content(self, tmp_data_dir):
        """Test saving report content to file."""
        outputs_dir = tmp_data_dir / "outputs"
        content = "# Test Report\n\nSaved content here."
        
        path = save_report("goodpods-pro", content, outputs_dir)
        
        assert path.exists()
        assert path.name == "report.md"
        assert path.read_text() == content
    
    def test_creates_initiative_directory_if_missing(self, tmp_data_dir):
        """Test that initiative directory is created if it doesn't exist."""
        outputs_dir = tmp_data_dir / "outputs"
        new_initiative = "new-initiative"
        
        # Verify directory doesn't exist
        assert not (outputs_dir / new_initiative).exists()
        
        content = "# New Initiative Report"
        path = save_report(new_initiative, content, outputs_dir)
        
        # Verify directory was created
        assert (outputs_dir / new_initiative).exists()
        assert path.exists()
        assert path.read_text() == content
    
    def test_overwrites_existing_report(self, tmp_data_dir):
        """Test that existing report is overwritten with new content."""
        outputs_dir = tmp_data_dir / "outputs"
        initiative_dir = outputs_dir / "test-init"
        initiative_dir.mkdir(parents=True)
        
        # Create initial report
        report_file = initiative_dir / "report.md"
        report_file.write_text("old content")
        
        # Save new content
        new_content = "new content"
        path = save_report("test-init", new_content, outputs_dir)
        
        # Verify only new content exists
        assert path.read_text() == new_content
        assert "old content" not in path.read_text()
    
    def test_returns_path_to_saved_file(self, tmp_data_dir):
        """Test that save_report returns correct Path object."""
        outputs_dir = tmp_data_dir / "outputs"
        
        path = save_report("test", "content", outputs_dir)
        
        assert isinstance(path, Path)
        assert path.parent.name == "test"
        assert path.name == "report.md"
        assert str(outputs_dir) in str(path)
    
    def test_handles_write_errors(self, tmp_data_dir, monkeypatch):
        """Test error handling during file write."""
        outputs_dir = tmp_data_dir / "outputs"
        
        def mock_open(*args, **kwargs):
            raise IOError("Disk full")
        
        monkeypatch.setattr("builtins.open", mock_open)
        
        with pytest.raises(Exception):  # Should raise on write error
            save_report("test", "content", outputs_dir)


class TestSurveyDataLoading:
    """Test survey data loading functionality."""
    
    def test_loads_all_csv_files(self, tmp_data_dir_with_surveys):
        """Test that all CSV files are loaded from data directory."""
        data_dir = tmp_data_dir_with_surveys / "data"
        
        result = load_survey_data(data_dir)
        
        # Check that survey_q4.csv is loaded
        filenames = [item[0] for item in result]
        assert "survey_q4.csv" in filenames
        
        # Check content
        csv_content = next(item[1] for item in result if item[0] == "survey_q4.csv")
        assert "Response ID" in csv_content
        assert "Feature Request" in csv_content
        assert "NPS Score" in csv_content
    
    def test_loads_markdown_files(self, tmp_data_dir_with_surveys):
        """Test that markdown files are included in survey data."""
        data_dir = tmp_data_dir_with_surveys / "data"
        
        result = load_survey_data(data_dir)
        
        filenames = [item[0] for item in result]
        assert "researcher_notes.md" in filenames
        
        md_content = next(item[1] for item in result if item[0] == "researcher_notes.md")
        assert "Researcher Notes" in md_content
        assert "Common Themes" in md_content
    
    def test_returns_filename_with_content(self, tmp_data_dir_with_surveys):
        """Test that each item is (filename, content) tuple."""
        data_dir = tmp_data_dir_with_surveys / "data"
        
        result = load_survey_data(data_dir)
        
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 2
            assert isinstance(item[0], str)  # filename
            assert isinstance(item[1], str)  # content
            assert len(item[1]) > 0  # content not empty
    
    def test_empty_data_directory(self, tmp_data_dir):
        """Test handling of empty data directory."""
        data_dir = tmp_data_dir / "data"
        
        result = load_survey_data(data_dir)
        
        assert result == []
    
    def test_ignores_gitkeep_files(self, tmp_data_dir):
        """Test that .gitkeep files are ignored."""
        data_dir = tmp_data_dir / "data"
        
        # Create various files
        (data_dir / ".gitkeep").write_text("")
        (data_dir / "survey.csv").write_text("data")
        (data_dir / "notes.md").write_text("notes")
        
        result = load_survey_data(data_dir)
        
        filenames = [item[0] for item in result]
        assert ".gitkeep" not in filenames
        assert "survey.csv" in filenames
        assert "notes.md" in filenames
    
    def test_loads_txt_files(self, tmp_data_dir):
        """Test that .txt files are also loaded."""
        data_dir = tmp_data_dir / "data"
        
        (data_dir / "notes.txt").write_text("text notes")
        
        result = load_survey_data(data_dir)
        
        filenames = [item[0] for item in result]
        assert "notes.txt" in filenames
    
    def test_handles_missing_data_directory(self):
        """Test handling when data directory doesn't exist."""
        non_existent = Path("/tmp/does-not-exist")
        
        result = load_survey_data(non_existent)
        
        assert result == []
    
    def test_handles_file_read_errors(self, tmp_data_dir, monkeypatch):
        """Test graceful handling of individual file read errors."""
        data_dir = tmp_data_dir / "data"
        
        # Create files
        (data_dir / "good.csv").write_text("good data")
        (data_dir / "bad.csv").write_text("bad data")
        
        # Mock to fail on specific file
        original_open = open
        def mock_open(path, *args, **kwargs):
            if "bad.csv" in str(path):
                raise IOError("Read error")
            return original_open(path, *args, **kwargs)
        
        monkeypatch.setattr("builtins.open", mock_open)
        
        result = load_survey_data(data_dir)
        
        # Should load good.csv but skip bad.csv
        filenames = [item[0] for item in result]
        assert "good.csv" in filenames
        assert "bad.csv" not in filenames
    
    def test_preserves_file_content_encoding(self, tmp_data_dir):
        """Test that file content encoding is preserved."""
        data_dir = tmp_data_dir / "data"
        
        # Create file with special characters
        content_with_unicode = "Survey Results\n✓ Complete\n• Point 1\n→ Next"
        (data_dir / "unicode.md").write_text(content_with_unicode, encoding='utf-8')
        
        result = load_survey_data(data_dir)
        
        loaded_content = next(item[1] for item in result if item[0] == "unicode.md")
        assert "✓" in loaded_content
        assert "•" in loaded_content
        assert "→" in loaded_content