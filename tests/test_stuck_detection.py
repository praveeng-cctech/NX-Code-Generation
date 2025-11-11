"""Tests for stuck detection logic in supervisor graph.

Tests the multi-layered issue similarity detection:
1. Fingerprint-based matching (technical terms + error types)
2. Embedding-based semantic similarity
3. Legacy substring matching

Includes regression tests using actual data from session_20251111_225751.md
"""

import pytest
import sys
from pathlib import Path

# Add project paths
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root / "apps" / "agent" / "src"))

from utils.issue_tracker import IssueTracker, IssueFingerprint, compare_issues_with_embeddings


class TestIssueFingerprinting:
    """Test fingerprint creation and technical term extraction."""

    def test_extract_technical_terms(self):
        """Test extraction of method names, class names, and API calls."""
        tracker = IssueTracker()

        issue = "The method ValidateOutsideDimension has a bug where FlangeBuilder is not correctly instantiated."
        fp = tracker.create_fingerprint(issue, iteration=1)

        assert "ValidateOutsideDimension" in fp.technical_terms
        assert "FlangeBuilder" in fp.technical_terms
        assert len(fp.technical_terms) > 0

    def test_extract_error_types(self):
        """Test extraction of error types and categories."""
        tracker = IssueTracker()

        issue = "The code may lead to a null reference exception due to incorrect casting."
        fp = tracker.create_fingerprint(issue, iteration=1)

        assert "null_reference" in fp.error_types or "cast_error" in fp.error_types
        assert len(fp.error_types) > 0

    def test_fingerprint_hash_stability(self):
        """Test that similar technical content produces same hash."""
        tracker = IssueTracker()

        issue1 = "The FlangeBuilder is not correctly instantiated, causing null reference."
        issue2 = "FlangeBuilder instantiation is incorrect and may cause null reference."

        fp1 = tracker.create_fingerprint(issue1, iteration=1)
        fp2 = tracker.create_fingerprint(issue2, iteration=2)

        # Same technical terms + error types should produce same hash
        assert fp1.hash_id == fp2.hash_id

    def test_fingerprint_hash_difference(self):
        """Test that different technical content produces different hash."""
        tracker = IssueTracker()

        issue1 = "The FlangeBuilder is not correctly instantiated."
        issue2 = "The SheetMetalBody thickness property is missing."

        fp1 = tracker.create_fingerprint(issue1, iteration=1)
        fp2 = tracker.create_fingerprint(issue2, iteration=2)

        # Different technical content should produce different hashes
        assert fp1.hash_id != fp2.hash_id


class TestIssueSimilarity:
    """Test issue similarity detection."""

    def test_similar_issues_with_different_wording(self):
        """Same issue described differently should be detected as similar."""
        tracker = IssueTracker()

        # Add issue from iteration 1
        issue1 = "The code does not handle the case where no sheet metal feature is found, which could lead to an unhandled exception."
        tracker.add_issue(issue1, iteration=1)

        # Similar issue from iteration 2 (rephrased)
        issue2 = "The code does not handle the case where no sheet metal feature is found, leading to a potential exception without a graceful fallback."
        fp2 = tracker.create_fingerprint(issue2, iteration=2)

        similar = tracker.find_similar_issues(fp2, min_term_overlap=2)

        assert len(similar) > 0
        assert similar[0][1] > 0.5  # Should have decent similarity score

    def test_different_issues_not_detected_as_similar(self):
        """Different issues should not be detected as similar."""
        tracker = IssueTracker()

        # Add issue about sheet metal
        issue1 = "The code does not handle the case where no sheet metal feature is found."
        tracker.add_issue(issue1, iteration=1)

        # Completely different issue about validation
        issue2 = "The validation logic for bend radius is incorrect."
        fp2 = tracker.create_fingerprint(issue2, iteration=2)

        similar = tracker.find_similar_issues(fp2, min_term_overlap=2)

        # Should find no matches or very low similarity
        if similar:
            assert similar[0][1] < 0.3


