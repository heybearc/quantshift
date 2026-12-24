from qs_v2.governance import run_governance, seed_registry


def test_registry_keeps_immutable_versions_and_diff():
    registry = seed_registry()
    classic = registry.get("classic", "1")
    candidate = registry.get("184", "1")
    assert classic["digest"] != candidate["digest"]
    assert candidate["parent"] == "classic@1"
    diff = registry.version_diff("classic", "1", "184", "1")
    assert "parameters" in diff["changed"]
    assert diff["same_artifact"] is False
    report = registry.candidate_report("184", "1")
    assert report["digest"] == candidate["digest"]


def test_run_governance_exports_registry_candidate_and_rollback_preview():
    exported = run_governance()
    assert exported["champion"] == "classic@1"
    assert exported["challenger"] == "184@1"
    assert exported["rollback_target"] is None
    assert exported["operating"]["positions"]
    assert exported["rejection"]["next_experiment"]["id"] == "E-185"
    assert exported["comparison"]["same_fees"] is True
    assert exported["authority_conferred"] is False
