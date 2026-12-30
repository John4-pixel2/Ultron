from swarm import i18n


def test_languages_and_default():
    assert i18n.DEFAULT_LANGUAGE == "de"
    assert set(i18n.LANGUAGES) == {"de", "en"}


def test_normalize_language_aliases_and_fallback():
    assert i18n.normalize_language("de-DE") == "de"
    assert i18n.normalize_language("en-US") == "en"
    assert i18n.normalize_language("english") == "en"
    assert i18n.normalize_language("deutsch") == "de"
    assert i18n.normalize_language(None) == "de"
    assert i18n.normalize_language("fr") == "de"
    assert i18n.normalize_language("") == "de"


def test_de_and_en_have_identical_keys():
    de = set(i18n.TEXTS["de"])
    en = set(i18n.TEXTS["en"])
    assert de == en
    assert de, "TEXTS darf nicht leer sein"


def test_no_empty_translation_values():
    for lang, entries in i18n.TEXTS.items():
        for key, value in entries.items():
            assert isinstance(value, str), f"{lang}:{key} ist kein String"
            # Einige wenige Keys sind bewusst leer (ungenutzte Platzhalter).
            if value == "":
                assert key in {"approvals.description_missing", "advisor.history_no_logs"}


def test_t_formats_placeholders_and_falls_back():
    assert i18n.t("metric.approved", "de", n=3) == "3 freigegeben"
    assert i18n.t("metric.approved", "en", n=3) == "3 approved"
    # Unbekannte Sprache -> Default (deutsch)
    assert i18n.t("metric.open_approvals", "fr") == i18n.t("metric.open_approvals", "de")
    # Unbekannter Key -> Key selbst
    assert i18n.t("does.not.exist", "de") == "does.not.exist"


def test_llm_prompts_differ_by_language_and_instruct_language():
    de_system = i18n.t("sommelier.system_prompt", "de")
    en_system = i18n.t("sommelier.system_prompt", "en")
    assert de_system != en_system
    assert "Deutsch" in de_system
    assert "English" in en_system

    de_advisor = i18n.t("advisor.system_prompt", "de")
    en_advisor = i18n.t("advisor.system_prompt", "en")
    assert "Deutsch" in de_advisor
    assert "English" in en_advisor
    assert de_advisor != en_advisor