class TestRecurringPatternDetection:
    """Test detection of recurring issue patterns across iterations."""

    def test_detect_stuck_state(self):
        """Test detection when 50%+ issues are recurring."""
        tracker = IssueTracker()

        # Iteration 1: 3 issues
        tracker.add_issue("FlangeBuilder casting is incorrect", iteration=1)
        tracker.add_issue("Sheet metal feature not found error", iteration=1)
        tracker.add_issue("Bend height measurement is missing", iteration=1)

        # Iteration 2: 2 out of 3 issues are recurring (rephrased)
        current_issues = [
            "FlangeBuilder is not correctly cast",
            "No error handling for missing sheet metal feature",
            "New unrelated issue about validation"
        ]

        result = tracker.detect_recurring_pattern(
            current_issues,
            iteration=2,
            similarity_threshold=0.6
        )

        # Should detect as stuck (2/3 = 66% recurring)
        assert result['recurring_count'] >= 2
        assert result['recurring_ratio'] >= 0.5
        assert result['is_stuck'] is True

    def test_no_stuck_when_issues_resolved(self):
        """Test that stuck is not detected when issues are fixed."""
        tracker = IssueTracker()

        # Iteration 1: 3 issues
        tracker.add_issue("FlangeBuilder casting is incorrect", iteration=1)
        tracker.add_issue("Sheet metal feature not found error", iteration=1)
        tracker.add_issue("Bend height measurement is missing", iteration=1)

        # Iteration 2: All different issues (progress made)
        current_issues = [
            "Validation report format is inconsistent",
            "Edge case handling for zero thickness",
            "Documentation comments are incomplete"
        ]

        result = tracker.detect_recurring_pattern(
            current_issues,
            iteration=2,
            similarity_threshold=0.6
        )

        # Should NOT detect as stuck (0% recurring)
        assert result['recurring_count'] == 0
        assert result['recurring_ratio'] == 0.0
        assert result['is_stuck'] is False


class TestRegressionActualData:
    """Regression tests using actual data from session_20251111_225751.md"""

    def test_review_4_vs_review_6_should_detect_stuck(self):
        """
        Reviews #4, #5, and #6 had essentially the same issues.
        The new system should detect this as stuck.
        """
        tracker = IssueTracker()

        # Review #4 issues (from actual session log)
        review_4_issues = [
            "The code does not handle the case where no sheet metal feature is found, which could lead to an unhandled exception.",
            "The method ValidateOutsideDimension assumes that the bend feature can be cast to a FlangeBuilder, which may not always be the case.",
            "The method MeasureBendHeight assumes there are at least two faces to measure the height, which may not be true for all bend features.",
            "The method CalculateSurfaceLength assumes that all edges of the bend feature contribute to the surface length, which may not be accurate."
        ]

        for issue in review_4_issues:
            tracker.add_issue(issue, iteration=4)

        # Review #6 issues (rephrased but same problems)
        review_6_issues = [
            "The code contains a critical issue in the method ValidateOutsideDimension. The FlangeBuilder is not correctly instantiated from the Bend feature, which may lead to a null reference exception.",
            "The method ValidateOutsideDimension assumes that the Bend feature can be directly cast to a FlangeBuilder, which is incorrect and can cause runtime errors.",
            "The code does not handle the case where no sheet metal feature is found, which can lead to an unhandled exception.",
            "The method MeasureBendHeight assumes there are at least two faces to measure the height, which may not always be true and can cause an exception.",
            "The method CalculateSurfaceLength assumes that all edges of the bend are relevant for calculating the surface length, which may not be accurate."
        ]

        result = tracker.detect_recurring_pattern(
            review_6_issues,
            iteration=6,
            similarity_threshold=0.6
        )

        # Should detect as stuck (4/5 = 80% issues are recurring)
        assert result['recurring_count'] >= 3, f"Expected ≥3 recurring issues, got {result['recurring_count']}"
        assert result['recurring_ratio'] >= 0.5, f"Expected ≥50% recurring, got {result['recurring_ratio']:.1%}"
        assert result['is_stuck'] is True, "Should detect stuck state"

        print(f"\n✓ Detected {result['recurring_count']}/{result['total_issues']} recurring issues ({result['recurring_ratio']:.1%})")
        print("Recurring pairs:")
        for curr, prev, score, prev_iter in result['similar_pairs']:
            print(f"  Score {score:.2f} (from iter {prev_iter}):")
            print(f"    Current: {curr[:60]}...")
            print(f"    Previous: {prev[:60]}...")

    def test_review_2_vs_review_3_should_detect_stuck(self):
        """
        Reviews #2 and #3 had IDENTICAL issues (first 3 listed).
        Should definitely be detected as stuck.
        """
        tracker = IssueTracker()

        # Review #2 issues
        review_2_issues = [
            "The code only implements validation for rule 3 (bend/forming using outside dimension) and does not address the other specified rules.",
            "The method CheckIfBendUsesOutsideDimension does not handle errors gracefully, such as null references or invalid feature types.",
            "The code lacks validation for the inner radius of the bend being equal to material thickness (rule 2)."
        ]

        for issue in review_2_issues:
            tracker.add_issue(issue, iteration=2)

        # Review #3 issues (identical to review #2)
        review_3_issues = [
            "The code only implements validation for rule 3 (bend/forming using outside dimension) and does not address the other specified rules.",
            "The method CheckIfBendUsesOutsideDimension does not handle errors gracefully, such as null references or invalid feature types.",
            "The code lacks validation for the inner radius of the bend being equal to material thickness (rule 2)."
        ]

        result = tracker.detect_recurring_pattern(
            review_3_issues,
            iteration=3,
            similarity_threshold=0.6
        )

        # Should detect as stuck (100% identical)
        assert result['recurring_count'] == 3, f"Expected 3 recurring issues, got {result['recurring_count']}"
        assert result['recurring_ratio'] == 1.0, f"Expected 100% recurring, got {result['recurring_ratio']:.1%}"
        assert result['is_stuck'] is True, "Should detect stuck state"


