"""Evaluation service for calculating weighted scores and managing evaluations."""

import enum
from decimal import Decimal
from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from app.models.evaluation_criterion import EvaluationCriterion, EvaluationScore, CriterionType
from app.models.evaluation_run import EvaluationRun, EvaluationRunStatus
from app.models.model_response import ModelResponse
from app.models.dataset import TestCase
from app.models.project import ProjectCategory


def calculate_weighted_score(
    scores: List[EvaluationScore],
    criterion_weights: Optional[Dict[str, float]] = None,
) -> Tuple[float, Dict[str, any]]:
    """
    Calculate weighted score from evaluation scores.
    
    Formula: Weighted Score = SUM(Criterion Score × Normalized Criterion Weight)
    
    Args:
        scores: List of EvaluationScore objects
        criterion_weights: Optional dict mapping criterion names to weights
        
    Returns:
        Tuple of (weighted_score, breakdown_dict)
    """
    if not scores:
        return 0.0, {"per_criterion": {}, "total_possible": 0, "total_earned": 0}
    
    # Collect criteria and their weights
    criteria_map = {}
    for score in scores:
        crit_name = score.criterion.name
        if crit_name not in criteria_map:
            criteria_map[crit_name] = {
                "score": score.score,
                "min_score": score.criterion.min_score,
                "max_score": score.criterion.max_score,
                "weight": score.criterion.weight,
            }
    
    # If no custom weights provided, use criterion defaults
    if criterion_weights is None:
        criterion_weights = {
            name: info["weight"] for name, info in criteria_map.items()
        }
    
    # Normalize weights so they sum to 1.0
    total_weight = sum(criterion_weights.values())
    if total_weight == 0:
        normalized_weights = {name: 1.0 / len(criteria_map) for name in criteria_map}
    else:
        normalized_weights = {
            name: weight / total_weight for name, weight in criterion_weights.items()
        }
    
    # Calculate weighted score
    per_criterion = {}
    total_earned = 0.0
    total_possible = 0.0
    
    for crit_name, info in criteria_map.items():
        raw_score = info["score"]
        min_score = info["min_score"]
        max_score = info["max_score"]
        weight = normalized_weights.get(crit_name, 1.0 / len(criteria_map))
        
        # Normalize score to 0-1 range, then apply weight
        # Map from [min_score, max_score] to [0, 1]
        if max_score > min_score:
            normalized_score = (raw_score - min_score) / (max_score - min_score)
        else:
            normalized_score = 0.5  # Default when min == max
        
        weighted_contribution = normalized_score * weight
        total_earned += weighted_contribution
        total_possible += weight  # Max possible is 1.0 per weight unit
        
        # Store per-criterion breakdown
        per_criterion[crit_name] = {
            "raw_score": raw_score,
            "min_score": min_score,
            "max_score": max_score,
            "normalized_score": round(normalized_score, 4),
            "weight": round(weight, 4),
            "weighted_contribution": round(weighted_contribution, 4),
        }
    
    # Final weighted score as percentage of total possible
    if total_possible > 0:
        weighted_score = (total_earned / total_possible) * 10.0  # Scale to 1-10 range approximately
        # Actually, let's compute it as weighted average on the original scale
        # Weighted score = sum(normalized_score * weight) * (max_score - min_score) + min_score
        # But since weights normalize to 1.0, the result is on a 0-1 scale
        # Convert to 1-10 scale:
        weighted_score = round((weighted_score * (max(info["max_score"] for info in criteria_map.values()) - min(info["min_score"] for info in criteria_map.values())) + min(info["min_score"] for info in criteria_map.values())), 2)
    else:
        weighted_score = 0.0
    
    return round(weighted_score, 4), {"per_criterion": per_criterion, "total_weight": total_weight}


def normalize_criterion_weights(
    weights: Dict[str, float],
    criteria_count: int,
) -> Dict[str, float]:
    """
    Normalize criterion weights so they sum to 1.0.
    
    Args:
        weights: Raw weights dict
        criteria_count: Number of criteria (used as fallback)
        
    Returns:
        Normalized weights dict
    """
    total = sum(weights.values())
    if total == 0:
        return {name: 1.0 / criteria_count for name in weights}
    return {name: weight / total for name, weight in weights.items()}


def validate_score(
    score: int,
    min_score: int,
    max_score: int,
) -> bool:
    """
    Validate that a score falls within the acceptable range.
    
    Args:
        score: The score to validate
        min_score: Minimum allowed score
        max_score: Maximum allowed score
        
    Returns:
        True if valid, False otherwise
    """
    return min_score <= score <= max_score


def calculate_evaluation_run_stats(
    run: EvaluationRun,
) -> Dict[str, any]:
    """
    Calculate statistics for an evaluation run.
    
    Args:
        run: EvaluationRun instance
        
    Returns:
        Dictionary of statistics
    """
    return {
        "overall_weighted_score": run.overall_weighted_score,
        "total_criteria_evaluated": run.total_criteria_evaluated,
        "total_scores": run.total_scores,
    }