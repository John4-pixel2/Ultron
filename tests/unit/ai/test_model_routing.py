"""Tests für src/ai/model_routing.py — reine, netzwerkunabhängige Funktionen."""

import unittest

from src.ai.model_routing import (
    filter_models_for_provider,
    infer_provider,
    is_provider_compatible,
    resolve_model_for_provider,
)


class TestInferProvider(unittest.TestCase):
    """infer_provider soll Modelle dem richtigen Provider zuordnen."""

    def test_none_and_auto(self):
        self.assertEqual(infer_provider(None), 'auto')
        self.assertEqual(infer_provider('auto'), 'auto')
        self.assertEqual(infer_provider(''), 'auto')

    def test_explicit_prefixes(self):
        self.assertEqual(infer_provider('groq/llama-3.3-70b-versatile'), 'groq')
        self.assertEqual(infer_provider('openrouter/qwen/qwen3-coder:free'), 'openrouter')
        self.assertEqual(infer_provider('mistral/mistral-large-latest'), 'mistral')
        self.assertEqual(infer_provider('nvidia/meta/llama-3.1-70b-instruct'), 'nvidia')
        self.assertEqual(infer_provider('deepseek/deepseek-v3.1:free'), 'deepseek')

    def test_nvidia_free_is_openrouter(self):
        # nvidia/*:free wird gemäss FreeLLM-Katalog über OpenRouter proxiert.
        self.assertEqual(
            infer_provider('nvidia/nemotron-3-super-120b-a12b:free'), 'openrouter'
        )
        # Ohne :free bleibt es bei NVIDIA.
        self.assertEqual(
            infer_provider('nvidia/nemotron-3-super-120b-a12b'), 'nvidia'
        )

    def test_known_direct_names(self):
        self.assertEqual(infer_provider('llama-3.3-70b-versatile'), 'groq')
        self.assertEqual(infer_provider('llama-3.1-8b-instant'), 'groq')
        self.assertEqual(infer_provider('openai/gpt-oss-120b'), 'groq')
        self.assertEqual(infer_provider('openai/gpt-oss-20b'), 'groq')
        self.assertEqual(infer_provider('mistral-large-latest'), 'mistral')
        self.assertEqual(infer_provider('codestral-latest'), 'mistral')

    def test_unknown_returns_unknown(self):
        self.assertEqual(infer_provider('irgendein-seltsames-modell'), 'unknown')


class TestIsProviderCompatible(unittest.TestCase):
    """is_provider_compatible entscheidet, ob ein Modell für einen Provider passt."""

    def test_groq_accepts_groq_and_unknown(self):
        self.assertTrue(is_provider_compatible('llama-3.3-70b-versatile', 'groq'))
        self.assertTrue(is_provider_compatible('irgendein-modell', 'groq'))
        self.assertFalse(is_provider_compatible('qwen/qwen3-coder:free', 'groq'))

    def test_freellm_rejects_groq_native(self):
        self.assertFalse(is_provider_compatible('llama-3.3-70b-versatile', 'free_llm_api'))
        self.assertTrue(is_provider_compatible('qwen/qwen3-coder:free', 'free_llm_api'))
        self.assertTrue(is_provider_compatible('auto', 'free_llm_api'))

    def test_exact_provider_match(self):
        self.assertTrue(is_provider_compatible('deepseek/deepseek-v3.1:free', 'deepseek'))
        self.assertFalse(is_provider_compatible('deepseek/deepseek-v3.1:free', 'groq'))


class TestFilterModelsForProvider(unittest.TestCase):
    """filter_models_for_provider erhält die Reihenfolge bei."""

    def test_filters_and_keeps_order(self):
        models = [
            'qwen/qwen3-coder:free',      # openrouter
            'llama-3.3-70b-versatile',     # groq
            'mistral-large-latest',        # mistral
            'llama-3.1-8b-instant',        # groq
        ]
        groq_models = filter_models_for_provider(models, 'groq')
        self.assertEqual(groq_models, ['llama-3.3-70b-versatile', 'llama-3.1-8b-instant'])

        freellm_models = filter_models_for_provider(models, 'free_llm_api')
        self.assertEqual(
            freellm_models,
            ['qwen/qwen3-coder:free', 'mistral-large-latest'],
        )


class TestResolveModelForProvider(unittest.TestCase):
    """resolve_model_for_provider wählt den besten Treffer oder Default."""

    def test_groq_uses_primary_when_compatible(self):
        model, source = resolve_model_for_provider(
            agent_primary='llama-3.3-70b-versatile',
            agent_fallbacks=['qwen/qwen3-coder:free'],
            provider='groq',
        )
        self.assertEqual(model, 'llama-3.3-70b-versatile')
        self.assertEqual(source, 'mapping-primary')

    def test_groq_skips_incompatible_primary_uses_fallback(self):
        model, source = resolve_model_for_provider(
            agent_primary='qwen/qwen3-coder:free',      # nicht Groq
            agent_fallbacks=['llama-3.3-70b-versatile'],  # Groq
            provider='groq',
        )
        self.assertEqual(model, 'llama-3.3-70b-versatile')
        self.assertEqual(source, 'mapping-fallback')

    def test_groq_explicit_model_wins(self):
        model, source = resolve_model_for_provider(
            agent_primary='qwen/qwen3-coder:free',
            agent_fallbacks=[],
            provider='groq',
            explicit_model='llama-3.1-8b-instant',
        )
        self.assertEqual(model, 'llama-3.1-8b-instant')
        self.assertEqual(source, 'explicit')

    def test_freellm_uses_primary_when_in_catalog(self):
        model, source = resolve_model_for_provider(
            agent_primary='qwen/qwen3-coder:free',
            agent_fallbacks=['llama-3.3-70b-versatile'],
            provider='free_llm_api',
            catalog_ids={'qwen/qwen3-coder:free', 'deepseek/deepseek-v3.1:free'},
        )
        self.assertEqual(model, 'qwen/qwen3-coder:free')
        self.assertEqual(source, 'mapping-primary')

    def test_freellm_skips_not_in_catalog_uses_auto(self):
        model, source = resolve_model_for_provider(
            agent_primary='qwen/qwen3-next-80b-a3b-instruct:free',  # nicht im Katalog
            agent_fallbacks=['llama-3.3-70b-versatile'],             # Groq-nativ, nicht für FreeLLM
            provider='free_llm_api',
            catalog_ids={'deepseek/deepseek-v3.1:free'},
        )
        self.assertEqual(model, 'auto')
        self.assertEqual(source, 'provider-default')

    def test_unknown_model_goes_to_freellm(self):
        model, source = resolve_model_for_provider(
            agent_primary='irgendein-unbekanntes-modell',
            agent_fallbacks=[],
            provider='free_llm_api',
            catalog_ids=None,  # kein Katalog → keine Einschränkung
        )
        self.assertEqual(model, 'irgendein-unbekanntes-modell')
        self.assertEqual(source, 'mapping-primary')


if __name__ == '__main__':
    unittest.main()
