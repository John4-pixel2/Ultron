"""Module for einpflegen von wissen."""

from src.ai.knowledge_base import save_knowledge_summary


def add_design_rule_to_knowledge_base():
    """
    Fügt eine spezifische Design-Regel zur Wissensbasis hinzu.
    """
    file_to_comment_on = "templates/v2/partials/manager_dashboard.html"
    design_rule = "Für Tabellen immer die Klassen 'min-w-full', 'bg-white' und 'border' verwenden, um ein konsistentes Design zu gewährleisten."
    target_expert = "UI/UX-Developer"
    save_knowledge_summary(
        file_path=file_to_comment_on, summary=design_rule, target_agent=target_expert
    )
    print("Design-Regel wurde erfolgreich zum Gedächtnis hinzugefügt.")


if __name__ == "__main__":
    add_design_rule_to_knowledge_base()
