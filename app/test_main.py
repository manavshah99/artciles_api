import pytest

def test_get_article_success(article):
    res = client.get('/articles/1')
    assert res.status_code == 200
    assert res.json()['company_name'] == 'reliance'

def test_get_article_not_found(article):
    res = client.get('/articles/99')
    assert res.status_code == 404