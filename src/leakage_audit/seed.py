"""Seed cố định cho toàn bộ thực nghiệm, để kết quả tái lập được.

Quy ước: chốt trước và không đổi sau khi đã thấy kết quả.
- EVAL_SEEDS: 10 seed đánh giá chính (S0–S4, 2 mô hình).
- CALIB_SEEDS: seed hiệu chỉnh ngưỡng của công cụ; tách riêng, không trùng EVAL_SEEDS.
"""

import random
from typing import List

import numpy as np

EVAL_SEEDS = (15, 23, 37, 42, 51, 79, 86, 91, 105, 117)
CALIB_SEEDS = (1, 2, 3, 4, 5)


def set_global_seed(seed: int) -> None:
    """Đặt seed cho `random` và NumPy. Gọi ở đầu mỗi lượt chạy."""
    random.seed(seed)
    np.random.seed(seed)


def spawn_seeds(seed: int, n: int = 4) -> List[int]:
    """Tách n seed con độc lập từ một seed chính.

    Dùng để mỗi nguồn ngẫu nhiên có seed riêng nhưng vẫn tái lập được, ví dụ
    [chia tập, mô hình, kịch bản, nhóm mô phỏng]. Cùng (seed, n) luôn cho cùng kết quả.
    Mỗi giá trị nằm trong [0, 2**32 - 1] nên dùng được cho `random_state` của scikit-learn.
    """
    if n < 1:
        raise ValueError("n phải >= 1")
    if seed < 0:
        raise ValueError("seed phải >= 0")
    return [int(s.generate_state(1)[0]) for s in np.random.SeedSequence(seed).spawn(n)]
