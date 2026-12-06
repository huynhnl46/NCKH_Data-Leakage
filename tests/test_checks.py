import pandas as pd
from leakage_audit.checks import check_duplicates


def test_duplicate_data():
    train = pd.DataFrame({
        "id": [1, 2, 3],
        "value": [10, 20, 30]
    })

    test = pd.DataFrame({
        "id": [3, 4],
        "value": [30, 40]
    })

    result = check_duplicates(train, test)

    assert result == 1
    