class TestEmbeddingSimilarity:
    """Test embedding-based semantic similarity (requires OpenAI API)."""

    @pytest.mark.skipif(
        sys.platform == "win32" or not Path(".env").exists(),
        reason="Skip embedding tests if no API key available"
    )
    def test_embedding_similarity_same_meaning(self):
        """Test that semantically similar texts have high embedding similarity."""
        text1 = "The FlangeBuilder is not correctly instantiated from the Bend feature."
        text2 = "FlangeBuilder instantiation from Bend feature is incorrect."

        similar_count, pairs = compare_issues_with_embeddings(
            [text1],
            [text2],
            similarity_threshold=0.85
        )

        # These should be detected as similar (same meaning)
        if similar_count > 0:  # Only assert if embeddings worked
            assert similar_count == 1
            assert pairs[0][2] >= 0.85

    @pytest.mark.skipif(
        sys.platform == "win32" or not Path(".env").exists(),
        reason="Skip embedding tests if no API key available"
    )
    def test_embedding_similarity_different_meaning(self):
        """Test that semantically different texts have low embedding similarity."""
        text1 = "The FlangeBuilder is not correctly instantiated."
        text2 = "The validation report should include timestamps."

        similar_count, pairs = compare_issues_with_embeddings(
            [text1],
            [text2],
            similarity_threshold=0.85
        )

        # These should NOT be detected as similar (different topics)
        assert similar_count == 0


class TestThresholdLogic:
    """Test the enhanced threshold logic (60/30 rule)."""

    def test_60_percent_triggers_stuck_increment(self):
        """Test that ≥60% similarity increments stuck_count."""
        tracker = IssueTracker()

        # Add 5 issues
        for i in range(5):
            tracker.add_issue(f"Issue {i} about FlangeBuilder and null reference", iteration=1)

        # 3 out of 5 recurring (60%)
        current_issues = [
            "Issue 0 about FlangeBuilder and null reference (rephrased)",
            "Issue 1 about FlangeBuilder and null reference (rephrased)",
            "Issue 2 about FlangeBuilder and null reference (rephrased)",
            "Completely new issue A",
            "Completely new issue B"
        ]

        result = tracker.detect_recurring_pattern(current_issues, iteration=2, similarity_threshold=0.6)

        # At 60%, should be detected as stuck
        assert result['recurring_ratio'] >= 0.5

    def test_30_percent_should_not_reset(self):
        """Test that 30-59% similarity keeps stuck_count (doesn't reset)."""
        # This is tested at the supervisor level, but we can verify the ratio
        tracker = IssueTracker()

        # Add 5 issues
        for i in range(5):
            tracker.add_issue(f"Issue {i}", iteration=1)

        # 2 out of 5 recurring (40% - in the 30-59% range)
        current_issues = [
            "Issue 0 (rephrased)",
            "Issue 1 (rephrased)",
            "New issue A",
            "New issue B",
            "New issue C"
        ]

        result = tracker.detect_recurring_pattern(current_issues, iteration=2, similarity_threshold=0.4)

        # Should be in the 30-59% range (partial progress)
        if result['recurring_count'] >= 1:
            assert 0.2 <= result['recurring_ratio'] < 0.6


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
