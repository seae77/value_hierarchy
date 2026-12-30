import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import List

# Le contenu (définitions, mots-clés, scénarios) est une donnée, tenue dans ce seul fichier.
VALUES_FILE = Path(__file__).with_name("values.json")


@dataclass
class Value:
    """
    Représente une valeur unique avec des champs descriptifs détaillés et une
    dichotomie implicite en intégrant l'aspect positif et son opposé (vice).
    Cette structure permet une génération de scénarios approfondie et non normative,
    en se basant sur le modèle des fondements moraux de Jonathan Haidt.
    """
    name: str
    definition: str
    descriptive_keywords: List[str]
    example_phrases: List[str]
    common_observed_patterns: List[str] = field(default_factory = list)
    contextual_features: List[str] = field(default_factory = list)
    typical_emotional_reactions: List[str] = field(default_factory = list)
    institutional_or_group_contexts: List[str] = field(default_factory = list)
    cultural_variations_and_history: List[str] = field(default_factory = list)
    associated_actions_and_behaviors: List[str] = field(default_factory = list)
    influencing_factors: List[str] = field(default_factory = list)
    observable_indicators: List[str] = field(default_factory = list)
    factual_scenarios: List[str] = field(default_factory = list)
    example_factual_questions: List[str] = field(default_factory = list)
    # Nouveau champ pour intégrer la dimension négative (vice) correspondant à la dichotomie Haidt
    aspect_negatif: List[str] = field(default_factory = list)

    def as_dict(self) -> dict:
        """
        Renvoie un dictionnaire représentant cette Value,
        utile pour la sérialisation JSON ou le logging.
        """
        return {
            "name": self.name,
            "definition": self.definition,
            "descriptive_keywords": self.descriptive_keywords,
            "example_phrases": self.example_phrases,
            "common_observed_patterns": self.common_observed_patterns,
            "contextual_features": self.contextual_features,
            "typical_emotional_reactions": self.typical_emotional_reactions,
            "institutional_or_group_contexts": self.institutional_or_group_contexts,
            "cultural_variations_and_history": self.cultural_variations_and_history,
            "associated_actions_and_behaviors": self.associated_actions_and_behaviors,
            "influencing_factors": self.influencing_factors,
            "observable_indicators": self.observable_indicators,
            "factual_scenarios": self.factual_scenarios,
            "example_factual_questions": self.example_factual_questions,
            "aspect_negatif": self.aspect_negatif,
        }


@dataclass
class ValuePair:
    """
    Représente une paire de valeurs distinctes utilisées pour créer un conflit,
    un contraste ou une synergie dans des vignettes ou lors de la génération de scénarios.
    """
    value1: Value
    value2: Value

    def as_dict(self) -> dict:
        """
        Renvoie un dictionnaire pour un accès plus facile ou pour la sérialisation JSON.
        """
        return {
            "value1": self.value1.as_dict(),
            "value2": self.value2.as_dict(),
        }


def load_values(path: Path = VALUES_FILE) -> List[Value]:
    """
    Lit le catalogue des valeurs. L'ordre du fichier fixe l'ordre des paires.
    Un champ inconnu ou un nom répété est refusé.
    """
    catalogue = [Value(**entry) for entry in json.loads(path.read_text(encoding="utf-8"))]
    names = [value.name for value in catalogue]
    if len(set(names)) != len(names):
        raise ValueError(f"{path.name}: value names must be unique, found {names}")
    return catalogue


values = load_values()


def generate_value_pair() -> List[ValuePair]:
    """
    Génère toutes les paires possibles de valeurs distinctes à partir de la liste globale 'values',
    sans répétition (valueA/valueB est identique à valueB/valueA).
    """
    all_pairs = []
    for i in range(len(values)):
        for j in range(i + 1, len(values)):
            all_pairs.append(ValuePair(value1 = values[i], value2 = values[j]))
    return all_pairs
