from app.evaluation import EvaluationService


def test_recall_at_k_is_calculated_correctly():
    service = EvaluationService()
    recall = service.recall_at_k(["a", "b"], ["a", "x", "b"], k=2)
    assert recall == 0.5


def test_precision_at_k_is_calculated_correctly():
    service = EvaluationService()
    precision = service.precision_at_k(["a", "b"], ["a", "x", "b"], k=2)
    assert precision == 0.5
