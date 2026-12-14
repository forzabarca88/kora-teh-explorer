import json
import os

import pytest
from src import utils
from src.utils import update_posts_index, validate_content_size


def test_update_posts_index(tmp_path, monkeypatch):
    monkeypatch.setattr(utils, 'POSTS_DIR', str(tmp_path))
    index_path = os.path.join(str(tmp_path), 'posts.json')
    monkeypatch.setattr(utils, 'POSTS_INDEX_PATH', index_path)

    (tmp_path / 'Observations_2026-05-11_09-32-46.md').write_text('post one', encoding='utf-8')
    (tmp_path / 'Observations_2026-06-01_07-02-03.md').write_text('post two', encoding='utf-8')
    (tmp_path / 'notes.txt').write_text('ignored', encoding='utf-8')
    (tmp_path / 'Observations_bad-name.md').write_text('ignored', encoding='utf-8')

    update_posts_index()

    with open(index_path, encoding='utf-8') as f:
        entries = json.load(f)

    assert [entry['name'] for entry in entries] == [
        'Observations_2026-05-11_09-32-46.md',
        'Observations_2026-06-01_07-02-03.md',
    ]
    assert entries[0]['date'] == '2026-05-11T09:32:46Z'
    assert entries[1]['title'] == 'Observations 2026-06-01'


def test_validate_content_size():
    # Test with content within the limit
    valid_content = "a" * (100 * 1024)  # 100 KB
    try:
        validate_content_size(valid_content)
    except ValueError:
        pytest.fail("validate_content_size raised ValueError unexpectedly for valid content.")
    
    # Test with content exceeding the limit
    invalid_content = "a" * (100 * 1024 + 1)  # 100 KB + 1 byte
    with pytest.raises(ValueError):
        validate_content_size(invalid_content)
