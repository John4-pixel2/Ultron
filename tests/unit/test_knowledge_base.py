"""
Unit tests for the KnowledgeBase module.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class TestKnowledgeBase(unittest.TestCase):
    """Tests for the knowledge base module."""

    @patch("src.ai.knowledge_base.get_collection")
    def test_query_returns_empty_list_when_db_is_unavailable(self, mock_get_collection):
        """Test that querying returns an empty list if the DB collection is None."""
        mock_get_collection.return_value = None
        from src.ai.knowledge_base import query_similar_interactions

        results = query_similar_interactions("any query")
        self.assertEqual(results, [])
        mock_get_collection.assert_called_once()

    @patch("src.ai.knowledge_base.get_sentence_transformer_model")
    @patch("src.ai.knowledge_base.get_collection")
    def test_add_interaction_handles_db_error(
        self, mock_get_collection, mock_get_model
    ):
        """Test that add_interaction handles exceptions gracefully."""
        from src.ai.knowledge_base import add_interaction

        mock_model_instance = MagicMock()
        mock_get_model.return_value = mock_model_instance
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection
        mock_collection.add.side_effect = Exception("DB connection failed")
        add_interaction("test_id", "test text", {})
        mock_collection.add.assert_called_once()

    @patch("src.ai.knowledge_base.get_sentence_transformer_model")
    @patch("src.ai.knowledge_base.get_collection")
    def test_add_and_query_success_path(self, mock_get_collection, mock_get_model):
        """Validates the success path for both adding and querying interactions."""
        from src.ai.knowledge_base import add_interaction, query_similar_interactions

        mock_model_instance = MagicMock()
        mock_get_model.return_value = mock_model_instance
        mock_embedding = [0.1, 0.2, 0.3]
        mock_model_instance.encode.return_value.tolist.return_value = mock_embedding
        mock_collection = MagicMock()
        mock_get_collection.return_value = mock_collection
        mock_collection.query.return_value = {
            "ids": [["test_id_1"]],
            "metadatas": [[{"solution_code": "print('hello')"}]],
            "documents": [["A test document"]],
            "distances": [[0.1]],
        }
        add_interaction(
            "test_id_1", "A test document", {"solution_code": "print('hello')"}
        )
        mock_collection.add.assert_called_once_with(
            ids=["test_id_1"],
            embeddings=[mock_embedding],
            metadatas=[
                {"solution_code": "print('hello')", "category": "code_solution"}
            ],
            documents=["A test document"],
        )
        results = query_similar_interactions("some query")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["id"], "test_id_1")
        self.assertAlmostEqual(results[0]["similarity"], 0.9)


if __name__ == "__main__":
    unittest.main()
