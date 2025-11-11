"""Issue tracking and similarity detection for stuck detection in reviewer-programmer loops.

This module provides utilities to:
1. Create fingerprints of review issues for tracking across iterations
2. Calculate semantic similarity between issues using embeddings
3. Extract technical terms for keyword-based matching
4. Detect when the same issues recur across multiple review cycles
"""

import re
import hashlib
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class IssueFingerprint:
    """Fingerprint of a review issue for tracking across iterations."""

    raw_text: str
    technical_terms: List[str]  # Method names, class names, API calls
    error_types: List[str]  # Exception types, error categories
    hash_id: str  # Unique hash based on technical content
    iteration: int
    timestamp: str


class IssueTracker:
    """Tracks review issues across iterations to detect stuck states."""

    def __init__(self):
        self.issue_history: List[IssueFingerprint] = []

    def create_fingerprint(self, issue_text: str, iteration: int) -> IssueFingerprint:
        """
        Create a fingerprint for an issue.

        Args:
            issue_text: The raw issue description from reviewer
            iteration: The iteration number

        Returns:
            IssueFingerprint object
        """
        technical_terms = self._extract_technical_terms(issue_text)
        error_types = self._extract_error_types(issue_text)

        # Create hash from technical content (more stable than full text)
        hash_content = " ".join(sorted(technical_terms + error_types)).lower()
        hash_id = hashlib.md5(hash_content.encode()).hexdigest()[:8]

        return IssueFingerprint(
            raw_text=issue_text,
            technical_terms=technical_terms,
            error_types=error_types,
            hash_id=hash_id,
            iteration=iteration,
            timestamp=datetime.now().isoformat()
        )

    def _extract_technical_terms(self, text: str) -> List[str]:
        """
        Extract technical terms from issue text.

        Looks for:
        - Method names (camelCase, PascalCase)
        - Class names (PascalCase)
        - API calls (Namespace.Class.Method)
        - Property names
        """
        terms = []

        # Pattern 1: PascalCase/camelCase identifiers (method/class names)
        # Matches: ValidateOutsideDimension, FlangeBuilder, bendFeature
        pattern_identifiers = r'\b[A-Z][a-z]+(?:[A-Z][a-z]+)*\b|\b[a-z]+(?:[A-Z][a-z]+)+\b'
        terms.extend(re.findall(pattern_identifiers, text))

        # Pattern 2: API calls with dots (NXOpen.Features.Bend)
        pattern_api = r'\b[A-Z][a-zA-Z0-9]*(?:\.[A-Z][a-zA-Z0-9]*)+\b'
        terms.extend(re.findall(pattern_api, text))

        # Pattern 3: Method calls with parentheses
        pattern_methods = r'\b([A-Z][a-zA-Z0-9]*)\s*\('
        terms.extend(re.findall(pattern_methods, text))

        # Deduplicate and filter out common words
        common_words = {'The', 'This', 'Code', 'Method', 'Feature', 'Property'}
        terms = [t for t in set(terms) if t not in common_words and len(t) > 2]

        return sorted(terms)

    def _extract_error_types(self, text: str) -> List[str]:
        """
        Extract error types and categories from issue text.

        Looks for:
        - Exception types (NullReferenceException, etc.)
        - Error keywords (error, exception, issue, bug, problem)
        - Error categories (null reference, casting, validation)
        """
        error_types = []

        # Pattern 1: Explicit exception types
        pattern_exceptions = r'\b(\w+Exception)\b'
        error_types.extend(re.findall(pattern_exceptions, text, re.IGNORECASE))

        # Pattern 2: Error keywords with context
        error_keywords = [
            ('null reference', 'null_reference'),
            ('casting', 'cast_error'),
            ('cast', 'cast_error'),
            ('exception', 'exception'),
            ('error handling', 'error_handling'),
            ('unhandled', 'unhandled_error'),
            ('validation', 'validation_error'),
            ('incomplete', 'incomplete_implementation'),
            ('placeholder', 'placeholder'),
            ('not implemented', 'not_implemented'),
            ('missing', 'missing_implementation'),
        ]

        text_lower = text.lower()
        for keyword, category in error_keywords:
            if keyword in text_lower:
                error_types.append(category)

        return sorted(set(error_types))

    def add_issue(self, issue_text: str, iteration: int) -> IssueFingerprint:
        """Add an issue to the tracking history."""
        fingerprint = self.create_fingerprint(issue_text, iteration)
        self.issue_history.append(fingerprint)
        return fingerprint

    def find_similar_issues(
        self,
        current_fingerprint: IssueFingerprint,
        min_term_overlap: int = 1
    ) -> List[Tuple[IssueFingerprint, float]]:
        """
        Find similar issues from history based on fingerprint matching.

        Args:
            current_fingerprint: The fingerprint to compare
            min_term_overlap: Minimum number of technical terms that must overlap

        Returns:
            List of (fingerprint, similarity_score) tuples, sorted by similarity
        """
        similar = []

        for past_fp in self.issue_history:
            # Skip if same iteration
            if past_fp.iteration == current_fingerprint.iteration:
                continue

            # Special case: if hashes match, they're identical (100% similar)
            if current_fingerprint.hash_id == past_fp.hash_id:
                similar.append((past_fp, 1.0))
                continue

            # Calculate similarity score based on term and error overlap
            term_overlap = len(
                set(current_fingerprint.technical_terms) &
                set(past_fp.technical_terms)
            )
            error_overlap = len(
                set(current_fingerprint.error_types) &
                set(past_fp.error_types)
            )

            # Weighted similarity score (terms are more important than error types)
            total_terms = len(set(current_fingerprint.technical_terms) | set(past_fp.technical_terms))
            total_errors = len(set(current_fingerprint.error_types) | set(past_fp.error_types))

            if total_terms == 0 and total_errors == 0:
                continue

            term_similarity = term_overlap / total_terms if total_terms > 0 else 0
            error_similarity = error_overlap / total_errors if total_errors > 0 else 0

            # Weighted average (70% terms, 30% errors)
            # If no terms, rely 100% on error types
            if total_terms == 0:
                similarity = error_similarity
            elif total_errors == 0:
                similarity = term_similarity
            else:
                similarity = 0.7 * term_similarity + 0.3 * error_similarity

            # Include if meets minimum term overlap OR has error overlap when no terms available
            if term_overlap >= min_term_overlap or (total_terms == 0 and error_overlap > 0):
                similar.append((past_fp, similarity))

        # Sort by similarity descending
        similar.sort(key=lambda x: x[1], reverse=True)
        return similar

    def detect_recurring_pattern(
        self,
        current_issues: List[str],
        iteration: int,
        similarity_threshold: float = 0.6
    ) -> Dict[str, any]:
        """
        Detect if current issues are recurring from previous iterations.

        Args:
            current_issues: List of issue strings from current review
            iteration: Current iteration number
            similarity_threshold: Minimum similarity to consider issues as "same"

        Returns:
            Dictionary with:
            - recurring_count: Number of current issues that are recurring
            - total_issues: Total number of current issues
            - recurring_ratio: Ratio of recurring issues
            - similar_pairs: List of (current_issue, past_issue, similarity) tuples
            - is_stuck: Boolean indicating if system appears stuck
        """
        # Create fingerprints for current issues
        current_fps = [
            self.create_fingerprint(issue, iteration)
            for issue in current_issues
        ]

        recurring_count = 0
        similar_pairs = []

        for current_fp in current_fps:
            # Find similar issues from past
            similar = self.find_similar_issues(current_fp, min_term_overlap=1)

            if similar:
                best_match, similarity = similar[0]
                if similarity >= similarity_threshold:
                    recurring_count += 1
                    similar_pairs.append((
                        current_fp.raw_text,
                        best_match.raw_text,
                        similarity,
                        best_match.iteration
                    ))

        total_issues = len(current_issues)
        recurring_ratio = recurring_count / total_issues if total_issues > 0 else 0

        # Consider "stuck" if 50% or more issues are recurring
        is_stuck = recurring_ratio >= 0.5

        return {
            'recurring_count': recurring_count,
            'total_issues': total_issues,
            'recurring_ratio': recurring_ratio,
            'similar_pairs': similar_pairs,
            'is_stuck': is_stuck,
            'iteration': iteration
        }

    def get_history_summary(self) -> str:
        """Get a human-readable summary of the issue history."""
        if not self.issue_history:
            return "No issues tracked yet."

        summary = [f"Tracked {len(self.issue_history)} issues across iterations:"]

        # Group by iteration
        by_iteration = {}
        for fp in self.issue_history:
            if fp.iteration not in by_iteration:
                by_iteration[fp.iteration] = []
            by_iteration[fp.iteration].append(fp)

        for iteration in sorted(by_iteration.keys()):
            fps = by_iteration[iteration]
            summary.append(f"\nIteration {iteration}: {len(fps)} issues")
            for fp in fps[:3]:  # Show first 3
                terms = ', '.join(fp.technical_terms[:5])
                summary.append(f"  - Hash {fp.hash_id}: [{terms}]")
            if len(fps) > 3:
                summary.append(f"  ... and {len(fps) - 3} more")

        return "\n".join(summary)


