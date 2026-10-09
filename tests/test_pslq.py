import pytest

import phase2_investigation1_lis_pslq as pslq_mod


def test_pslq_search_runs_quickly():
    """Run the lightweight PSLQ pattern search and check result structure."""
    results = pslq_mod.run_pattern_search()
    assert isinstance(results, dict)
    assert 'hits' in results and 'non_hits' in results and 'total_tested' in results
    assert results['total_tested'] > 0