def calculate_embedding_similarity(
    text1: str,
    text2: str,
    embeddings_model=None
) -> float:
    """
    Calculate semantic similarity between two texts using embeddings.

    Args:
        text1: First text
        text2: Second text
        embeddings_model: Optional embeddings model (LangChain OpenAIEmbeddings)
                         If None, will create a new instance

    Returns:
        Cosine similarity score between 0 and 1
    """
    try:
        if embeddings_model is None:
            from langchain_openai import OpenAIEmbeddings
            embeddings_model = OpenAIEmbeddings(model="text-embedding-3-small")

        # Get embeddings
        emb1 = embeddings_model.embed_query(text1)
        emb2 = embeddings_model.embed_query(text2)

        # Calculate cosine similarity
        import numpy as np
        emb1 = np.array(emb1)
        emb2 = np.array(emb2)

        dot_product = np.dot(emb1, emb2)
        norm1 = np.linalg.norm(emb1)
        norm2 = np.linalg.norm(emb2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(dot_product / (norm1 * norm2))

    except Exception as e:
        print(f"[IssueTracker] Embedding similarity failed: {e}")
        return 0.0  # Fallback to no similarity if embeddings fail


def compare_issues_with_embeddings(
    current_issues: List[str],
    previous_issues: List[str],
    similarity_threshold: float = 0.85
) -> Tuple[int, List[Tuple[str, str, float]]]:
    """
    Compare two sets of issues using embedding-based similarity.

    Args:
        current_issues: Current review's issues
        previous_issues: Previous review's issues
        similarity_threshold: Threshold for considering issues as "same"

    Returns:
        Tuple of (similar_count, pairs) where pairs is list of (current, prev, score)
    """
    try:
        from langchain_openai import OpenAIEmbeddings
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

        similar_count = 0
        similar_pairs = []

        for curr_issue in current_issues:
            best_similarity = 0.0
            best_match = None

            for prev_issue in previous_issues:
                similarity = calculate_embedding_similarity(
                    curr_issue,
                    prev_issue,
                    embeddings
                )

                if similarity > best_similarity:
                    best_similarity = similarity
                    best_match = prev_issue

            if best_similarity >= similarity_threshold:
                similar_count += 1
                similar_pairs.append((curr_issue, best_match, best_similarity))

        return similar_count, similar_pairs

    except Exception as e:
        print(f"[IssueTracker] Embedding comparison failed: {e}")
        return 0, []  # Fallback: no similar issues if embeddings fail
